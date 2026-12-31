"""Ukur ketepatan di 24 struk yang sudah ada kuncinya, lalu tulis HASIL-UJI.md. Butuh GEMINI_API_KEY.

    python uji.py            24 panggilan, foto apa adanya
    python uji.py --buruk    24 panggilan lagi, foto yang sama dikecilkan dan dikaburkan seperti kiriman ulang di chat

Yang sudah dibaca tidak dipanggil lagi. Hapus hasil_uji.jsonl untuk mengulang dari awal.
"""
import io
import json
import sys
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from PIL import Image, ImageFilter

from asisten import Asisten
from umum import MODEL, Laju, baca_kunci, buat_client, persen

DATA, CATATAN = Path("data"), Path("hasil_uji.jsonl")


def burukkan(isi, lebar=300):
    """Tiru foto yang dikirim ulang berkali-kali: kecil, agak kabur, dan dikompres berat."""
    im = Image.open(io.BytesIO(isi)).convert("RGB")
    im.thumbnail((lebar, lebar * 3))
    keluar = io.BytesIO()
    im.filter(ImageFilter.GaussianBlur(0.8)).save(keluar, "JPEG", quality=30)
    return keluar.getvalue()


def nilai(kunci, hasil):
    """Tiga ukuran per struk: totalnya tepat, semua harga barang tepat, dan apakah peringatannya menyala."""
    data = hasil["data"] or {"barang": [], "total": None}
    harga = lambda b: Counter(x["harga"] for x in b if x["harga"])  # noqa: E731  (barang gratis tidak dihitung)
    return {"total": data["total"] == kunci["total"], "harga": harga(data["barang"]) == harga(kunci["barang"]),
            "ditandai": bool(hasil["peringatan"])}


def bagian(judul, kunci, hasil):
    n, skor = len(hasil), {f: nilai(kunci[f], h) for f, h in hasil.items()}
    salah = sorted(f for f, s in skor.items() if not (s["total"] and s["harga"]))
    tertangkap = [f for f in salah if skor[f]["ditandai"]]
    ikut = sorted(f for f, s in skor.items() if s["ditandai"] and f not in salah)
    md = [f"## {judul}", "", "| Ukuran | Hasil |", "|---|---|",
          f"| Total tepat | {persen(sum(s['total'] for s in skor.values()), n)} |",
          f"| Semua harga barang tepat | {persen(sum(s['harga'] for s in skor.values()), n)} |",
          f"| Struk salah baca yang ditandai otomatis | {len(tertangkap)} dari {len(salah)} |",
          f"| Struk benar yang ikut ditandai | {len(ikut)} dari {n - len(salah)} |",
          f"| Waktu per struk, tengah | {sorted(h['detik'] for h in hasil.values())[n // 2]:.1f} detik |".replace(".", ","),
          f"| Token per struk, rata-rata | {sum(h['token_masuk'] for h in hasil.values()) // n} masuk, {sum(h['token_keluar'] for h in hasil.values()) // n} keluar |", ""]
    if salah or ikut:
        md += ["| Struk | Total kunci | Total dibaca | Harga cocok | Peringatan |", "|---|--:|--:|---|---|"]
        md += [f"| {f} | {kunci[f]['total']} | {(hasil[f]['data'] or {}).get('total')} | {'ya' if skor[f]['harga'] else 'tidak'} | {' '.join(hasil[f]['peringatan']) or 'tidak ada'} |"
               for f in salah + ikut] + [""]
    return md


def laporan(kunci, semua):
    md = ["# Hasil uji", "", f"Model `{MODEL}`. {len(kunci)} struk dari CORD v2, dengan kunci yang dibuat orang.", ""]
    for jenis, judul in (("asli", "Foto apa adanya"), ("buruk", "Foto yang sama, dikecilkan jadi lebar 300 piksel dan dikaburkan")):
        hasil = {b: h for (j, b), h in semua.items() if j == jenis}
        md += bagian(judul, kunci, hasil) if hasil else []
    md += ["## Batasan uji ini", "", "- Struknya dipilih yang kuncinya lengkap dan hitungannya cocok, jadi lebih mudah daripada struk di laci kasir.",
           "- CORD v2 adalah dataset publik sejak 2019. Modelnya mungkin pernah melihatnya saat dilatih, jadi ukur lagi dengan foto strukmu sendiri."]
    return "\n".join(md) + "\n"


if __name__ == "__main__":
    if not baca_kunci():
        sys.exit("Isi dulu GEMINI_API_KEY di environment variable.")
    kunci = json.loads((DATA / "kunci.json").read_text(encoding="utf-8"))
    semua = {}
    if CATATAN.exists():
        semua = {(b["jenis"], b["berkas"]): b["hasil"] for b in map(json.loads, CATATAN.read_text(encoding="utf-8").splitlines())}
    bot, jenis = Asisten(buat_client(baca_kunci()), MODEL), "buruk" if "--buruk" in sys.argv else "asli"

    laju = Laju()

    def baca(berkas):
        laju.tunggu()
        isi = (DATA / "struk" / berkas).read_bytes()
        return berkas, bot.baca(burukkan(isi) if jenis == "buruk" else isi)

    with ThreadPoolExecutor(3) as kolam, CATATAN.open("a", encoding="utf-8") as f:
        for berkas, h in kolam.map(baca, [b for b in kunci if (jenis, b) not in semua]):
            semua[(jenis, berkas)] = h
            f.write(json.dumps({"jenis": jenis, "berkas": berkas, "hasil": h}, ensure_ascii=False) + "\n")
            f.flush()
            print(berkas, "ditandai" if h["peringatan"] else "dibaca", flush=True)
    Path("HASIL-UJI.md").write_text(laporan(kunci, semua), encoding="utf-8")
    print(Path("HASIL-UJI.md").read_text(encoding="utf-8"))
