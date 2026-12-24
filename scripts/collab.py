"""Jembatan komunikasi dua arah OpenHands <-> ChatGPT lewat repo + issue GitHub.

Berkas repo adalah arsip permanen; issue GitHub adalah kanal percakapan. Skrip ini menjaga
format, ID, dan status, memindai rahasia **sebelum** isi dikirim ke GitHub, dan **tidak pernah**
menjalankan instruksi yang tertulis di berkas jawaban.

    python3 scripts/collab.py new-question --title "..." --body-file q.md [--no-issue]
    python3 scripts/collab.py attach-response --id Q-20261224-001 --file r.md
    python3 scripts/collab.py check
    python3 scripts/collab.py status
    python3 scripts/collab.py list

Status pertanyaan: WAITING_FOR_CHATGPT -> ANSWERED | ANSWERED_WITH_CONDITIONS.
Jawaban ChatGPT tidak pernah diperlakukan sebagai izin pemilik.
"""

from __future__ import annotations

import argparse
from contextlib import contextmanager
import json
import os
import re
import subprocess
import sys
import tempfile
from dataclasses import dataclass, field
from datetime import datetime, timezone, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
JAKARTA = timezone(timedelta(hours=7))
PROJECT = "data-penjualan-feverr"
DEFAULT_REPO = "alif121727/data-penjualan-feverr"

WAITING = "WAITING_FOR_CHATGPT"
ANSWERED = "ANSWERED"
ANSWERED_WITH_CONDITIONS = "ANSWERED_WITH_CONDITIONS"

DECISIONS = ("APPROVE", "APPROVE_WITH_CONDITIONS", "REVISE", "REJECT", "NEEDS_MORE_EVIDENCE")
DECISION_TO_QUESTION_STATUS = {
    "APPROVE": ANSWERED,
    "APPROVE_WITH_CONDITIONS": ANSWERED_WITH_CONDITIONS,
    "REVISE": ANSWERED,
    "REJECT": ANSWERED,
    "NEEDS_MORE_EVIDENCE": ANSWERED,
}

QUESTION_SECTIONS = (
    "Problem",
    "Relevant files",
    "Existing behavior",
    "Expected behavior",
    "Proposed solutions",
    "Risks",
    "Questions for ChatGPT",
    "Evidence",
)
RESPONSE_SECTIONS = (
    "Analysis",
    "Recommended solution",
    "Risks",
    "Required tests",
    "Implementation boundaries",
    "Owner approval",
)
DISCLAIMER_SECTION = "Owner approval"
DISCLAIMER = "rekomendasi bukan izin pemilik"

ID_PATTERN = re.compile(r"Q-\d{8}-\d{3}")
META_PATTERN = re.compile(r"^-\s+\*\*(?P<key>[^*]+)\*\*:\s*(?P<value>.*)$")
SECRET_PATTERNS = (
    re.compile(r"(?:api[_-]?key|api[_-]?token|access[_-]?token|client[_-]?secret|password|passwd)\s*[:=]\s*['\"]?[A-Za-z0-9_\-]{16,}", re.IGNORECASE),
    re.compile(r"ghp_[A-Za-z0-9]{20,}"),
    re.compile(r"gho_[A-Za-z0-9]{20,}"),
    re.compile(r"github_pat_[A-Za-z0-9_]{20,}"),
    re.compile(r"gAAAAA[A-Za-z0-9_\-]{20,}"),
    re.compile(r"sk-[A-Za-z0-9]{20,}"),
    re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----"),
)

EXIT_OK = 0
EXIT_REJECTED = 1
EXIT_ERROR = 2
EXIT_PARTIAL = 3


class CollabError(Exception):
    """Kesalahan yang harus dilaporkan ke pengguna, bukan traceback."""


@dataclass
class Question:
    path: Path
    meta: dict[str, str] = field(default_factory=dict)
    body: str = ""

    @property
    def id(self) -> str:
        return self.meta.get("Request ID", "")

    @property
    def status(self) -> str:
        return self.meta.get("Status", "")


# ---------------------------------------------------------------- direktori


