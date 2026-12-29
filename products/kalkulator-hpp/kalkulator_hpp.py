#!/usr/bin/env python3
"""Kalkulator HPP & Harga Jual — hitung biaya per unit, harga jual, dan simulasi diskon.

    python3 kalkulator_hpp.py hitung --data samples/sambal-botol.json
    python3 kalkulator_hpp.py hitung --data samples/sambal-botol.json --metode markup --nilai 40
    python3 kalkulator_hpp.py simulasi --hpp 6200 --harga 15000 --diskon 10 --biaya-platform 8
    python3 kalkulator_hpp.py harga-minimum --hpp 6200 --margin 30 --biaya-platform 8

Tanpa pustaka tambahan (Python 3.8+). Semua angka rupiah, persentase dalam 0-100.
"""

from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path

VERSION = "1.0.0"

JENIS_KOMPONEN = ("per_batch", "per_unit")
METODE = ("margin", "markup")


class InputError(ValueError):
    """Masukan tidak masuk akal; pesan sudah berawalan 'Cek input'."""


def cek_angka(nilai, label: str, minimum: float = 0.0, maksimum: float | None = None) -> float:
    if isinstance(nilai, bool) or not isinstance(nilai, (int, float)):
        raise InputError(f"Cek input: {label} harus angka, bukan {nilai!r}")
    if not math.isfinite(float(nilai)):
        raise InputError(f"Cek input: {label} tidak boleh NaN atau tak hingga")
    if float(nilai) < minimum:
        raise InputError(f"Cek input: {label} tidak boleh kurang dari {minimum:g} (sekarang {nilai:g})")
    if maksimum is not None and float(nilai) >= maksimum:
        raise InputError(f"Cek input: {label} harus kurang dari {maksimum:g} (sekarang {nilai:g})")
    return float(nilai)


def baca_produk(data: dict) -> dict:
    """Validasi satu produk dari JSON dan kembalikan salinan yang sudah dinormalkan."""
    if not isinstance(data, dict):
        raise InputError("Cek input: isi berkas harus objek JSON, bukan daftar")
    nama = str(data.get("nama") or "").strip()
    if not nama:
        raise InputError("Cek input: 'nama' produk wajib diisi")
    hasil_unit = cek_angka(data.get("hasil_unit"), "hasil_unit", minimum=1)
    if hasil_unit != int(hasil_unit):
        raise InputError(f"Cek input: hasil_unit harus bilangan bulat (sekarang {hasil_unit:g})")
    komponen = data.get("komponen")
    if not isinstance(komponen, list) or not komponen:
        raise InputError("Cek input: 'komponen' harus daftar berisi minimal satu biaya")
    rapi = []
    for urutan, item in enumerate(komponen, start=1):
        if not isinstance(item, dict):
            raise InputError(f"Cek input: komponen ke-{urutan} harus objek berisi nama, jenis, biaya")
        label = str(item.get("nama") or "").strip() or f"komponen ke-{urutan}"
        jenis = str(item.get("jenis") or "").strip()
        if jenis not in JENIS_KOMPONEN:
            raise InputError(
                f"Cek input: jenis komponen '{label}' harus salah satu dari {', '.join(JENIS_KOMPONEN)}"
            )
        biaya = cek_angka(item.get("biaya"), f"biaya '{label}'", minimum=0)
        rapi.append({"nama": label, "jenis": jenis, "biaya": biaya})
    return {"nama": nama, "hasil_unit": int(hasil_unit), "komponen": rapi}


def hitung_hpp(produk: dict) -> dict:
    """HPP per unit beserta rincian kontribusi setiap komponen."""
    produk = baca_produk(produk)
    hasil_unit = produk["hasil_unit"]
    rincian = []
    total_batch = 0.0
    for item in produk["komponen"]:
        total = item["biaya"] if item["jenis"] == "per_batch" else item["biaya"] * hasil_unit
        total_batch += total
        rincian.append(
            {
                "nama": item["nama"],
                "jenis": item["jenis"],
                "biaya": item["biaya"],
                "total_batch": total,
                "per_unit": total / hasil_unit,
            }
        )
    return {
        "nama": produk["nama"],
        "hasil_unit": hasil_unit,
        "total_batch": total_batch,
        "hpp_unit": total_batch / hasil_unit,
        "rincian": rincian,
    }


