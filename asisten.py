"""Inti pembaca struk: foto masuk, tabel keluar, lalu hitungannya diperiksa. Dipakai app.py dan uji.py."""
import base64
import io  # noqa: F401  (dipakai di Tahap 5)
import json
import re
import time

from PIL import Image, ImageOps  # noqa: F401  (dipakai di Tahap 5)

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
# Tahap 2: tulis aturanmu. Yang perlu dijawab: angka disalin atau dihitung? Baris mana yang bukan barang? Kalau tidak terbaca, diisi apa?
ATURAN = """Kamu menyalin struk belanja jadi data."""


def siapkan_foto(isi, sisi=1200):
    """Siapkan foto sebelum dikirim. VERSI AWAL: fotonya dikirim apa adanya.

    Tahap 5. Foto HP menyimpan lokasi GPS di metadatanya, bisa miring, dan ukurannya beberapa MB. Tegakkan dengan
    ImageOps.exif_transpose, kecilkan dengan thumbnail, lalu simpan ulang sebagai JPEG tanpa metadata.
    """
    return isi


def rupiah(teks):
    """'Rp 28.000', '28,000', '9.500,00', dan '-60.000' jadi bilangan bulat. Teks tanpa angka jadi None.

    Tahap 3. VERSI AWAL: semua angka dirangkai, jadi '9.500,00' terbaca 950000. Struk mencampur titik dan koma: kapan
    pemisah berarti ribuan, dan kapan berarti sen?
    """
    angka = re.sub(r"\D", "", teks or "")
    return int(angka) if angka else None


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

    Tahap 4. Yang perlu ditandai: tidak ada barang, total tidak terbaca, jumlah barang tidak sama dengan subtotal, dan total yang
    tidak cocok dengan barang + pajak + layanan - diskon. Hati-hati, di sebagian struk harga barang sudah termasuk pajak.
    """
    return []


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
