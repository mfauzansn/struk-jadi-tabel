# Struk jadi tabel

Foto struk belanja masuk, tabel barang dan harga keluar, siap diunduh sebagai CSV. Struk yang hitungannya tidak cocok ditandai supaya diperiksa orang.
Dibuat untuk pemilik warung dan staf yang mengetik ulang struk pengeluaran satu per satu.

![Tampilan aplikasi: foto struk di kiri, tabel hasil di kanan](docs/aplikasi.png)

> Ini **contoh hasil jadi** untuk proyek portofolio Bootcamp AI Engineer anakdata. Kerangka untuk dikerjakan sendiri ada di branch [`main`](../../tree/main).

## Hasil uji

Diukur di 24 struk asli yang kuncinya dibuat orang ([HASIL-UJI.md](HASIL-UJI.md)).

| | Foto apa adanya | Foto kecil dan kabur |
|---|---|---|
| Total tepat | 24 dari 24 | 20 dari 24 |
| Semua harga barang tepat | 24 dari 24 | 15 dari 24 |
| Salah baca yang ditandai otomatis | tidak ada yang salah | 5 dari 9 |

**Kegagalan yang ditemukan:** pada foto selebar 300 piksel, 4 dari 9 struk yang salah baca lolos tanpa tanda. Model menebak angka yang saling cocok,
jadi penjumlahannya tetap benar. Karena itu aplikasi memberi peringatan untuk semua foto yang lebarnya di bawah 450 piksel.

## Cara kerjanya

```mermaid
flowchart LR
  F[Foto] --> S[Ditegakkan, dikecilkan, lokasi GPS dibuang]
  S --> G[Gemini: salin angka persis seperti tercetak]
  G --> R[Kode: '28,000' dan '9.500,00' jadi bilangan]
  R --> P{Barang + pajak + layanan = total?}
  P -->|ya| T[Tabel]
  P -->|tidak| W[Tabel dengan peringatan]
  T --> C[Dikoreksi orang, unduh CSV]
  W --> C
```

Model hanya menyalin. Mengubah teks jadi angka dan memeriksa penjumlahan dikerjakan kode biasa, supaya hasilnya selalu sama dan bisa dites.

## Menjalankan

```bash
pip install -r requirements.txt
python tes_asisten.py                # tes kode, tanpa API key
export GEMINI_API_KEY=...            # key gratis dari Google AI Studio
streamlit run app.py
python uji.py                        # ukur ketepatan di 24 struk
python uji.py --buruk                # ukur lagi dengan foto yang diburukkan
```

## Batasan

- Struk ujinya dipilih yang kuncinya lengkap, jadi lebih mudah daripada struk sungguhan di laci kasir.
- Barang dengan harga yang sama tidak dibedakan saat menilai, dan nama barang belum ikut dinilai.
- Foto dikirim ke Google. Di tier gratis, Google bisa memakainya untuk memperbaiki produknya, jadi jangan mengunggah struk yang memuat data pribadi.

## Sumber data

24 foto dari [CORD v2](https://huggingface.co/datasets/naver-clova-ix/cord-v2) (Park dkk., 2019, *CORD: A Consolidated Receipt Dataset for Post-OCR
Parsing*), lisensi [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Fotonya dikecilkan. Nama toko dan alamat sudah diburamkan oleh pembuat datasetnya.
