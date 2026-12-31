"""Tes kode tanpa API key dan tanpa internet. Jalankan: python tes_asisten.py

Gemini diganti ClientTiruan, jadi yang diuji hanya kodemu. Ketepatan modelnya diukur terpisah dengan uji.py.
"""
import io
import json
import sys
from types import SimpleNamespace

from PIL import Image

import asisten


class ClientTiruan:
    def __init__(self, jawaban):
        self.jawaban, self.diminta = jawaban, []
        self.interactions = SimpleNamespace(create=self._jawab)

    def _jawab(self, **isi):
        self.diminta.append(isi)
        return SimpleNamespace(output_text=self.jawaban, model=isi["model"],
                               usage=SimpleNamespace(total_input_tokens=10, total_output_tokens=3, total_thought_tokens=0))


def foto(lebar=3000, tinggi=4000, gps=True):
    im, exif, keluar = Image.new("RGB", (lebar, tinggi), "white"), Image.Exif(), io.BytesIO()
    if gps:
        exif.get_ifd(0x8825)[2] = (6.0, 10.0, 0.0)
    im.save(keluar, "JPEG", exif=exif)
    return keluar.getvalue()


def struk(barang, **angka):
    return {"barang": [{"nama": n, "jumlah": 1, "harga": h} for n, h in barang], **dict.fromkeys(asisten.ANGKA), **angka}


def rupiah_semua_bentuk():
    for teks, harap in {"28,000": 28000, "Rp 38.000": 38000, "Rp. 91,000": 91000, "9.500,00": 9500, "365000.00": 365000, "1,565,938": 1565938,
                        "-60.000": -60000, "111 000": 111000, "0": 0, "": None, "GRATIS": None}.items():
        hasil = asisten.rupiah(teks)
        assert hasil == harap, f"rupiah({teks!r}) seharusnya {harap}, hasilnya {hasil}."


def hitungan_cocok_tidak_ditandai():
    for s in (struk([("Es teh", 5000), ("Nasi", 20000)], total=25000),
              struk([("Nasi", 20000)], subtotal=20000, pajak=2000, layanan=1000, total=23000),
              struk([("Nasi", 20000)], subtotal=20000, pajak=1818, total=20000),  # harga sudah termasuk pajak
              struk([("Kue", 85500), ("Kue", 85500)], diskon=-85500, subtotal=85500, total=85500)):
        assert asisten.periksa(s) == [], f"Struk ini hitungannya benar, tapi ditandai: {asisten.periksa(s)}"


def salah_baca_ditandai():
    for s in (struk([("Es teh", 5000), ("Nasi", 26000)], total=25000), struk([("Nasi", 20000)], subtotal=26000, total=26000),
              struk([("Nasi", 20000)]), struk([], total=5000), None):
        assert asisten.periksa(s), f"Struk ini hitungannya salah, tapi lolos: {s}"


def jawaban_tidak_sah():
    for rusak in ("", "Maaf, fotonya buram.", '{"total": "5.000"}', '{"barang": "tidak ada"}'):
        c = ClientTiruan(rusak)
        h = asisten.Asisten(c, "model-uji").baca(foto(300, 400, False))
        assert h["data"] is None and h["peringatan"], f"Jawaban {rusak!r} seharusnya ditandai, hasilnya {h['data']}."


def jawaban_sah():
    isi = {"barang": [{"nama": "Latte", "jumlah": "2", "harga": "56.000"}], "subtotal": "56.000", "diskon": "", "layanan": "", "pajak": "5.600", "total": "61.600"}
    c = ClientTiruan(json.dumps(isi))
    h = asisten.Asisten(c, "model-uji").baca(foto(300, 400, False))
    assert h["data"]["barang"] == [{"nama": "Latte", "jumlah": 2, "harga": 56000}] and h["data"]["total"] == 61600 and not h["peringatan"]
    d = c.diminta[0]
    assert d["store"] is False and d["system_instruction"] == asisten.ATURAN and d["response_format"]["schema"] == asisten.SKEMA


def foto_dikecilkan_tanpa_lokasi():
    asli = foto()
    assert Image.open(io.BytesIO(asli)).getexif().get_ifd(0x8825), "Foto ujinya harus memuat GPS."
    im = Image.open(io.BytesIO(asisten.siapkan_foto(asli)))
    assert max(im.size) <= 2400 and im.size[0] <= 1200, f"Fotonya masih {im.size}, terlalu besar untuk dikirim."
    assert not im.getexif().get_ifd(0x8825), "Lokasi GPS ikut terkirim bersama fotonya."


TES = [("angka", rupiah_semua_bentuk), ("periksa", hitungan_cocok_tidak_ditandai), ("periksa", salah_baca_ditandai),
       ("jawaban", jawaban_sah), ("jawaban", jawaban_tidak_sah), ("privasi", foto_dikecilkan_tanpa_lokasi)]


def main():
    lulus = 0
    for bagian, tes in TES:
        nama = f"{bagian}: {tes.__name__}"
        try:
            tes()
            lulus += 1
            print(f"LULUS  {nama}")
        except AssertionError as e:
            print(f"BELUM  {nama}\n       {e}")
        except Exception as e:
            print(f"GALAT  {nama}\n       {type(e).__name__}: {e}")
    print(f"\n{lulus} dari {len(TES)} tes lulus.")
    return lulus == len(TES)


if __name__ == "__main__":
    sys.exit(0 if main() else 1)
