# Hasil uji

Model `gemini-3.5-flash-lite`. 24 struk dari CORD v2, dengan kunci yang dibuat orang.

## Foto apa adanya

| Ukuran | Hasil |
|---|---|
| Total tepat | 24 dari 24 (100%, rentang 86-100%) |
| Semua harga barang tepat | 24 dari 24 (100%, rentang 86-100%) |
| Struk salah baca yang ditandai otomatis | 0 dari 0 |
| Struk benar yang ikut ditandai | 0 dari 24 |
| Waktu per struk, tengah | 2,0 detik |
| Token per struk, rata-rata | 1216 masuk, 232 keluar |

## Foto yang sama, dikecilkan jadi lebar 300 piksel dan dikaburkan

| Ukuran | Hasil |
|---|---|
| Total tepat | 20 dari 24 (83%, rentang 64-93%) |
| Semua harga barang tepat | 15 dari 24 (62%, rentang 43-79%) |
| Struk salah baca yang ditandai otomatis | 5 dari 9 |
| Struk benar yang ikut ditandai | 1 dari 15 |
| Waktu per struk, tengah | 2,4 detik |
| Token per struk, rata-rata | 1216 masuk, 231 keluar |

| Struk | Total kunci | Total dibaca | Harga cocok | Peringatan |
|---|--:|--:|---|---|
| s03.jpg | 174600 | 77000 | tidak | tidak ada |
| s07.jpg | 281435 | 291435 | tidak | tidak ada |
| s09.jpg | 91000 | 95000 | tidak | tidak ada |
| s10.jpg | 377859 | 377659 | tidak | Jumlah barang 324.600 tidak sama dengan subtotal 325.600. |
| s12.jpg | 118000 | 118000 | tidak | tidak ada |
| s16.jpg | 145900 | 145900 | tidak | Jumlah barang 133.636 tidak sama dengan subtotal 132.636. |
| s20.jpg | 664329 | 664329 | tidak | Jumlah barang 569.800 tidak sama dengan subtotal 561.800. |
| s23.jpg | 1565938 | 1565938 | tidak | Jumlah barang 998.500 tidak sama dengan subtotal 1.341.500. |
| s24.jpg | 197450 | 197450 | tidak | Jumlah barang 180.500 tidak sama dengan subtotal 179.500. |
| s18.jpg | 148127 | 148127 | ya | Jumlah barang 184.500 tidak sama dengan subtotal 117.500. |

## Batasan uji ini

- Struknya dipilih yang kuncinya lengkap dan hitungannya cocok, jadi lebih mudah daripada struk di laci kasir.
- CORD v2 adalah dataset publik sejak 2019. Modelnya mungkin pernah melihatnya saat dilatih, jadi ukur lagi dengan foto strukmu sendiri.
