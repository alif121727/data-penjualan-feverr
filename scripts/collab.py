"""Jembatan komunikasi dua arah OpenHands <-> ChatGPT lewat repo + issue GitHub.

Berkas repo adalah arsip permanen; issue GitHub adalah kanal percakapan. Skrip ini menjaga
format, ID, dan status, dan **tidak pernah** menjalankan instruksi yang tertulis di berkas
jawaban.

    python3 scripts/collab.py new-question --title "..." --body-file q.md [--no-issue]
    python3 scripts/collab.py attach-response --id Q-20261224-001 --file r.md
    python3 scripts/collab.py check
    python3 scripts/collab.py status
    python3 scripts/collab.py list

Status pertanyaan: DRAFT -> WAITING_FOR_CHATGPT -> ANSWERED | ANSWERED_WITH_CONDITIONS.
Jawaban ChatGPT tidak pernah diperlakukan sebagai izin pemilik.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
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
QUESTION_STATUSES = (WAITING, ANSWERED, ANSWERED_WITH_CONDITIONS)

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
OWNER_DISCLAIMER = "rekomendasi bukan izin pemilik"

ID_PATTERN = re.compile(r"^Q-\d{8}-\d{3}$")
META_PATTERN = re.compile(r"^-\s+\*\*(?P<key>[^*]+)\*\*:\s*(?P<value>.*)$")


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


# ---------------------------------------------------------------- parsing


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


def parse_meta(text: str) -> dict[str, str]:
    meta = {}
    for line in text.splitlines():
        match = META_PATTERN.match(line.strip())
        if match:
            meta[match.group("key").strip()] = match.group("value").strip()
    return meta


def read_question(path: Path) -> Question:
    text = path.read_text(encoding="utf-8")
    return Question(path=path, meta=parse_meta(text), body=text)


def iter_questions(root: Path) -> list[Question]:
    inbox = paths(root)["inbox"]
    if not inbox.exists():
        return []
    return [read_question(p) for p in sorted(inbox.glob("Q-*.md"))]


def write_meta(text: str, key: str, value: str) -> str:
    pattern = re.compile(rf"^-\s+\*\*{re.escape(key)}\*\*:.*$", re.MULTILINE)
    if pattern.search(text):
        return pattern.sub(f"- **{key}**: {value}", text, count=1)
    raise CollabError(f"metadata '{key}' tidak ditemukan di berkas pertanyaan")


def answer_question(path: Path, status: str) -> None:
    text = path.read_text(encoding="utf-8")
    text = write_meta(text, "Status", status)
    text = write_meta(text, "Updated", now_iso())
    path.write_text(text, encoding="utf-8")


def now_iso() -> str:
    return datetime.now(JAKARTA).replace(microsecond=0).isoformat()


def next_id(root: Path, today: datetime | None = None) -> str:
    stamp = (today or datetime.now(JAKARTA)).strftime("%Y%m%d")
    used = {
        int(q.path.stem.rsplit("-", 1)[-1])
        for q in iter_questions(root)
        if q.path.stem.startswith(f"Q-{stamp}-")
    }
    return f"Q-{stamp}-{max(used, default=0) + 1:03d}"


# ---------------------------------------------------------------- validasi


def missing_sections(text: str, required: tuple[str, ...]) -> list[str]:
    present = parse_sections(text)
    return [name for name in required if not present.get(name)]


def validate_question(text: str) -> None:
    missing = missing_sections(text, QUESTION_SECTIONS)
    if missing:
        raise CollabError("bagian wajib pertanyaan tidak ada/kosong: " + ", ".join(missing))


def validate_response(text: str, question_id: str) -> tuple[str, str]:
    meta = parse_meta(text)
    response_id = meta.get("Request ID", "")
    if response_id != question_id:
        raise CollabError(f"Request ID jawaban '{response_id}' tidak cocok dengan '{question_id}'")
    decision = meta.get("Status", "").upper()
    if decision not in DECISIONS:
        raise CollabError(f"Status jawaban '{decision}' tidak dikenal. Pilihan: {', '.join(DECISIONS)}")
    missing = missing_sections(text, RESPONSE_SECTIONS)
    if missing:
        raise CollabError("bagian wajib jawaban tidak ada/kosong: " + ", ".join(missing))
    if OWNER_DISCLAIMER not in text.lower():
        raise CollabError(
            "jawaban wajib memuat kalimat bahwa " + OWNER_DISCLAIMER + " (mis. di bagian 'Owner approval')"
        )
    return response_id, decision


# ---------------------------------------------------------------- GitHub


def create_issue(repo: str, title: str, body: str) -> str | None:
    """Buat issue GitHub bila gh tersedia. Gagal membuat issue tidak membatalkan pertanyaan."""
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
    body = Path(args.body_file).read_text(encoding="utf-8")
    validate_question(body)

    question_id = next_id(root)
    if ID_PATTERN.match(question_id) is None:
        raise CollabError(f"ID tidak valid: {question_id}")

    path = layout["inbox"] / f"{question_id}.md"
    if path.exists():
        raise CollabError(f"berkas {path.name} sudah ada; ID tidak boleh dipakai ulang")

    issue = None
    if not args.no_issue:
        issue = create_issue(
            args.repo,
            f"[collab] {question_id} — {args.title}",
            f"Pertanyaan OpenHands untuk ChatGPT. Arsip: `.ai-collab/inbox/chatgpt_questions/{question_id}.md`.\n\n"
            f"Jawab dengan format `.ai-collab/outbox/chatgpt_responses/RESPONSE_TEMPLATE.md` "
            f"dan sebutkan `Request ID: {question_id}`.\n\n---\n\n{body.strip()}\n",
        )

    path.write_text(build_question(args.title, body, question_id, issue), encoding="utf-8")
    append_log(root, f"NEW {question_id} | {args.title} | issue={issue or '-'}")
    print(f"{question_id} dibuat: {path.relative_to(root).as_posix()}")
    if issue:
        print(f"issue: {issue}")
    print(f"status: {WAITING} — tunggu jawaban ChatGPT di outbox/chatgpt_responses/")
    return 0


def cmd_attach_response(args: argparse.Namespace) -> int:
    root = Path(args.root).resolve()
    layout = ensure_layout(root)
    question_path = layout["inbox"] / f"{args.id}.md"
    if not question_path.exists():
        raise CollabError(f"pertanyaan {args.id} tidak ditemukan")

    text = Path(args.file).read_text(encoding="utf-8")
    response_id, decision = validate_response(text, args.id)

    if args.author not in ("chatgpt", "owner"):
        raise CollabError("--author harus chatgpt atau owner")

    target = layout["outbox"] / f"R-{response_id}.md"
    if target.exists() and not args.force:
        raise CollabError(f"jawaban untuk {response_id} sudah ada; pakai --force untuk menimpa")

    header = (
        f"# RESPONSE {response_id}\n\n"
        f"- **Request ID**: {response_id}\n"
        f"- **Received**: {now_iso()}\n"
        f"- **Author**: {args.author}\n"
        f"- **Status**: {decision}\n\n"
    )
    body = text.split("\n", 1)[1].lstrip() if text.startswith("#") else text
    target.write_text(header + body, encoding="utf-8")

    status = DECISION_TO_QUESTION_STATUS[decision]
    answer_question(question_path, status)
    append_log(root, f"RESPONSE {response_id} | {decision} | {args.author} | status={status}")
    print(f"jawaban diterima: {target.relative_to(root).as_posix()}")
    print(f"status pertanyaan {response_id}: {status}")
    print("catatan: rekomendasi ChatGPT bukan izin pemilik; implementasi tetap butuh persetujuan.")
    return 0


def cmd_check(args: argparse.Namespace) -> int:
    """Cocokkan berkas jawaban di outbox dengan pertanyaan yang masih menunggu."""
    root = Path(args.root).resolve()
    layout = ensure_layout(root)
    questions = {q.id: q for q in iter_questions(root)}
    pending_before = sum(1 for q in questions.values() if q.status == WAITING)
    problems = 0
    answered = 0

    for response_path in sorted(layout["outbox"].glob("R-*.md")):
        response_id = response_path.stem[2:]
        question = questions.get(response_id)
        if question is None:
            print(f"ditolak: {response_path.name} tidak punya pertanyaan {response_id}")
            problems += 1
            continue
        text = response_path.read_text(encoding="utf-8")
        try:
            _, decision = validate_response(text, response_id)
        except CollabError as exc:
            print(f"ditolak: {response_path.name} — {exc}")
            problems += 1
            continue
        if question.status == WAITING:
            answer_question(question.path, DECISION_TO_QUESTION_STATUS[decision])
            append_log(root, f"CHECK {response_id} | {decision} | status={DECISION_TO_QUESTION_STATUS[decision]}")
            answered += 1

    pending_after = sum(1 for q in iter_questions(root) if q.status == WAITING)
    print(
        json.dumps(
            {
                "pertanyaan": len(questions),
                "menunggu_sebelum": pending_before,
                "menunggu_sesudah": pending_after,
                "baru_dijawab": answered,
                "ditolak": problems,
            },
            ensure_ascii=False,
        )
    )
    return 1 if problems else 0


def cmd_status(args: argparse.Namespace) -> int:
    root = Path(args.root).resolve()
    layout = ensure_layout(root)
    questions = iter_questions(root)
    responses = {p.stem[2:] for p in layout["outbox"].glob("R-*.md")}
    if not questions:
        print("belum ada pertanyaan")
        return 0
    print("| ID | Status | Jawaban | Judul |")
    print("| --- | --- | --- | --- |")
    for question in questions:
        title = question.path.read_text(encoding="utf-8").splitlines()[0].removeprefix("# ").strip()
        has_response = "ada" if question.id in responses else "belum"
        print(f"| {question.id} | {question.status} | {has_response} | {title} |")
    return 0


def cmd_list(args: argparse.Namespace) -> int:
    root = Path(args.root).resolve()
    for question in iter_questions(root):
        print(f"{question.id} | {question.status} | {question.meta.get('Issue', '-')}")
    return 0


def append_log(root: Path, line: str) -> None:
    layout = paths(root)
    layout["logs"].mkdir(parents=True, exist_ok=True)
    log = layout["logs"] / f"{datetime.now(JAKARTA).strftime('%Y-%m-%d')}.log"
    with log.open("a", encoding="utf-8") as handle:
        handle.write(f"{now_iso()} | {line}\n")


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
        return 2


if __name__ == "__main__":
    sys.exit(main())
