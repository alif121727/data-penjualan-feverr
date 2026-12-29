"""Tes Kalkulator HPP & Harga Jual. Jalankan: python3 -m unittest discover -s tests"""

from __future__ import annotations

import json
import subprocess
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
PRODUCT = HERE.parent
sys.path.insert(0, str(PRODUCT))

import kalkulator_hpp as tool  # noqa: E402

SAMPLES = PRODUCT / "samples"


def produk_contoh(**ubah) -> dict:
    data = {
        "nama": "Sambal Botol",
        "hasil_unit": 40,
        "komponen": [
            {"nama": "Bahan", "jenis": "per_batch", "biaya": 180000},
            {"nama": "Botol", "jenis": "per_unit", "biaya": 1200},
        ],
    }
    data.update(ubah)
    return data


class HitungHppTest(unittest.TestCase):
    def test_per_batch_dan_per_unit_dijumlah_benar(self):
        hasil = tool.hitung_hpp(produk_contoh())
        # 180.000 + (1.200 x 40) = 228.000 untuk 40 unit
        self.assertAlmostEqual(hasil["total_batch"], 228000)
        self.assertAlmostEqual(hasil["hpp_unit"], 5700)

    def test_rincian_per_unit_menjumlah_sama_dengan_hpp(self):
        hasil = tool.hitung_hpp(produk_contoh())
        jumlah = sum(item["per_unit"] for item in hasil["rincian"])
        self.assertAlmostEqual(jumlah, hasil["hpp_unit"])

    def test_komponen_per_unit_dikalikan_jumlah_unit(self):
        hasil = tool.hitung_hpp(produk_contoh(hasil_unit=10))
        botol = [i for i in hasil["rincian"] if i["nama"] == "Botol"][0]
        self.assertAlmostEqual(botol["total_batch"], 12000)
        self.assertAlmostEqual(botol["per_unit"], 1200)

    def test_contoh_sambal_sesuai_readme(self):
        hasil = tool.hitung_hpp(tool.baca_data(SAMPLES / "sambal-botol.json"))
        self.assertAlmostEqual(hasil["hpp_unit"], 9175)
        self.assertEqual(hasil["hasil_unit"], 40)

    def test_contoh_kaos_sesuai_readme(self):
        hasil = tool.hitung_hpp(tool.baca_data(SAMPLES / "kaos-sablon.json"))
        self.assertAlmostEqual(hasil["hpp_unit"], 61700)


class HargaJualTeleTest(unittest.TestCase):
    def test_metode_margin_memakai_harga_jual_sebagai_basis(self):
        hasil = tool.harga_jual(10000, "margin", 25, kelipatan=0)
        self.assertAlmostEqual(hasil["harga_jual"], 10000 / 0.75)

    def test_metode_markup_memakai_hpp_sebagai_basis(self):
        hasil = tool.harga_jual(10000, "markup", 25, kelipatan=0)
        self.assertAlmostEqual(hasil["harga_jual"], 12500)
        self.assertAlmostEqual(hasil["margin_persen"], 20.0)

    def test_pembulatan_selalu_ke_atas(self):
        # 9.175 / 0,7 = 13.107,14 -> naik ke 13.200, bukan 13.100
        hasil = tool.harga_jual(9175, "margin", 30, kelipatan=100)
        self.assertEqual(hasil["harga_jual"], 13200)
        self.assertGreaterEqual(hasil["harga_jual"], 9175 / 0.7)

    def test_bulatkan_nol_tidak_mengubah_angka(self):
        self.assertAlmostEqual(tool.bulatkan(13107.14, 0), 13107.14)


class SimulasiTest(unittest.TestCase):
    def test_tanpa_diskon_dan_potongan(self):
        hasil = tool.simulasi(5000, 10000)
        self.assertAlmostEqual(hasil["laba_unit"], 5000)
        self.assertAlmostEqual(hasil["margin_persen"], 50.0)
        self.assertFalse(hasil["rugi"])

    def test_diskon_dan_potongan_dihitung_berurutan(self):
        hasil = tool.simulasi(9175, 15000, diskon=10, biaya_platform=8)
        self.assertAlmostEqual(hasil["harga_setelah_diskon"], 13500)
        self.assertAlmostEqual(hasil["potongan_platform"], 1080)
        self.assertAlmostEqual(hasil["laba_unit"], 3245)

    def test_diskon_besar_menghasilkan_rugi(self):
        hasil = tool.simulasi(10000, 12000, diskon=30)
        self.assertLess(hasil["laba_unit"], 0)
        self.assertTrue(hasil["rugi"])


