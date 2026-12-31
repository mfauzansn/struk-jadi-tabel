import io
import json
from pathlib import Path

import pandas as pd
import streamlit as st
from PIL import Image

from asisten import Asisten, periksa
from umum import MODEL, baca_kunci, buat_client, catat, dengan_cadangan, kode_galat, pesan_galat

BATAS_FOTO = 10  # per kunjungan. Satu foto = satu panggilan model
LEBAR_MINIMAL = 450  # piksel. Di bawah ini salah bacanya bisa lolos dari pemeriksaan hitungan, lihat HASIL-UJI.md
CONTOH = Path(__file__).with_name("data") / "struk"

st.set_page_config(page_title="Struk jadi tabel", layout="wide")
st.title("Struk jadi tabel")
st.caption("Foto struk belanja jadi tabel yang bisa diunduh. Struk yang hitungannya tidak cocok ditandai supaya kamu cek dulu.")
st.info("Foto dikirim ke Gemini API milik Google untuk dibaca, dan Google bisa memakainya untuk memperbaiki produknya. "
        "Tutup nama, nomor kartu, dan nomor HP di struk sebelum difoto.")

kunci = baca_kunci()
if not kunci:
    st.warning("GEMINI_API_KEY belum diisi di Secrets aplikasi.")
    st.stop()


@st.cache_resource
def siapkan(kunci):
    return Asisten(buat_client(kunci), MODEL)


st.session_state.setdefault("hasil", {})
hasil = st.session_state["hasil"]
unggahan = st.file_uploader("Foto struk", type=["jpg", "jpeg", "png"], accept_multiple_files=True)
contoh = st.selectbox("Atau coba struk contoh", ["-"] + sorted(f.name for f in CONTOH.glob("*.jpg")))
foto = {f"{f.name} ({f.size})": f.getvalue() for f in unggahan or []}
if contoh != "-":
    foto[contoh] = (CONTOH / contoh).read_bytes()

belum = [n for n in foto if n not in hasil]
if belum and st.button(f"Baca {len(belum)} struk", type="primary"):
    for nama in belum:
        if len(hasil) >= BATAS_FOTO:
            st.warning(f"Batas {BATAS_FOTO} foto per kunjungan sudah tercapai.")
            break
        with st.spinner(f"Membaca {nama}..."):
            try:
                h = dengan_cadangan(lambda model: siapkan(kunci).baca(foto[nama], model=model))
            except Exception as e:
                catat("galat", kode=kode_galat(e))
                st.error(pesan_galat(e))
                break
        catat("baca", **{k: h[k] for k in ("model", "detik", "token_masuk", "token_keluar")}, peringatan=len(h["peringatan"]))
        hasil[nama] = h
    else:
        st.rerun()

semua = []
for nama in [n for n in foto if n in hasil]:
    data = hasil[nama]["data"] or {"barang": [], "subtotal": None, "diskon": None, "layanan": None, "pajak": None, "total": None}
    st.divider()
    kiri, kanan = st.columns([1, 2])
    kiri.image(foto[nama], caption=nama)
    with kanan:
        tabel = st.data_editor(pd.DataFrame(data["barang"], columns=["nama", "jumlah", "harga"]), num_rows="dynamic",
                               hide_index=True, key=f"tabel-{nama}")
        baris = [{"nama": str(b["nama"] or ""), "jumlah": int(b["jumlah"] or 1), "harga": int(b["harga"] or 0)}
                 for b in json.loads(tabel.to_json(orient="records"))]
        total = st.number_input("Total", value=data["total"] or 0, step=100, key=f"total-{nama}")
        kini = {**data, "barang": baris, "total": total or None}
        pesan = periksa(kini)
        if min(Image.open(io.BytesIO(foto[nama])).size) < LEBAR_MINIMAL:
            pesan.append("Fotonya kecil, jadi cocokkan semua angkanya dengan struk asli.")
        if pesan:
            st.warning("Perlu dicek: " + " ".join(pesan))
        else:
            st.success("Hitungannya cocok.")
        rinci = [f"{k} {data[k]:,}".replace(",", ".") for k in ("subtotal", "diskon", "layanan", "pajak") if data[k]]
        if rinci:
            st.caption(", ".join(rinci))
    semua += [{"struk": nama, **b, "total_struk": total, "perlu_dicek": bool(pesan)} for b in baris]

if semua:
    st.divider()
    st.download_button("Unduh CSV", pd.DataFrame(semua).to_csv(index=False).encode("utf-8-sig"), "struk.csv", "text/csv")
st.caption(f"Sisa foto di kunjungan ini: {BATAS_FOTO - len(hasil)}")