def paths(root: Path) -> dict[str, Path]:
    base = root / ".ai-collab"
    return {
        "base": base,
        "inbox": base / "inbox" / "chatgpt_questions",
        "outbox": base / "outbox" / "chatgpt_responses",
        "queue": base / "queue",
        "shared": base / "shared",
        "archive": base / "archive",
        "logs": base / "logs",
    }


def ensure_layout(root: Path) -> dict[str, Path]:
    layout = paths(root)
    for key in ("inbox", "outbox", "queue", "shared", "archive", "logs"):
        layout[key].mkdir(parents=True, exist_ok=True)
    return layout


# ---------------------------------------------------------------- utilitas tulis


def atomic_write(path: Path, text: str) -> None:
    """Tulis ke berkas sementara di direktori yang sama lalu rename; gagal = berkas lama utuh."""
    path.parent.mkdir(parents=True, exist_ok=True)
    handle, tmp_name = tempfile.mkstemp(dir=str(path.parent), prefix=f".{path.name}.", suffix=".tmp")
    try:
        with os.fdopen(handle, "w", encoding="utf-8") as tmp:
            tmp.write(text)
        os.replace(tmp_name, path)
    except BaseException:
        Path(tmp_name).unlink(missing_ok=True)
        raise


def exclusive_create(path: Path, text: str) -> None:
    """Buat berkas baru; gagal keras bila sudah ada, supaya dua penulis tidak memakai ID sama."""
    path.parent.mkdir(parents=True, exist_ok=True)
    try:
        fd = os.open(str(path), os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o644)
    except FileExistsError as exc:
        raise CollabError(
            f"ID {path.stem} bentrok dengan berkas yang sudah ada ({path.name}). "
            "Kemungkinan dua proses memilih ID yang sama; jalankan ulang."
        ) from exc
    with os.fdopen(fd, "w", encoding="utf-8") as handle:
        handle.write(text)


# ---------------------------------------------------------------- parsing ketat


def parse_sections(text: str) -> dict[str, str]:
    sections: dict[str, str] = {}
    current = None
    lines: list[str] = []
    for line in text.splitlines():
        if line.startswith("## "):
            if current:
                sections[current] = "\n".join(lines).strip()
            current = line[3:].strip()
            lines = []
        elif current:
            lines.append(line)
    if current:
        sections[current] = "\n".join(lines).strip()
    return sections


def heading_names(text: str) -> list[str]:
    return [line[3:].strip() for line in text.splitlines() if line.startswith("## ")]


def duplicate_headings(text: str) -> list[str]:
    seen: set[str] = set()
    duplicates: list[str] = []
    for name in heading_names(text):
        if name in seen:
            duplicates.append(name)
        seen.add(name)
    return duplicates


def parse_meta(text: str) -> tuple[dict[str, str], list[str]]:
    meta: dict[str, str] = {}
    duplicates: list[str] = []
    for line in text.splitlines():
        match = META_PATTERN.match(line.strip())
        if not match:
            continue
        key = match.group("key").strip()
        if key in meta:
            duplicates.append(key)
        meta[key] = match.group("value").strip()
    return meta, duplicates


def read_question(path: Path) -> Question:
    text = path.read_text(encoding="utf-8")
    meta, _ = parse_meta(text)
    return Question(path=path, meta=meta, body=text)


def iter_questions(root: Path) -> list[Question]:
    inbox = paths(root)["inbox"]
    if not inbox.exists():
        return []
    return [read_question(p) for p in sorted(inbox.glob("Q-*.md"))]


def write_meta(text: str, key: str, value: str) -> str:
    pattern = re.compile(rf"^-\s+\*\*{re.escape(key)}\*\*:.*$", re.MULTILINE)
    if not pattern.search(text):
        raise CollabError(f"metadata '{key}' tidak ditemukan di berkas pertanyaan")
    return pattern.sub(f"- **{key}**: {value}", text, count=1)


def answer_question(path: Path, status: str) -> None:
    text = path.read_text(encoding="utf-8")
    text = write_meta(text, "Status", status)
    text = write_meta(text, "Updated", now_iso())
    atomic_write(path, text)


def now_iso() -> str:
    return datetime.now(JAKARTA).replace(microsecond=0).isoformat()


