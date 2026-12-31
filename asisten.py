"""Inti pembaca struk: foto masuk, tabel keluar, lalu hitungannya diperiksa. Dipakai app.py dan uji.py."""
import base64
import io
import json
import re
import time

from PIL import Image, ImageOps

from umum import token, ulang

ANGKA = ("subtotal", "diskon", "layanan", "pajak", "total")
SKEMA = {
    "type": "object",
    "properties": {
        "barang": {"type": "array", "items": {
            "type": "object", "required": ["nama", "jumlah", "harga"],
            "properties": {"nama": {"type": "string"}, "jumlah": {"type": "string"},
                           "harga": {"type": "string", "description": "Harga satu baris, sesudah dikali jumlah."}}}},
        **{k: {"type": "string", "description": "Kosongkan kalau tidak tercetak."} for k in ANGKA},
    },
    "required": ["barang", *ANGKA],
}
ATURAN = """Kamu menyalin struk belanja jadi data.
Salin angka persis seperti tercetak, termasuk titik dan komanya. Jangan menghitung sendiri dan jangan menebak.
Satu baris barang di struk jadi satu isi "barang", termasuk barang gratis atau tambahan yang harganya 0.
Baris diskon, layanan (service), pajak (tax, PB1, PPN), subtotal, tunai, dan kembalian tidak masuk "barang".
Kalau sebuah angka tidak tercetak atau tidak terbaca, isi teks kosong.
Kalau fotonya sama sekali tidak memuat struk, kosongkan semuanya."""


def siapkan_foto(isi, sisi=1200):
    """Tegakkan, kecilkan, dan buang metadata foto (lokasi GPS ikut tersimpan di foto HP). Hasilnya JPEG."""
    foto = ImageOps.exif_transpose(Image.open(io.BytesIO(isi))).convert("RGB")
    foto.thumbnail((sisi, sisi * 2))
    keluar = io.BytesIO()
    foto.save(keluar, "JPEG", quality=85)
    return keluar.getvalue()


def rupiah(teks):
    """'Rp 28.000', '28,000', '9.500,00', dan '-60.000' jadi bilangan bulat. Teks tanpa angka jadi None.

    Struk mencampur titik dan koma. Aturannya: pemisah yang diikuti tepat dua angka di ujung adalah sen, sisanya pemisah ribuan.
    """
    bersih = re.sub(r"[^\d.,-]", "", teks or "").strip(".,")
    bersih = re.sub(r"(?<=\d)[.,]\d{2}$", "", bersih)
    angka = re.sub(r"\D", "", bersih)
    return (-1 if "-" in bersih else 1) * int(angka) if angka else None


def baca_jawaban(teks_json):
    """Teks JSON dari model jadi dictionary berisi bilangan. Jawaban yang tidak sah jadi None."""
    try:
        isi = json.loads(teks_json or "")
        barang = [{"nama": str(b["nama"]).strip(), "jumlah": max(1, rupiah(str(b["jumlah"])) or 1), "harga": rupiah(str(b["harga"])) or 0}
                  for b in isi["barang"]]
        return {"barang": barang, **{k: rupiah(str(isi.get(k) or "")) for k in ANGKA}}
    except (ValueError, KeyError, TypeError):
        return None


def periksa(data, toleransi=100):
    """Periksa hitungan struk tanpa kunci jawaban. Hasilnya daftar peringatan; kosong berarti hitungannya cocok.

    Salah baca satu angka hampir selalu merusak penjumlahan, jadi struk yang salah bisa disaring untuk dicek orang.
    """
    if not data or not data["barang"]:
        return ["Tidak ada barang yang terbaca."]
    pesan, jumlah = [], sum(b["harga"] for b in data["barang"])
    diskon = abs(data["diskon"] or 0)
    if data["total"] is None:
        pesan.append("Total tidak terbaca.")
    if data["subtotal"] is not None and min(abs(jumlah - data["subtotal"]), abs(jumlah - diskon - data["subtotal"])) > toleransi:
        pesan.append(f"Jumlah barang {jumlah:,} tidak sama dengan subtotal {data['subtotal']:,}.".replace(",", "."))
    if data["total"] is not None:
        dasar = {jumlah, jumlah - diskon} | ({data["subtotal"], data["subtotal"] - diskon} if data["subtotal"] is not None else set())
        tambah = {0, data["layanan"] or 0, data["pajak"] or 0, (data["layanan"] or 0) + (data["pajak"] or 0)}
        if min(abs(d + t - data["total"]) for d in dasar for t in tambah) > toleransi:
            total = f"{data['total']:,}".replace(",", ".")
            pesan.append(f"Total {total} tidak cocok dengan hitungan dari barang, pajak, dan layanan.")
    return pesan


class Asisten:
    def __init__(self, client, model):
        self.client, self.model = client, model

    def baca(self, isi_foto, model=None):
        """Satu foto (bytes) masuk, satu dictionary keluar: data, peringatan, dan ukuran pemakaiannya."""
        foto, mulai = siapkan_foto(isi_foto), time.time()
        it = ulang(lambda: self.client.interactions.create(
            model=model or self.model, system_instruction=ATURAN, store=False,
            input=[{"type": "text", "text": "Salin struk di foto ini."},
                   {"type": "image", "data": base64.b64encode(foto).decode(), "mime_type": "image/jpeg"}],
            response_format={"type": "text", "mime_type": "application/json", "schema": SKEMA}))
        data = baca_jawaban(it.output_text)
        return {"data": data, "peringatan": periksa(data), "detik": round(time.time() - mulai, 2), "model": it.model, **token(it)}