def bulatkan(harga: float, kelipatan: int) -> float:
    """Bulatkan ke atas ke kelipatan tertentu supaya harga tidak pernah turun di bawah hitungan."""
    if kelipatan < 0:
        raise InputError("Cek input: kelipatan pembulatan tidak boleh negatif")
    if kelipatan == 0:
        return float(harga)
    return float(math.ceil(harga / kelipatan) * kelipatan)


def harga_jual(hpp_unit: float, metode: str = "margin", nilai: float = 30, kelipatan: int = 100) -> dict:
    """Harga jual dari margin (persen dari harga jual) atau markup (persen dari HPP)."""
    hpp_unit = cek_angka(hpp_unit, "hpp_unit", minimum=0)
    if metode not in METODE:
        raise InputError(f"Cek input: metode harus salah satu dari {', '.join(METODE)}")
    nilai = cek_angka(nilai, f"nilai {metode}", minimum=0, maksimum=100 if metode == "margin" else None)
    if metode == "margin":
        harga = hpp_unit / (1 - nilai / 100)
    else:
        harga = hpp_unit * (1 + nilai / 100)
    harga = bulatkan(harga, kelipatan)
    laba = harga - hpp_unit
    return {
        "metode": metode,
        "nilai": nilai,
        "kelipatan": kelipatan,
        "hpp_unit": hpp_unit,
        "harga_jual": harga,
        "laba_unit": laba,
        "margin_persen": (laba / harga * 100) if harga else 0.0,
        "markup_persen": (laba / hpp_unit * 100) if hpp_unit else 0.0,
    }


def simulasi(hpp_unit: float, harga: float, diskon: float = 0, biaya_platform: float = 0) -> dict:
    """Laba dan margin setelah diskon dan potongan platform (persen dari harga setelah diskon)."""
    hpp_unit = cek_angka(hpp_unit, "hpp_unit", minimum=0)
    harga = cek_angka(harga, "harga", minimum=0)
    diskon = cek_angka(diskon, "diskon", minimum=0, maksimum=100)
    biaya_platform = cek_angka(biaya_platform, "biaya_platform", minimum=0, maksimum=100)
    setelah_diskon = harga * (1 - diskon / 100)
    potongan = setelah_diskon * (biaya_platform / 100)
    diterima = setelah_diskon - potongan
    laba = diterima - hpp_unit
    return {
        "harga": harga,
        "diskon_persen": diskon,
        "biaya_platform_persen": biaya_platform,
        "harga_setelah_diskon": setelah_diskon,
        "potongan_platform": potongan,
        "diterima": diterima,
        "laba_unit": laba,
        "margin_persen": (laba / diterima * 100) if diterima else 0.0,
        "rugi": laba < 0,
    }


def harga_minimum(
    hpp_unit: float, margin: float = 30, biaya_platform: float = 0, diskon: float = 0, kelipatan: int = 100
) -> dict:
    """Harga terkecil agar margin target tetap tercapai setelah diskon dan potongan platform."""
    hpp_unit = cek_angka(hpp_unit, "hpp_unit", minimum=0)
    margin = cek_angka(margin, "margin", minimum=0, maksimum=100)
    biaya_platform = cek_angka(biaya_platform, "biaya_platform", minimum=0, maksimum=100)
    diskon = cek_angka(diskon, "diskon", minimum=0, maksimum=100)
    penyebut = (1 - margin / 100) * (1 - biaya_platform / 100) * (1 - diskon / 100)
    harga = bulatkan(hpp_unit / penyebut, kelipatan)
    cek = simulasi(hpp_unit, harga, diskon=diskon, biaya_platform=biaya_platform)
    return {
        "harga_minimum": harga,
        "margin_target": margin,
        "margin_tercapai": cek["margin_persen"],
        "laba_unit": cek["laba_unit"],
        "kelipatan": kelipatan,
    }


def rupiah(nilai: float) -> str:
    return "Rp" + f"{round(nilai):,}".replace(",", ".")


def laporan_teks(produk: dict, harga: dict | None) -> str:
    baris = [
        f"Produk     : {produk['nama']}",
        f"Hasil      : {produk['hasil_unit']} unit per batch",
        f"Biaya batch: {rupiah(produk['total_batch'])}",
        "",
        f"{'Komponen':28} {'Jenis':10} {'Total batch':>14} {'Per unit':>12}",
    ]
    for item in produk["rincian"]:
        baris.append(
            f"{item['nama'][:28]:28} {item['jenis']:10} {rupiah(item['total_batch']):>14} {rupiah(item['per_unit']):>12}"
        )
    baris.append(f"\nHPP per unit: {rupiah(produk['hpp_unit'])}")
    if harga:
        baris.extend(
            [
                f"Harga jual  : {rupiah(harga['harga_jual'])} "
                f"({harga['metode']} {harga['nilai']:g}%, dibulatkan ke {harga['kelipatan']})",
                f"Laba/unit   : {rupiah(harga['laba_unit'])} | margin {harga['margin_persen']:.1f}% "
                f"| markup {harga['markup_persen']:.1f}%",
            ]
        )
    return "\n".join(baris)