# ---------------------------------------------------------------- ID


def validate_id(value: str) -> str:
    """Validasi penuh sebelum nilai dipakai membentuk path."""
    if not isinstance(value, str) or ID_PATTERN.fullmatch(value) is None:
        raise CollabError(
            f"ID '{value}' tidak valid. Format wajib Q-YYYYMMDD-NNN (contoh Q-20261224-001)."
        )
    return value


def used_ids(root: Path) -> set[str]:
    """Semua ID yang pernah dipakai: inbox, outbox, archive (rekursif), dan log."""
    layout = paths(root)
    used: set[str] = set()
    for directory in (layout["inbox"], layout["outbox"], layout["archive"]):
        if not directory.exists():
            continue
        for path in directory.rglob("*.md"):
            used.update(match.group(0) for match in ID_PATTERN.finditer(path.stem))
    if layout["logs"].exists():
        for log in layout["logs"].glob("*.log"):
            used.update(match.group(0) for match in ID_PATTERN.finditer(log.read_text(encoding="utf-8")))
    return used


def next_id(root: Path, today: datetime | None = None) -> str:
    stamp = (today or datetime.now(JAKARTA)).strftime("%Y%m%d")
    used = {value for value in used_ids(root) if value.startswith(f"Q-{stamp}-")}
    highest = max((int(value.rsplit("-", 1)[-1]) for value in used), default=0)
    return f"Q-{stamp}-{highest + 1:03d}"


# ---------------------------------------------------------------- validasi isi


def missing_sections(text: str, required: tuple[str, ...]) -> list[str]:
    present = parse_sections(text)
    return [name for name in required if not present.get(name)]


def scan_secrets(text: str) -> int:
    return sum(1 for line in text.splitlines() if any(pattern.search(line) for pattern in SECRET_PATTERNS))


def validate_title(title: str) -> str:
    title = (title or "").strip()
    if not title:
        raise CollabError("judul pertanyaan tidak boleh kosong")
    if scan_secrets(title):
        raise CollabError("judul pertanyaan mengandung pola rahasia; isi tidak dikirim ke GitHub")
    return title


def validate_question(text: str) -> None:
    duplicates = duplicate_headings(text)
    if duplicates:
        raise CollabError("bagian duplikat pada pertanyaan: " + ", ".join(sorted(set(duplicates))))
    missing = missing_sections(text, QUESTION_SECTIONS)
    if missing:
        raise CollabError("bagian wajib pertanyaan tidak ada/kosong: " + ", ".join(missing))
    if scan_secrets(text):
        raise CollabError(
            "pertanyaan mengandung pola rahasia. Hapus nilainya, cukup rujuk nama secret. "
            "Isi tidak dikirim ke GitHub."
        )


def validate_response(text: str, question_id: str) -> str:
    validate_id(question_id)
    meta, duplicates = parse_meta(text)
    if duplicates:
        raise CollabError("metadata duplikat pada jawaban: " + ", ".join(sorted(set(duplicates))))
    response_id = meta.get("Request ID", "")
    if response_id != question_id:
        raise CollabError(f"Request ID jawaban '{response_id}' tidak cocok dengan '{question_id}'")
    decision = meta.get("Status", "").upper()
    if decision not in DECISIONS:
        raise CollabError(f"Status jawaban '{decision}' tidak dikenal. Pilihan: {', '.join(DECISIONS)}")
    duplicates = duplicate_headings(text)
    if duplicates:
        raise CollabError("bagian duplikat pada jawaban: " + ", ".join(sorted(set(duplicates))))
    missing = missing_sections(text, RESPONSE_SECTIONS)
    if missing:
        raise CollabError("bagian wajib jawaban tidak ada/kosong: " + ", ".join(missing))
    owner_section = parse_sections(text).get(DISCLAIMER_SECTION, "").lower()
    if DISCLAIMER not in owner_section:
        raise CollabError(
            f"bagian '{DISCLAIMER_SECTION}' wajib memuat kalimat bahwa {DISCLAIMER} "
            "(penafian di bagian lain tidak dihitung)"
        )
    if scan_secrets(text):
        raise CollabError("jawaban mengandung pola rahasia; hapus nilainya sebelum disimpan")
    return decision


