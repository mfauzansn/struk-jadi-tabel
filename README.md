# Struk jadi tabel (kerangka)

Proyek portofolio AI Engineer dengan **foto struk asli dari Indonesia**. Aplikasinya membaca foto struk, mengubahnya jadi tabel, lalu menandai struk yang
hitungannya tidak cocok. Kasusnya ada di hampir semua kantor: seseorang mengetik ulang struk pengeluaran satu per satu.

## Mulai

1. Klik **Use this template → Create a new repository**.
2. Buka di Codespaces atau laptop (Python 3.12), lalu jalankan:

   ```bash
   pip install -r requirements.txt
   python tes_asisten.py
   ```

3. Isi `GEMINI_API_KEY` di environment variable, lalu `streamlit run app.py`.

Aplikasinya sudah jalan sejak awal, tapi angkanya belum bisa dipercaya. `tes_asisten.py` menulis `LULUS` atau `BELUM` untuk enam syarat, tanpa API key.
Di awal dua yang lulus.

Tab **Actions** menjalankan tes yang sama tiap kali kamu push. Tandanya merah sampai semua tes lulus, dan itu wajar selama tahapnya belum selesai.

## Tahapnya

| Tahap | Yang jadi | Tes yang jadi LULUS |
|---|---|---|
| 1. Kenali datanya | lihat 24 foto di `data/struk`, tulis tiga hal yang bikin struk sulit dibaca | - |
| 2. Aturan untuk model | `ATURAN` di `asisten.py` | - |
| 3. Teks jadi angka | `rupiah()` | angka |
| 4. Periksa hitungannya | `periksa()` | periksa, jawaban tidak sah |
| 5. Foto yang aman | `siapkan_foto()` membuang lokasi GPS | privasi |
| 6. Ukur ketepatannya | `python uji.py` dan `python uji.py --buruk`, `HASIL-UJI.md` | - |
| 7. Tayang dan README | Streamlit Community Cloud, README dengan hasil uji dan satu kegagalan | - |

Panduan tiap tahap ada di LMS, kelas Bootcamp AI Engineer, sesi **Proyek data asli**.

## Yang membuat proyek ini milikmu

Tambahkan minimal satu: foto strukmu sendiri sebagai soal uji (tutup dulu data pribadinya), kategori pengeluaran per barang, atau rekap per bulan.

## Contoh hasil jadi

Branch [`contoh-jadi`](https://github.com/mfauzansn/struk-jadi-tabel/tree/contoh-jadi) berisi satu cara menyelesaikannya. Buka sesudah kamu mencoba tiap tahap sendiri. Kalau dipakai untuk
portofolio, tulis bagian mana yang kamu kerjakan dan apa yang kamu ubah, karena itulah yang ditanyakan saat interview.

## Sumber data

24 foto dari [CORD v2](https://huggingface.co/datasets/naver-clova-ix/cord-v2) (Park dkk., 2019, *CORD: A Consolidated Receipt Dataset for Post-OCR
Parsing*), lisensi [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Fotonya dikecilkan. Nama toko dan alamat sudah diburamkan oleh pembuat datasetnya.