class HargaMinimumTest(unittest.TestCase):
    def test_margin_target_tercapai_setelah_diskon_dan_potongan(self):
        hasil = tool.harga_minimum(9175, margin=30, biaya_platform=8, diskon=10)
        self.assertEqual(hasil["harga_minimum"], 15900)
        self.assertGreaterEqual(hasil["margin_tercapai"], 30)

    def test_harga_minimum_tanpa_potongan_sama_dengan_margin_biasa(self):
        hasil = tool.harga_minimum(8000, margin=20, kelipatan=0)
        self.assertAlmostEqual(hasil["harga_minimum"], 10000)

    def test_persen_tinggi_membuat_harga_minimum_melonjak(self):
        hasil = tool.harga_minimum(8000, margin=90, biaya_platform=50, diskon=50, kelipatan=0)
        # 8.000 / (0,1 x 0,5 x 0,5) = 320.000
        self.assertAlmostEqual(hasil["harga_minimum"], 320000)
        self.assertGreaterEqual(hasil["margin_tercapai"], 90)


class ValidasiTest(unittest.TestCase):
    def test_nama_kosong_ditolak(self):
        with self.assertRaises(tool.InputError):
            tool.hitung_hpp(produk_contoh(nama="   "))

    def test_hasil_unit_nol_ditolak(self):
        with self.assertRaises(tool.InputError) as ctx:
            tool.hitung_hpp(produk_contoh(hasil_unit=0))
        self.assertIn("hasil_unit", str(ctx.exception))

    def test_jenis_komponen_tidak_dikenal_ditolak(self):
        data = produk_contoh()
        data["komponen"][0]["jenis"] = "per_kemasan"
        with self.assertRaises(tool.InputError) as ctx:
            tool.hitung_hpp(data)
        self.assertIn("per_batch", str(ctx.exception))

    def test_biaya_negatif_ditolak(self):
        data = produk_contoh()
        data["komponen"][0]["biaya"] = -500
        with self.assertRaises(tool.InputError):
            tool.hitung_hpp(data)

    def test_biaya_berupa_teks_ditolak(self):
        data = produk_contoh()
        data["komponen"][0]["biaya"] = "180000"
        with self.assertRaises(tool.InputError) as ctx:
            tool.hitung_hpp(data)
        self.assertIn("harus angka", str(ctx.exception))

    def test_margin_seratus_persen_ditolak(self):
        with self.assertRaises(tool.InputError):
            tool.harga_jual(10000, "margin", 100)

    def test_diskon_seratus_persen_ditolak(self):
        with self.assertRaises(tool.InputError):
            tool.simulasi(5000, 10000, diskon=100)

    def test_komponen_kosong_ditolak(self):
        with self.assertRaises(tool.InputError):
            tool.hitung_hpp(produk_contoh(komponen=[]))


class CliTest(unittest.TestCase):
    def jalankan(self, *args: str) -> subprocess.CompletedProcess:
        return subprocess.run(
            [sys.executable, str(PRODUCT / "kalkulator_hpp.py"), *args],
            capture_output=True,
            text=True,
            cwd=PRODUCT,
        )

    def test_hitung_teks_memuat_hpp_dan_harga(self):
        hasil = self.jalankan("hitung", "--data", "samples/sambal-botol.json")
        self.assertEqual(hasil.returncode, 0, hasil.stderr)
        self.assertIn("HPP per unit: Rp9.175", hasil.stdout)
        self.assertIn("Harga jual", hasil.stdout)

    def test_hitung_json_bisa_dibaca_ulang(self):
        hasil = self.jalankan("hitung", "--data", "samples/kaos-sablon.json", "--json")
        self.assertEqual(hasil.returncode, 0, hasil.stderr)
        data = json.loads(hasil.stdout)
        self.assertAlmostEqual(data["hpp_unit"], 61700)
        self.assertEqual(data["harga"]["metode"], "margin")

    def test_simulasi_via_cli(self):
        hasil = self.jalankan("simulasi", "--hpp", "9175", "--harga", "15000", "--diskon", "10", "--biaya-platform", "8")
        self.assertEqual(hasil.returncode, 0, hasil.stderr)
        self.assertIn("Laba per unit", hasil.stdout)
        self.assertIn("26.1%", hasil.stdout)

    def test_berkas_hilang_keluar_kode_dua(self):
        hasil = self.jalankan("hitung", "--data", "samples/tidak-ada.json")
        self.assertEqual(hasil.returncode, 2)
        self.assertIn("Cek input", hasil.stderr)

    def test_berkas_bukan_json_keluar_kode_dua(self):
        salah = PRODUCT / "samples" / "salah.json"
        salah.write_text("{bukan json", encoding="utf-8")
        try:
            hasil = self.jalankan("hitung", "--data", "samples/salah.json")
            self.assertEqual(hasil.returncode, 2)
            self.assertIn("bukan JSON yang sah", hasil.stderr)
        finally:
            salah.unlink()


if __name__ == "__main__":
    unittest.main()