# ---------------------------------------------------------------- GitHub


def create_issue(repo: str, title: str, body: str) -> str | None:
    """Buat issue GitHub. Hanya dipanggil setelah isi lolos pemindaian rahasia."""
    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN") or ""
    env = {**os.environ, "GH_TOKEN": token} if token else dict(os.environ)
    try:
        result = subprocess.run(
            ["gh", "issue", "create", "--repo", repo, "--title", title, "--body", body],
            capture_output=True, text=True, env=env, check=True,
        )
        return result.stdout.strip().splitlines()[-1] if result.stdout.strip() else None
    except (subprocess.CalledProcessError, FileNotFoundError) as exc:
        detail = getattr(exc, "stderr", "") or str(exc)
        print(f"peringatan: issue GitHub tidak dibuat ({detail.strip()[:120]})", file=sys.stderr)
        return None


# ---------------------------------------------------------------- perintah


def build_question(title: str, body: str, question_id: str, issue: str | None) -> str:
    return (
        f"# {question_id} — {title}\n\n"
        f"- **Request ID**: {question_id}\n"
        f"- **Created**: {now_iso()}\n"
        f"- **Updated**: {now_iso()}\n"
        f"- **Project**: {PROJECT}\n"
        f"- **Author**: OpenHands\n"
        f"- **Status**: {WAITING}\n"
        f"- **Issue**: {issue or '-'}\n\n"
        f"{body.strip()}\n"
    )


def cmd_new_question(args: argparse.Namespace) -> int:
    root = Path(args.root).resolve()
    layout = ensure_layout(root)
    title = validate_title(args.title)
    body = Path(args.body_file).read_text(encoding="utf-8")
    validate_question(body)

    question_id = next_id(root)
    path = layout["inbox"] / f"{validate_id(question_id)}.md"

    # Arsip lokal ditulis lebih dulu dengan mode eksklusif: ID tidak bisa dipakai dua penulis,
    # dan pertanyaan tetap tersimpan walau pembuatan issue gagal.
    exclusive_create(path, build_question(title, body, question_id, None))

    issue = None
    if not args.no_issue:
        issue = create_issue(
            args.repo,
            f"[collab] {question_id} — {title}",
            f"Pertanyaan OpenHands untuk ChatGPT. Arsip: `.ai-collab/inbox/chatgpt_questions/{question_id}.md`.\n\n"
            f"Jawab dengan format `.ai-collab/outbox/chatgpt_responses/RESPONSE_TEMPLATE.md` "
            f"dan sebutkan `Request ID: {question_id}`.\n\n---\n\n{body.strip()}\n",
        )
        if issue:
            text = path.read_text(encoding="utf-8")
            atomic_write(path, write_meta(text, "Issue", issue))

    append_log(root, f"NEW {question_id} | {title} | issue={issue or '-'}")
    print(f"{question_id} dibuat: {path.relative_to(root).as_posix()}")
    if issue:
        print(f"issue: {issue}")
    print(f"status: {WAITING} — tunggu jawaban ChatGPT di outbox/chatgpt_responses/")
    return EXIT_OK


