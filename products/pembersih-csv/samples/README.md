# Contoh data

`pesanan-kotor.csv` meniru ekspor pesanan yang belum dirapikan: spasi berlebih, header
bercampur huruf besar, dua kolom kosong, dan baris kosong di tengah.

Coba:

```bash
python3 pembersih_csv.py samples/pesanan-kotor.csv
python3 pembersih_csv.py samples/pesanan-kotor.csv --out samples/pesanan-bersih.csv --report samples/ringkasan.json
```