def laporan_simulasi(hasil: dict) -> str:
    status = "RUGI" if hasil["rugi"] else "laba"
    return "\n".join(
        [
            f"Harga              : {rupiah(hasil['harga'])}",
            f"Setelah diskon {hasil['diskon_persen']:g}% : {rupiah(hasil['harga_setelah_diskon'])}",
            f"Potongan platform {hasil['biaya_platform_persen']:g}%: -{rupiah(hasil['potongan_platform'])}",
            f"Diterima           : {rupiah(hasil['diterima'])}",
            f"Laba per unit      : {rupiah(hasil['laba_unit'])} ({status})",
            f"Margin             : {hasil['margin_persen']:.1f}%",
        ]
    )


def baca_data(path: Path) -> dict:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        raise InputError(f"Cek input: berkas {path} tidak ditemukan")
    except json.JSONDecodeError as exc:
        raise InputError(f"Cek input: berkas {path} bukan JSON yang sah ({exc.msg})")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Kalkulator HPP & harga jual (offline, tanpa pustaka tambahan)")
    parser.add_argument("--version", action="version", version=f"%(prog)s {VERSION}")
    sub = parser.add_subparsers(dest="perintah", required=True)

    p_hitung = sub.add_parser("hitung", help="hitung HPP per unit dan harga jual dari berkas JSON")
    p_hitung.add_argument("--data", required=True, help="berkas JSON berisi nama, hasil_unit, komponen")
    p_hitung.add_argument("--metode", choices=METODE, default="margin")
    p_hitung.add_argument("--nilai", type=float, default=30.0, help="persen margin/markup (default 30)")
    p_hitung.add_argument("--bulat", type=int, default=100, dest="kelipatan", help="kelipatan pembulatan harga")
    p_hitung.add_argument("--json", action="store_true", help="cetak hasil sebagai JSON")

    p_sim = sub.add_parser("simulasi", help="simulasikan diskon dan potongan platform")
    p_sim.add_argument("--hpp", type=float, required=True)
    p_sim.add_argument("--harga", type=float, required=True)
    p_sim.add_argument("--diskon", type=float, default=0.0)
    p_sim.add_argument("--biaya-platform", type=float, default=0.0, dest="biaya_platform")
    p_sim.add_argument("--json", action="store_true")

    p_min = sub.add_parser("harga-minimum", help="harga terkecil untuk target margin")
    p_min.add_argument("--hpp", type=float, required=True)
    p_min.add_argument("--margin", type=float, default=30.0)
    p_min.add_argument("--biaya-platform", type=float, default=0.0, dest="biaya_platform")
    p_min.add_argument("--diskon", type=float, default=0.0)
    p_min.add_argument("--bulat", type=int, default=100, dest="kelipatan")
    p_min.add_argument("--json", action="store_true")

    args = parser.parse_args(argv)
    try:
        if args.perintah == "hitung":
            produk = hitung_hpp(baca_data(Path(args.data)))
            harga = harga_jual(produk["hpp_unit"], args.metode, args.nilai, args.kelipatan)
            if args.json:
                print(json.dumps({**produk, "harga": harga}, ensure_ascii=False, indent=2))
            else:
                print(laporan_teks(produk, harga))
        elif args.perintah == "simulasi":
            hasil = simulasi(args.hpp, args.harga, args.diskon, args.biaya_platform)
            if args.json:
                print(json.dumps(hasil, ensure_ascii=False, indent=2))
            else:
                print(laporan_simulasi(hasil))
        else:
            hasil = harga_minimum(args.hpp, args.margin, args.biaya_platform, args.diskon, args.kelipatan)
            if args.json:
                print(json.dumps(hasil, ensure_ascii=False, indent=2))
            else:
                print(
                    f"Harga minimum: {rupiah(hasil['harga_minimum'])} "
                    f"(margin target {hasil['margin_target']:g}%, tercapai {hasil['margin_tercapai']:.1f}%, "
                    f"laba/unit {rupiah(hasil['laba_unit'])})"
                )
    except InputError as exc:
        print(exc, file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