def cmd_attach_response(args: argparse.Namespace) -> int:
    root = Path(args.root).resolve()
    layout = ensure_layout(root)
    question_id = validate_id(args.id)
    question_path = layout["inbox"] / f"{question_id}.md"
    if not question_path.exists():
        raise CollabError(f"pertanyaan {question_id} tidak ada di inbox")

    text = Path(args.file).read_text(encoding="utf-8")
    decision = validate_response(text, question_id)

    if args.author not in ("chatgpt", "owner"):
        raise CollabError("--author harus chatgpt atau owner")

    target = layout["outbox"] / f"R-{question_id}.md"
    if target.exists() and not args.force:
        raise CollabError(f"jawaban untuk {question_id} sudah ada; pakai --force untuk menimpa")

    kept = [
        line
        for line in text.splitlines()
        if not line.startswith("- **Request ID**")
        and not line.startswith("- **Status**")
        and not line.startswith("- **Received**")
        and not line.startswith("- **Author**")
    ]
    header = (
        f"# RESPONSE {question_id}\n\n"
        f"- **Request ID**: {question_id}\n"
        f"- **Received**: {now_iso()}\n"
        f"- **Author**: {args.author}\n"
        f"- **Status**: {decision}\n"
    )
    atomic_write(target, header + "\n" + "\n".join(kept).lstrip() + "\n")

    status = DECISION_TO_QUESTION_STATUS[decision]
    relative = target.relative_to(root).as_posix()
    try:
        answer_question(question_path, status)
    except OSError as exc:
        print(
            f"sebagian gagal: jawaban tersimpan di {relative}, status pertanyaan belum diperbarui "
            f"({exc}). Jalankan `check` untuk menyelesaikan.",
            file=sys.stderr,
        )
        return EXIT_PARTIAL
    try:
        append_log(root, f"RESPONSE {question_id} | {decision} | {args.author} | status={status}")
    except OSError as exc:
        print(
            f"sebagian gagal: jawaban tersimpan di {relative} dan status menjadi {status}, tetapi log "
            f"audit gagal ditulis ({exc}). Jalankan `check` untuk memulihkan log.",
            file=sys.stderr,
        )
        return EXIT_PARTIAL

    print(f"jawaban diterima: {target.relative_to(root).as_posix()}")
    print(f"status pertanyaan {question_id}: {status}")
    print("catatan: rekomendasi ChatGPT bukan izin pemilik; implementasi tetap butuh persetujuan.")
    return EXIT_OK


def cmd_check(args: argparse.Namespace) -> int:
    """Cocokkan berkas jawaban di outbox dengan pertanyaan yang masih menunggu."""
    root = Path(args.root).resolve()
    layout = ensure_layout(root)
    questions = {q.id: q for q in iter_questions(root)}
    pending_before = sum(1 for q in questions.values() if q.status == WAITING)
    problems = 0
    synced = 0

    for response_path in sorted(layout["outbox"].glob("R-*.md")):
        try:
            response_id = validate_id(response_path.stem[2:])
        except CollabError as exc:
            print(f"ditolak: {response_path.name} — {exc}")
            problems += 1
            continue
        question = questions.get(response_id)
        if question is None:
            print(f"ditolak: {response_path.name} tidak punya pertanyaan {response_id} di inbox")
            problems += 1
            continue
        text = response_path.read_text(encoding="utf-8")
        try:
            decision = validate_response(text, response_id)
        except CollabError as exc:
            print(f"ditolak: {response_path.name} — {exc}")
            problems += 1
            continue
        status = DECISION_TO_QUESTION_STATUS[decision]
        changed = False
        if question.status != status:
            try:
                answer_question(question.path, status)
            except OSError as exc:
                print(f"gagal memperbarui status {response_id}: {exc}", file=sys.stderr)
                problems += 1
                continue
            changed = True
        if changed or not log_has(root, response_id, status):
            note = "CHECK" if changed else "CHECK-LOG-DIPULIHKAN"
            try:
                append_log(root, f"{note} {response_id} | {decision} | status={status}")
            except OSError as exc:
                print(f"gagal menulis log {response_id}: {exc}", file=sys.stderr)
                problems += 1
                continue
            synced += 1

    pending_after = sum(1 for q in iter_questions(root) if q.status == WAITING)
    print(
        json.dumps(
            {
                "pertanyaan": len(questions),
                "menunggu_sebelum": pending_before,
                "menunggu_sesudah": pending_after,
                "disinkronkan": synced,
                "ditolak": problems,
            },
            ensure_ascii=False,
        )
    )
    return EXIT_REJECTED if problems else EXIT_OK


def cmd_status(args: argparse.Namespace) -> int:
    root = Path(args.root).resolve()
    layout = ensure_layout(root)
    questions = iter_questions(root)
    responses = {p.stem[2:] for p in layout["outbox"].glob("R-*.md")}
    if not questions:
        print("belum ada pertanyaan")
        return EXIT_OK
    print("| ID | Status | Jawaban | Judul |")
    print("| --- | --- | --- | --- |")
    for question in questions:
        title = question.path.read_text(encoding="utf-8").splitlines()[0].removeprefix("# ").strip()
        has_response = "ada" if question.id in responses else "belum"
        print(f"| {question.id} | {question.status} | {has_response} | {title} |")
    return EXIT_OK


def cmd_list(args: argparse.Namespace) -> int:
    root = Path(args.root).resolve()
    for question in iter_questions(root):
        print(f"{question.id} | {question.status} | {question.meta.get('Issue', '-')}")
    return EXIT_OK


@contextmanager
def exclusive_file_lock(lock_path: Path):
    """Kunci lintas proses pada POSIX dan Windows; kegagalan lock tidak dilewati."""
    lock_path.parent.mkdir(parents=True, exist_ok=True)
    with lock_path.open("a+b") as lock_file:
        if os.name == "nt":
            import msvcrt

            lock_file.seek(0, os.SEEK_END)
            if lock_file.tell() == 0:
                lock_file.write(b"\\0")
                lock_file.flush()
            lock_file.seek(0)
            msvcrt.locking(lock_file.fileno(), msvcrt.LK_LOCK, 1)
            try:
                yield
            finally:
                lock_file.seek(0)
                msvcrt.locking(lock_file.fileno(), msvcrt.LK_UNLCK, 1)
        else:
            import fcntl

            fcntl.flock(lock_file.fileno(), fcntl.LOCK_EX)
            try:
                yield
            finally:
                fcntl.flock(lock_file.fileno(), fcntl.LOCK_UN)


def append_log(root: Path, line: str) -> None:
    """Tambah satu baris di bawah lock lintas proses pada Windows dan POSIX."""
    layout = paths(root)
    layout["logs"].mkdir(parents=True, exist_ok=True)
    log = layout["logs"] / f"{datetime.now(JAKARTA).strftime('%Y-%m-%d')}.log"
    payload = f"{now_iso()} | {line}\\n"
    with exclusive_file_lock(log.with_suffix(log.suffix + ".lock")):
        with log.open("a", encoding="utf-8") as handle:
            handle.write(payload)
            handle.flush()


def log_has(root: Path, question_id: str, status: str) -> bool:
    """True bila log memuat entri untuk ID ini dengan status tersebut."""
    layout = paths(root)
    if not layout["logs"].exists():
        return False
    needle = f"{question_id}"
    for log in sorted(layout["logs"].glob("*.log")):
        for line in log.read_text(encoding="utf-8").splitlines():
            if needle in line and status in line:
                return True
    return False


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Jembatan komunikasi OpenHands <-> ChatGPT (repo + issue)")
    parser.add_argument("--root", default=str(ROOT))
    sub = parser.add_subparsers(dest="command", required=True)

    new = sub.add_parser("new-question", help="buat pertanyaan baru untuk ChatGPT")
    new.add_argument("--title", required=True)
    new.add_argument("--body-file", required=True)
    new.add_argument("--no-issue", action="store_true", help="jangan buat issue GitHub")
    new.add_argument("--repo", default=DEFAULT_REPO)
    new.set_defaults(func=cmd_new_question)

    attach = sub.add_parser("attach-response", help="simpan jawaban ChatGPT yang sudah ada sebagai berkas")
    attach.add_argument("--id", required=True)
    attach.add_argument("--file", required=True)
    attach.add_argument("--author", default="chatgpt", choices=("chatgpt", "owner"))
    attach.add_argument("--force", action="store_true")
    attach.set_defaults(func=cmd_attach_response)

    check = sub.add_parser("check", help="cocokkan jawaban di outbox dengan pertanyaan")
    check.set_defaults(func=cmd_check)

    status = sub.add_parser("status", help="tabel status pertanyaan")
    status.set_defaults(func=cmd_status)

    listing = sub.add_parser("list", help="daftar singkat pertanyaan")
    listing.set_defaults(func=cmd_list)

    args = parser.parse_args(argv)
    try:
        return args.func(args)
    except CollabError as exc:
        print(f"gagal: {exc}", file=sys.stderr)
        return EXIT_ERROR


if __name__ == "__main__":
    sys.exit(main())
