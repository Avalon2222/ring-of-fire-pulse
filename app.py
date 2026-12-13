"""The Pulse of the Ring of Fire — denyut gempa dan gunung api Indonesia.

Jalankan: ``streamlit run app.py``
"""

from __future__ import annotations

from datetime import datetime, timezone

import pandas as pd
import streamlit as st
from streamlit_folium import st_folium

from src import (
    aksesibel, analisis, cuplikan, dua_periode, glosarium, grafik, kamus_data, kesegaran, klasemen, laporan, mulai_cepat,
    panduan, pencarian, peta, sitasi, sumber, tautan,
)

st.set_page_config(page_title="The Pulse of the Ring of Fire", page_icon="🌋", layout="wide", initial_sidebar_state="expanded")

st.markdown(
    """
    <style>
    .blok-judul h1 {margin-bottom:0; font-size:2.3rem; letter-spacing:-0.02em}
    .blok-judul .tagline {color:#ff5a36; font-size:1.05rem; font-weight:600; margin:0 0 .3rem}
    .blok-judul .sub {color:#a9a79f; margin:0}
    div[data-testid="stMetricValue"] {font-size:1.6rem}
    .catatan {color:#a9a79f; font-size:.85rem}
    </style>
    """,
    unsafe_allow_html=True,
)


# ---------------------------------------------------------------------------
# Data
# ---------------------------------------------------------------------------

@st.cache_data(show_spinner="Memuat semua berkas data…")
def muat_tabel_pencarian():
    """Semua berkas tabel di data/ sebagai teks, dimuat sekali untuk kotak 🔍 Cari di semua data."""
    return pencarian.muat_semua()


@st.cache_data(show_spinner="Memuat berkas data berwaktu…")
def muat_tabel_periode():
    """Berkas data yang punya kolom waktu, dimuat sekali untuk 📆 Bandingkan dua periode."""
    return dua_periode.muat_berkas_waktu()

@st.cache_data(show_spinner="Memuat berkas data berkategori…")
def muat_tabel_klasemen():
    """Berkas data yang punya kolom kategori, dimuat sekali untuk 🏆 Klasemen."""
    return klasemen.muat_berkas_kategori()


@st.cache_data(show_spinner="Menyusun kamus data…")
def muat_kamus_data():
    """Ringkasan setiap kolom di semua berkas data, dibuat sekali untuk 📒 Kamus data."""
    return kamus_data.buat_kamus()


@st.cache_data(ttl=600, show_spinner="Mengambil data BMKG, USGS, dan MAGMA ...")
def muat(hari: int, magnitudo_min: float, offline: bool) -> sumber.HasilMuat:
    return sumber.muat_semua(hari=hari, magnitudo_min=magnitudo_min, paksa_offline=offline)


def format_menit(menit: float) -> str:
    if menit < 60:
        return f"{menit:.0f} menit lalu"
    if menit < 48 * 60:
        return f"{menit / 60:.1f} jam lalu"
    return f"{menit / 1440:.1f} hari lalu"


# ---------------------------------------------------------------------------
# Sidebar
# ---------------------------------------------------------------------------

with st.sidebar:
    # APA: nilai awal filter bisa datang dari URL, dibaca sekali per sesi. MENGAPA: tautan yang dibagikan
    # membuka tampilan yang sama, dan URL rusak cukup diabaikan.
    if "params_awal" not in st.session_state:
        st.session_state.params_awal = st.query_params.to_dict()
    params_url = st.session_state.params_awal

    st.markdown("### ⚙️ Settings")
    mode = st.radio("Data source", ["Live (BMKG + USGS + MAGMA)", "Offline (sample data)"],
                    index=1 if tautan.baca_pilihan(params_url, "sumber", ["live", "offline"], "live") == "offline" else 0)
    offline = mode.startswith("Offline")
    hari = st.select_slider("USGS catalog window", options=[7, 14, 30],
                            value=tautan.baca_pilihan(params_url, "hari", [7, 14, 30], 30), format_func=lambda h: f"{h} hari")
    mag_min = st.slider("Minimum magnitude", 2.5, 6.0, tautan.baca_angka(params_url, "mag", 2.5, 6.0, 2.5), 0.1)
    kelas = st.multiselect("Depth class", analisis.URUTAN_KEDALAMAN, default=analisis.URUTAN_KEDALAMAN)
    # APA: filter aktif ditulis ke URL. MENGAPA: alamat halaman bisa disalin untuk membagikan tampilan ini;
    # nilai bawaan tidak ditulis supaya tautan tetap pendek.
    nilai_url = {"sumber": "offline" if offline else "live", "hari": hari, "mag": mag_min}
    bawaan_url = {"sumber": "live", "hari": 30, "mag": 2.5}
    tautan.terapkan(st.query_params, tautan.buat_params(nilai_url, bawaan_url), list(bawaan_url))
    st.caption("🔗 Filter tersimpan di alamat halaman. Salin URL untuk membagikan tampilan ini.")

    st.markdown("### 🗺️ Map layers")
    tampil_gempa = st.checkbox("Earthquakes", True)
    tampil_gunung = st.checkbox("Volcanoes", True)
    tampil_heatmap = st.checkbox("Earthquake heatmap", False)
    tampil_palung = st.checkbox("Trench lines (approx.)", True)
    if st.button("🔄 Reload data", width="stretch"):
        muat.clear()
        st.rerun()
    st.markdown(
        '<p class="catatan">Data diperbarui otomatis tiap 10 menit. Jika jaringan gagal, aplikasi memakai data contoh.</p>',
        unsafe_allow_html=True,
    )

hasil = muat(hari, 2.5, offline)
gempa_semua = analisis.tambah_kolom(hasil.gempa)
gunung = hasil.gunung_api
gempa = gempa_semua[(gempa_semua["magnitudo"] >= mag_min) & (gempa_semua["kelas_kedalaman"].isin(kelas))].reset_index(drop=True)
sekarang = pd.Timestamp.now(tz="UTC")


# ---------------------------------------------------------------------------
# Judul dan status
# ---------------------------------------------------------------------------

st.markdown(
    """
    <div class="blok-judul">
      <h1>🌋 The Pulse of the Ring of Fire</h1>
      <p class="tagline">The ground never sleeps.</p>
      <p class="sub">Peta langsung gempa dan gunung api Indonesia dari BMKG, USGS, dan MAGMA Indonesia, beserta pola magnitudo, kedalaman, dan waktunya.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

if hasil.offline:
    rincian = "; ".join(hasil.kesalahan) if hasil.kesalahan else "mode offline dipilih"
    st.warning(f"Sebagian atau seluruh data berasal dari **data contoh** ({sumber.muat_sample()[2]['diambil']}). {rincian}", icon="📦")
else:
    waktu = hasil.waktu_ambil.astimezone(timezone.utc).strftime("%d %b %Y %H:%M UTC") if hasil.waktu_ambil else "-"
    st.caption(f"Data langsung · diambil {waktu} · {', '.join(f'{k}: {v}' for k, v in hasil.sumber_gempa.items())} · MAGMA: {hasil.sumber_gunung}")

if gempa.empty:
    st.error("Tidak ada gempa yang lolos filter. Turunkan magnitudo minimum atau tambah kelas kedalaman.")
    st.stop()

ring = analisis.ringkasan(gempa, sekarang)
dny = analisis.denyut(gempa, 24, sekarang)
siaga = gunung[gunung["level"] >= 3]

k1, k2, k3, k4, k5, k6 = st.columns(6)
k1.metric("Gempa tercatat", f"{ring['jumlah']:,}", f"{ring['per_hari']:.1f} per hari", delta_color="off")
k2.metric("Gempa terakhir", f"M {ring['terbaru']['magnitudo']:.1f}", format_menit(ring["menit_sejak_terbaru"]), delta_color="off")
k3.metric("Terbesar", f"M {ring['m_maks']:.1f}", f"{ring['terbesar']['kedalaman_km']:.0f} km", delta_color="off")
k4.metric("Denyut 24 jam", f"{dny['terakhir']} gempa", f"{dny['rasio']:.1f}× laju harian", delta_color="off")
k5.metric("Gunung Siaga/Awas", f"{len(siaga)}", ", ".join(siaga["nama"].head(3)) if not siaga.empty else "tidak ada", delta_color="off")
k6.metric("Energi (× bom Hiroshima)", f"{ring['energi_hiroshima']:.1f}×", f"M median {ring['m_median']:.1f}", delta_color="off")

# APA: tanggal terakhir tiap dataset + umurnya, ringkasannya tampil di sidebar.
# MENGAPA: pembaca langsung tahu seberapa baru data yang dilihat, dan pipeline pembaruan
# yang macet cepat terlihat.
KESEGARAN = [
    kesegaran.ringkas_dataset("Gempa" + (" (data contoh)" if hasil.offline else ""), gempa_semua["waktu_utc"],
                              "statis" if hasil.offline else "langsung"),
    kesegaran.ringkas_dataset("Level gunung api MAGMA", [sumber.muat_sample()[2]["diambil"] if hasil.offline else hasil.waktu_ambil],
                              "statis" if hasil.offline else "langsung", baris=len(gunung)),
]
st.sidebar.caption(kesegaran.teks_lencana(KESEGARAN[0]))
tampil_tips = st.sidebar.toggle("💡 Tips per tab", value=True,
                                 help="Satu tips singkat di atas setiap tab, berganti setiap hari.")


def tampilkan_tip(label: str) -> None:
    """Satu tips singkat di atas tab, berganti setiap hari (lihat src/panduan.py)."""
    tip = panduan.tip_hari_ini(label) if tampil_tips else None
    if tip:
        st.caption(panduan.teks_tip(tip))


LABEL_TAB = ["🗺️ Map", "📈 Patterns", "🌋 Volcanoes", "📋 Data & Sources", "🧭 How it works"]
# APA: tiga langkah pertama untuk pengunjung baru (lihat src/mulai_cepat.py). MENGAPA: aplikasi ini punya
# banyak tab; pengunjung yang baru datang langsung tahu harus mulai dari mana.
with st.expander(mulai_cepat.JUDUL, expanded=False):
    st.markdown(mulai_cepat.teks_mulai(LABEL_TAB))
tab_peta, tab_pola, tab_gunung, tab_data, tab_cara = st.tabs(LABEL_TAB)


# ---------------------------------------------------------------------------
# Tab Peta
# ---------------------------------------------------------------------------

with tab_peta:
    tampilkan_tip(LABEL_TAB[0])
    temuan = analisis.temuan_cepat(gempa)
    if temuan:
        st.markdown("**Temuan cepat:** " + " · ".join(temuan))
    kolom_peta, kolom_daftar = st.columns([3, 1.15])
    with kolom_daftar:
        st.markdown("#### Terbaru")
        terbaru = gempa.sort_values("waktu_utc", ascending=False).head(12)
        pilihan = st.selectbox(
            "Sorot gempa di peta",
            options=["(tidak ada)"] + terbaru["id"].tolist(),
            format_func=lambda i: "(tidak ada)" if i == "(tidak ada)" else f"M {terbaru.set_index('id').loc[i, 'magnitudo']:.1f} · {terbaru.set_index('id').loc[i, 'wilayah'][:34]}",
        )
        for _, r in terbaru.iterrows():
            warna = grafik.WARNA_KEDALAMAN.get(r["kelas_kedalaman"], "#999")
            st.markdown(
                f"<div style='border-left:3px solid {warna};padding:2px 8px;margin:4px 0'>"
                f"<b>M {r['magnitudo']:.1f}</b> · {r['kedalaman_km']:.0f} km<br>"
                f"<span style='font-size:.85rem'>{r['wilayah']}</span><br>"
                f"<span class='catatan'>{r['waktu_wib'].strftime('%d %b %H:%M')} WIB · {r['sumber']}</span></div>",
                unsafe_allow_html=True,
            )
    with kolom_peta:
        sorot = None if pilihan == "(tidak ada)" else pilihan
        if sorot is not None:
            baris = gempa.set_index("id").loc[sorot]
            pusat, zoom = (float(baris["lat"]), float(baris["lon"])), 7
        else:
            pusat, zoom = peta.PUSAT_INDONESIA, 5
        m = peta.buat_peta(gempa, gunung, tampil_gempa, tampil_gunung, tampil_heatmap, tampil_palung, pusat=pusat, zoom=zoom, sorot_id=sorot)
        st_folium(m, height=620, use_container_width=True, returned_objects=[])
        st.markdown(
            '<p class="catatan">Lingkaran: gempa, ukuran mengikuti magnitudo, warna mengikuti kedalaman. Segitiga: gunung api, warna mengikuti level MAGMA. '
            "Klik objek untuk rincian dan tautan ke sumber.</p>",
            unsafe_allow_html=True,
        )


# ---------------------------------------------------------------------------
# Tab Pola
# ---------------------------------------------------------------------------

with tab_pola:
    tampilkan_tip(LABEL_TAB[1])
    st.markdown("#### Magnitudo")
    c1, c2 = st.columns(2)
    aksesibel.tampilkan_grafik(c1, "g1", grafik.histogram_magnitudo(gempa), width="stretch")
    aksesibel.tampilkan_grafik(c2, "g2", grafik.grafik_gutenberg_richter(gempa["magnitudo"]), width="stretch")
    bv = analisis.b_value(gempa["magnitudo"])
    if not pd.isna(bv["b"]):
        b1, b2, b3 = st.columns(3)
        b1.metric("b-value", f"{bv['b']:.2f} ± {bv['galat']:.2f}", "≈ 1 normal untuk zona subduksi", delta_color="off")
        b2.metric("Magnitudo kelengkapan (Mc)", f"{bv['mc']:.1f}", f"{bv['n']} gempa di atas Mc", delta_color="off")
        b3.metric("Perkiraan: 1 gempa M6+ setiap", f"{10 ** (bv['b'] * 6 - bv['a']) * ring['rentang_hari']:.0f} hari", "dari garis Gutenberg–Richter", delta_color="off")
    st.dataframe(
        analisis.sebaran_kelas_magnitudo(gempa).rename(
            columns={"kelas": "Kelas", "dampak": "Dampak umum", "jumlah": "Gempa", "persen": "Persen"}
        ),
        hide_index=True,
        width="stretch",
        column_config={"Persen": st.column_config.ProgressColumn(format="%.0f%%", min_value=0, max_value=100)},
    )
    with st.expander("🏆 10 gempa terkuat di jendela ini"):
        st.dataframe(
            analisis.terkuat(gempa, 10)[["waktu_wib", "magnitudo", "kedalaman_km", "wilayah", "sumber"]].rename(
                columns={"waktu_wib": "Waktu (WIB)", "magnitudo": "M", "kedalaman_km": "Kedalaman (km)", "wilayah": "Wilayah", "sumber": "Sumber"}
            ),
            hide_index=True,
            width="stretch",
            column_config={
                "Waktu (WIB)": st.column_config.DatetimeColumn(format="DD MMM YYYY HH:mm"),
                "M": st.column_config.NumberColumn(format="%.1f"),
                "Kedalaman (km)": st.column_config.NumberColumn(format="%.0f"),
            },
        )
    with st.expander("🔁 Gempa susulan setelah gempa besar"):
        calon = analisis.terkuat(gempa, 10)
        if calon.empty:
            st.caption("Belum ada gempa dengan magnitudo yang valid.")
        else:
            label = {
                r["id"]: f"M{r['magnitudo']:.1f} · {r['wilayah']} · {pd.Timestamp(r['waktu_wib']):%d %b %H:%M} WIB"
                for _, r in calon.iterrows()
            }
            s1, s2, s3 = st.columns([3, 1, 1])
            id_induk = s1.selectbox("Gempa induk", list(label), format_func=label.get)
            radius_susulan = s2.number_input("Radius (km)", 10, 500, 100, 10)
            hari_susulan = s3.number_input("Hari setelahnya", 1, 30, 7)
            susulan = analisis.gempa_susulan(gempa, id_induk, radius_susulan, hari_susulan)
            st.markdown(f"**{len(susulan)} gempa** tercatat dalam {radius_susulan} km dan {hari_susulan} hari setelahnya.")
            if not susulan.empty:
                st.dataframe(
                    susulan[["waktu_wib", "jam_setelah", "magnitudo", "jarak_km", "wilayah"]].rename(
                        columns={"waktu_wib": "Waktu (WIB)", "jam_setelah": "Jam setelah", "magnitudo": "M", "jarak_km": "Jarak (km)", "wilayah": "Wilayah"}
                    ),
                    hide_index=True,
                    width="stretch",
                    column_config={
                        "Waktu (WIB)": st.column_config.DatetimeColumn(format="DD MMM HH:mm"),
                        "Jam setelah": st.column_config.NumberColumn(format="%.1f"),
                        "M": st.column_config.NumberColumn(format="%.1f"),
                        "Jarak (km)": st.column_config.NumberColumn(format="%.0f"),
                    },
                )
            st.caption("Jendela ruang-waktu sederhana. Gempa di radius yang sama belum tentu susulan; bisa juga aktivitas latar.")
    with st.expander("Apa itu hukum Gutenberg–Richter dan b-value?"):
        st.markdown(
            """
            Jumlah gempa dengan magnitudo **≥ M** turun secara eksponensial terhadap M: `log10 N = a − b·M`.
            Setiap kenaikan satu magnitudo, jumlah gempa berkurang sekitar sepuluh kali lipat bila `b ≈ 1`.
            `b` ditaksir dengan rumus Aki (1965): `b = log10(e) / (M̄ − (Mc − 0,05))`, hanya memakai gempa di atas
            **magnitudo kelengkapan (Mc)**, yaitu ambang di bawahnya jaringan seismometer mulai "kelewatan" mencatat gempa kecil.
            `b` jauh di bawah 1 berarti proporsi gempa besar lebih tinggi dari biasanya; `b` di atas 1,3 sering muncul pada kawanan gempa vulkanik.
            Dengan jendela hanya beberapa pekan dan ratusan gempa, angka ini kasar, tetapi cukup untuk melihat bentuk hukumnya.
            """
        )

    st.markdown("#### Kedalaman")
    c3, c4 = st.columns(2)
    aksesibel.tampilkan_grafik(c3, "g3", grafik.sebaran_kedalaman(gempa), width="stretch")
    with c4:
        lon_rentang = st.slider("Rentang bujur penampang", 94.0, 142.0, (94.0, 142.0), 1.0, help="Persempit ke satu busur, misalnya 100–115 untuk Sumatra–Jawa, untuk melihat pita Benioff.")
        aksesibel.tampilkan_grafik(st, "g4", grafik.penampang_subduksi(gempa, *lon_rentang), width="stretch")
    st.dataframe(
        analisis.ringkasan_kedalaman(gempa).rename(
            columns={"kelas": "Kelas kedalaman", "jumlah": "Gempa", "persen": "Persen", "m_median": "M median", "m_maks": "M maks"}
        ),
        hide_index=True,
        width="stretch",
        column_config={
            "Persen": st.column_config.ProgressColumn(format="%.0f%%", min_value=0, max_value=100),
            "M median": st.column_config.NumberColumn(format="%.1f"),
            "M maks": st.column_config.NumberColumn(format="%.1f"),
        },
    )
    with st.expander("Mengapa kedalaman penting?"):
        st.markdown(
            """
            Gempa **dangkal (< 70 km)** paling merusak karena energinya sampai ke permukaan tanpa banyak teredam; hampir semua gempa yang
            dirasakan di Indonesia ada di kelas ini. Gempa **menengah dan dalam** terjadi di dalam lempeng samudra yang menunjam di bawah
            Indonesia. Pada penampang bujur × kedalaman, lempeng itu muncul sebagai pita miring yang semakin dalam menjauhi palung,
            dikenal sebagai **zona Wadati–Benioff**. Laut Banda dan Laut Flores adalah tempat gempa terdalam di Indonesia (hingga 600 km lebih).
            """
        )

    st.markdown("#### Waktu")
    pekan = analisis.bandingkan_pekan(gempa)
    p1, p2, p3, p4 = st.columns(4)
    for kolom_kpi, (_, r) in zip((p1, p2, p3, p4), pekan.iterrows()):
        bulat = r["metrik"] in ("Gempa", "Gempa M ≥ 5")
        nilai = "-" if pd.isna(r["pekan_ini"]) else (f"{r['pekan_ini']:.0f}" if bulat else f"{r['pekan_ini']:.1f}")
        selisih = None if pd.isna(r["perubahan"]) else (f"{r['perubahan']:+.0f}" if bulat else f"{r['perubahan']:+.1f}")
        kolom_kpi.metric(f"{r['metrik']}, 7 hari terakhir", nilai, selisih, delta_color="off", help="Dibanding 7 hari sebelumnya.")
    c5, c6 = st.columns(2)
    aksesibel.tampilkan_grafik(c5, "g5", grafik.garis_waktu_harian(gempa), width="stretch")
    aksesibel.tampilkan_grafik(c6, "g6", grafik.grafik_energi(gempa), width="stretch")
    c7, c8 = st.columns(2)
    aksesibel.tampilkan_grafik(c7, "g7", grafik.grafik_per_jam(gempa), width="stretch")
    aksesibel.tampilkan_grafik(c8, "g8", grafik.grafik_jeda(gempa), width="stretch")
    jeda = analisis.jeda_antar_gempa(gempa)
    if not jeda.empty:
        st.markdown(
            f"Pada jendela ini, median jeda antar gempa adalah **{jeda.median():.0f} menit** dan rata-rata **{jeda.mean():.0f} menit**; jeda terpanjang "
            f"**{jeda.max() / 60:.1f} jam**. Sebaran per jam kejadian hampir rata, karena tektonik tidak mengenal siang dan malam. "
            f"Total energi yang dilepas setara **{ring['energi_hiroshima']:.1f} bom Hiroshima**, dan hampir seluruhnya berasal dari beberapa gempa terbesar saja: "
            f"satu kenaikan magnitudo berarti energi sekitar 32 kali lipat."
        )

    st.markdown("#### Ruang")
    zona = analisis.zona_aktif(gempa)
    c9, c10 = st.columns([1.2, 1])
    aksesibel.tampilkan_grafik(c9, "g9", grafik.grafik_zona(zona), width="stretch")
    with c10:
        st.markdown("**Zona paling ramai**")
        st.dataframe(
            zona.rename(columns={"lat": "Lintang", "lon": "Bujur", "jumlah": "Gempa", "m_maks": "M maks", "kedalaman_median": "Kedalaman median (km)", "label": "Wilayah"}),
            hide_index=True,
            width="stretch",
            column_config={"Kedalaman median (km)": st.column_config.NumberColumn(format="%.0f"), "M maks": st.column_config.NumberColumn(format="%.1f")},
        )


# ---------------------------------------------------------------------------
# Tab Gunung Api
# ---------------------------------------------------------------------------

with tab_gunung:
    tampilkan_tip(LABEL_TAB[2])
    g1, g2 = st.columns([1, 1.4])
    aksesibel.tampilkan_grafik(g1, "g10", grafik.grafik_level_gunung(gunung), width="stretch")
    with g2:
        st.markdown("**Gunung api Level II ke atas**")
        aktif = gunung[gunung["level"] >= 2].sort_values(["level", "nama"], ascending=[False, True])
        st.dataframe(
            aktif[["nama", "provinsi", "level", "status", "elevasi_m", "url_laporan"]].rename(
                columns={"nama": "Gunung", "provinsi": "Provinsi", "level": "Level", "status": "Status", "elevasi_m": "Elevasi (m)", "url_laporan": "Laporan"}
            ),
            hide_index=True,
            width="stretch",
            height=330,
            column_config={"Laporan": st.column_config.LinkColumn(display_text="MAGMA")},
        )
    st.markdown("#### Gempa di dekat kota saya")
    kk1, kk2 = st.columns([1, 2])
    kota = kk1.selectbox("Kota", list(analisis.KOTA), index=list(analisis.KOTA).index("Jakarta"))
    radius_kota = kk2.slider("Radius dari pusat kota (km)", 50, 500, 200, 50)
    dekat = analisis.gempa_dekat_kota(gempa, kota, radius_kota)
    if dekat.empty:
        st.info(f"Tidak ada gempa dalam {radius_kota} km dari {kota} pada jendela data ini.")
    else:
        terdekat = dekat.iloc[0]
        st.markdown(
            f"**{len(dekat)} gempa** dalam {radius_kota} km dari {kota}. Terdekat: M {terdekat['magnitudo']:.1f}, "
            f"{terdekat['jarak_km']:.0f} km dari pusat kota."
        )
        st.dataframe(
            dekat[["waktu_wib", "magnitudo", "kedalaman_km", "jarak_km", "wilayah"]].rename(
                columns={"waktu_wib": "Waktu (WIB)", "magnitudo": "M", "kedalaman_km": "Kedalaman (km)", "jarak_km": "Jarak (km)", "wilayah": "Wilayah"}
            ),
            hide_index=True,
            width="stretch",
            height=260,
            column_config={
                "Waktu (WIB)": st.column_config.DatetimeColumn(format="DD MMM YYYY HH:mm"),
                "M": st.column_config.NumberColumn(format="%.1f"),
                "Kedalaman (km)": st.column_config.NumberColumn(format="%.0f"),
                "Jarak (km)": st.column_config.NumberColumn(format="%.0f"),
            },
        )

    st.markdown("#### Gempa di sekitar gunung api")
    radius = st.slider("Search radius (km)", 20, 150, 50, 10)
    sekitar = analisis.gempa_sekitar_gunung(gempa, gunung, radius)
    sekitar = sekitar[sekitar["jumlah_gempa"] > 0]
    if sekitar.empty:
        st.info("Tidak ada gempa dalam radius itu dari gunung api mana pun pada jendela data ini.")
    else:
        st.dataframe(
            sekitar[["nama", "provinsi", "level", "status", "jumlah_gempa", "m_maks"]].rename(
                columns={"nama": "Gunung", "provinsi": "Provinsi", "level": "Level", "status": "Status", "jumlah_gempa": f"Gempa ≤ {radius} km", "m_maks": "M maks"}
            ),
            hide_index=True,
            width="stretch",
            column_config={"M maks": st.column_config.NumberColumn(format="%.1f")},
        )
    st.markdown(
        '<p class="catatan">Gempa tektonik di dekat gunung api tidak otomatis berarti gunung itu akan meletus. Gempa vulkanik yang dipakai PVMBG untuk menaikkan level '
        "umumnya terlalu kecil untuk masuk katalog USGS/BMKG. Tabel ini sekadar menunjukkan di mana dua sistem itu bertumpang tindih.</p>",
        unsafe_allow_html=True,
    )


# ---------------------------------------------------------------------------
# Tab Data & Sumber
# ---------------------------------------------------------------------------

with tab_data:
    tampilkan_tip(LABEL_TAB[3])
    teks_cari = st.text_input("🔎 Cari wilayah atau keterangan", placeholder="mis. laut banda, dirasakan, bmkg")
    tampil = analisis.cari_gempa(analisis.gunung_terdekat(gempa, gunung), teks_cari)
    if teks_cari.strip():
        st.caption(f"{len(tampil):,} dari {len(gempa):,} gempa cocok.")
    tampil = tampil[["waktu_wib", "magnitudo", "kedalaman_km", "kelas_kedalaman", "lat", "lon", "wilayah", "gunung_terdekat", "jarak_gunung_km", "sumber", "keterangan", "url"]]
    st.dataframe(
        tampil.rename(
            columns={
                "waktu_wib": "Waktu (WIB)", "magnitudo": "M", "kedalaman_km": "Kedalaman (km)", "kelas_kedalaman": "Kelas", "lat": "Lintang", "lon": "Bujur",
                "wilayah": "Wilayah", "gunung_terdekat": "Gunung terdekat", "jarak_gunung_km": "Jarak (km)", "sumber": "Sumber", "keterangan": "Keterangan", "url": "Tautan",
            }
        ),
        hide_index=True,
        width="stretch",
        height=420,
        column_config={
            "Waktu (WIB)": st.column_config.DatetimeColumn(format="DD MMM YYYY HH:mm"),
            "Kedalaman (km)": st.column_config.NumberColumn(format="%.0f"),
            "Jarak (km)": st.column_config.NumberColumn(format="%.0f"),
            "M": st.column_config.NumberColumn(format="%.1f"),
            "Tautan": st.column_config.LinkColumn(display_text="buka"),
        },
    )
    csv = tampil.to_csv(index=False).encode("utf-8")
    st.download_button("⬇️ Download CSV", csv, file_name=f"gempa_indonesia_{datetime.now(timezone.utc):%Y%m%d}.csv", mime="text/csv")
    st.download_button(
        "📝 Unduh laporan Markdown", laporan.laporan_markdown(gempa, hari, mag_min).encode("utf-8"),
        file_name=f"laporan_gempa_{datetime.now(timezone.utc):%Y%m%d}.md", mime="text/markdown",
        help="Angka utama, gempa terkuat, dan wilayah teramai sesuai filter, dalam format Markdown.",
    )
    with st.expander("📣 Teks ringkas untuk dibagikan"):
        st.caption("Satu paragraf (maks. 280 karakter) yang merangkum filter saat ini. Salin dari kotak di bawah.")
        st.code(laporan.teks_bagikan(gempa, hari, mag_min), language=None)
    with st.expander("🩺 Cek kualitas data (sesuai filter)"):
        st.caption("Pemeriksaan otomatis: ID ganda, magnitudo atau kedalaman tidak wajar, koordinat di luar jangkauan, "
                   "waktu kosong atau di masa depan. Baris berstatus *perhatian* perlu dicek sebelum angka dikutip.")
        st.dataframe(laporan.cek_kualitas(gempa), width="stretch", hide_index=True)
    with st.expander("📖 Kamus kolom"):
        st.caption("Tipe data, persentase terisi, dan contoh nilai setiap kolom; berguna sebelum mengolah CSV hasil unduhan.")
        st.dataframe(
            laporan.kamus_kolom(gempa), width="stretch", hide_index=True,
            column_config={"terisi_persen": st.column_config.ProgressColumn("Terisi", format="%.0f%%", min_value=0, max_value=100)},
        )
    st.markdown(
        """
        **Sumber**

        | Sumber | Isi | Tautan |
        |---|---|---|
        | BMKG | 15 gempa M5+ terkini dan gempa dirasakan (JSON terbuka) | [data.bmkg.go.id](https://data.bmkg.go.id/) |
        | USGS | Katalog gempa global (FDSN Event API), dipotong kotak 12°LS–7°LU, 94°–142°BT | [earthquake.usgs.gov](https://earthquake.usgs.gov/fdsnws/event/1/) |
        | MAGMA Indonesia (PVMBG) | Tingkat aktivitas 69 gunung api (Level I–IV) | [magma.esdm.go.id](https://magma.esdm.go.id/v1/gunung-api/tingkat-aktivitas) |
        | Smithsonian GVP | Koordinat dan elevasi gunung api | [volcano.si.edu](https://volcano.si.edu/) |

        > ⚠️ **Disclaimer.** Aplikasi ini menampilkan ulang data publik untuk tujuan edukasi dan portofolio. Ia bukan sistem peringatan dini dan
        > tidak berafiliasi dengan BMKG, PVMBG, atau USGS. Magnitudo dan lokasi antar lembaga dapat berbeda; gunakan sumber resmi untuk keputusan apa pun.
        """
    )
    if hasil.kesalahan:
        st.markdown("**Catatan pengambilan data:** " + " · ".join(hasil.kesalahan))


# ---------------------------------------------------------------------------
# Tab Cara Kerja
# ---------------------------------------------------------------------------

with tab_cara:
    tampilkan_tip(LABEL_TAB[4])
    # APA: cakupan dan umur setiap dataset. MENGAPA: rincian dari lencana 🕒 di sidebar.
    with st.expander("📅 Cakupan & kesegaran data"):
        st.caption("Tanggal terakhir tiap dataset dibanding hari ini. Status mengikuti jadwal pembaruan sumbernya: "
                   "🟢 sesuai jadwal, 🟡 mulai terlambat, 🔴 jauh lewat jadwal, ⚪ arsip yang memang tidak diperbarui.")
        st.dataframe(kesegaran.tabel_kesegaran(KESEGARAN), hide_index=True, width="stretch")
    # APA: kamus data per berkas dan kolom. MENGAPA: jenis, isi kosong, dan rentang tiap kolom kelihatan tanpa membuka
    # berkasnya; dokumen Markdown-nya bisa diunduh.
    with st.expander(kamus_data.JUDUL):
        st.caption(kamus_data.PENGANTAR)
        kamus = muat_kamus_data()
        if not kamus:
            st.info(kamus_data.TANPA_DATA)
        else:
            st.caption(kamus_data.teks_ringkasan(kamus))
            st.dataframe(pd.DataFrame(kamus_data.tabel_berkas(kamus)), hide_index=True, width="stretch")
            pilihan_kamus = st.selectbox("Berkas", [b.nama for b in kamus], key="kamus_berkas")
            berkas_kamus = next(b for b in kamus if b.nama == pilihan_kamus)
            st.dataframe(pd.DataFrame(kamus_data.tabel_kolom(berkas_kamus)), hide_index=True, width="stretch")
            st.download_button("⬇️ Unduh kamus data (.md)", kamus_data.teks_markdown(kamus),
                               kamus_data.NAMA_BERKAS, "text/markdown", key="unduh_kamus")
    # APA: klasemen kategori menurut satu ukuran. MENGAPA: "siapa yang paling besar?" adalah pertanyaan pertama pada
    # tabel apa pun, dan jawabannya tidak boleh bergantung pada pengurutan manual di spreadsheet.
    with st.expander(klasemen.JUDUL):
        st.caption(klasemen.PENGANTAR)
        kl_tabel = muat_tabel_klasemen()
        if not kl_tabel:
            st.info(klasemen.TANPA_DATA)
        else:
            kl_nama = list(kl_tabel)
            kl_berkas = st.selectbox(
                "Berkas data", kl_nama, key="klasemen_berkas",
                index=kl_nama.index(klasemen.BERKAS_CONTOH) if klasemen.BERKAS_CONTOH in kl_nama else 0,
            )
            kl_df = kl_tabel[kl_berkas]
            kl_kategori_awal, kl_ukuran_awal, kl_angka_awal = klasemen.bawaan(kl_df)
            kl_opsi_kategori = klasemen.kolom_kategori(kl_df)
            kl_opsi_ukuran = klasemen.ukuran_tersedia(kl_df)
            kl_kiri, kl_kanan = st.columns(2)
            kl_kategori = kl_kiri.selectbox("Kolom kategori", kl_opsi_kategori, key="klasemen_kategori",
                                            index=kl_opsi_kategori.index(kl_kategori_awal))
            kl_ukuran = kl_kanan.selectbox("Ukuran", kl_opsi_ukuran, key="klasemen_ukuran",
                                           index=kl_opsi_ukuran.index(kl_ukuran_awal))
            kl_angka = None
            if kl_ukuran != klasemen.BARIS:
                kl_opsi_angka = klasemen.kolom_angka(kl_df)
                kl_angka = st.selectbox("Kolom angka", kl_opsi_angka, key="klasemen_angka",
                                        index=kl_opsi_angka.index(kl_angka_awal) if kl_angka_awal in kl_opsi_angka else 0)
            kl_kiri, kl_kanan = st.columns(2)
            kl_n = kl_kiri.radio("Tampilkan", klasemen.PILIHAN_N, horizontal=True, key="klasemen_n",
                                 index=klasemen.PILIHAN_N.index(klasemen.N_BAWAAN))
            kl_arah = kl_kanan.radio("Urutan", klasemen.ARAH, horizontal=True, key="klasemen_arah")
            kl_hasil = klasemen.susun(kl_df, kl_kategori, kl_ukuran, kl_angka, kl_n, kl_arah)
            st.caption(klasemen.teks_ringkasan(kl_hasil))
            if kl_hasil.baris:
                aksesibel.tampilkan_grafik(st, "klasemen", klasemen.grafik(kl_hasil, template="plotly_dark"),
                                           width="stretch", key="grafik_klasemen")
                st.dataframe(pd.DataFrame(klasemen.tabel_klasemen(kl_hasil)), hide_index=True, width="stretch")
    # APA: dua periode dari satu berkas data berdampingan. MENGAPA: pertanyaan "dibanding periode sebelumnya naik
    # atau turun?" bisa dijawab langsung dari data yang ada, tanpa mengunduh dan mengolahnya di spreadsheet.
    with st.expander(dua_periode.JUDUL):
        st.caption(dua_periode.PENGANTAR)
        bp_tabel = muat_tabel_periode()
        if not bp_tabel:
            st.info(dua_periode.TANPA_DATA)
        else:
            bp_nama = list(bp_tabel)
            bp_berkas = st.selectbox(
                "Berkas data", bp_nama, key="periode_berkas",
                index=bp_nama.index(dua_periode.BERKAS_CONTOH) if dua_periode.BERKAS_CONTOH in bp_nama else 0,
            )
            bp_df = bp_tabel[bp_berkas]
            bp_jenis = dua_periode.kolom_waktu(bp_df)
            bp_kolom = st.selectbox("Kolom waktu", list(bp_jenis), key="periode_kolom")
            bp_waktu = dua_periode.ke_waktu(bp_df[bp_kolom], bp_jenis[bp_kolom])
            bp_satuan = st.radio(
                "Satuan periode", dua_periode.SATUAN, horizontal=True, key="periode_satuan",
                index=dua_periode.SATUAN.index(dua_periode.satuan_bawaan(bp_waktu, bp_jenis[bp_kolom])),
            )
            bp_daftar = dua_periode.daftar_periode(bp_waktu, bp_satuan)
            bp_bawaan = dua_periode.periode_bawaan(bp_daftar)
            if bp_bawaan is None:
                st.info(dua_periode.TANPA_DATA)
            else:
                bp_label = [p.label for p in bp_daftar]
                bp_kiri, bp_kanan = st.columns(2)
                bp_a = dua_periode.cari_periode(bp_daftar, bp_kiri.selectbox(
                    "Periode A", bp_label, index=bp_label.index(bp_bawaan[0].label), key="periode_a"))
                bp_b = dua_periode.cari_periode(bp_daftar, bp_kanan.selectbox(
                    "Periode B", bp_label, index=bp_label.index(bp_bawaan[1].label), key="periode_b"))
                bp_baris = dua_periode.bandingkan(bp_df, bp_kolom, bp_a, bp_b)
                st.caption(dua_periode.teks_ringkasan(bp_baris, bp_a.label, bp_b.label))
                st.dataframe(pd.DataFrame(dua_periode.tabel_banding(bp_baris, bp_a.label, bp_b.label)),
                             hide_index=True, width="stretch")
    # APA: satu kotak pencarian untuk semua berkas data. MENGAPA: pertanyaan "kata ini ada di berkas mana?" tidak perlu
    # membuka berkas satu per satu.
    with st.expander(pencarian.JUDUL):
        st.caption(pencarian.PENGANTAR)
        kata_cari = st.text_input("Kata kunci", placeholder=f"contoh: {pencarian.CONTOH}", key="cari_data")
        if kata_cari.strip():
            tabel_cari = muat_tabel_pencarian()
            hasil_cari = pencarian.cari(tabel_cari, kata_cari)
            (st.success if hasil_cari else st.info)(pencarian.teks_ringkasan(hasil_cari, kata_cari, len(tabel_cari)))
            if hasil_cari:
                st.dataframe(pd.DataFrame(pencarian.tabel_hasil(hasil_cari)), hide_index=True, width="stretch")
                for cocokan in hasil_cari:
                    st.markdown(pencarian.contoh_markdown(cocokan, kata_cari))
    with st.expander(cuplikan.JUDUL):
        st.caption(cuplikan.PENGANTAR)
        cuplikan_lama = cuplikan.muat_cuplikan()
        if cuplikan_lama is None:
            st.info(cuplikan.TANPA_CUPLIKAN)
        else:
            daftar_perubahan = cuplikan.bandingkan(cuplikan_lama, cuplikan.buat_cuplikan())
            pesan = st.warning if cuplikan.ada_perubahan(daftar_perubahan) else st.success
            pesan(cuplikan.teks_ringkasan(daftar_perubahan, cuplikan_lama.get("dibuat")))
            st.dataframe(pd.DataFrame(cuplikan.tabel_perubahan(daftar_perubahan)), hide_index=True, width="stretch")

    # APA: glosarium yang bisa dicari. MENGAPA: banyak singkatan teknis; pembaca baru bisa langsung mencari artinya.
    with st.expander(sitasi.JUDUL):
        st.markdown(sitasi.PENGANTAR)
        gaya_sitasi = st.radio("Gaya kutipan", sitasi.GAYA, horizontal=True, key="gaya_sitasi")
        tanggal_akses = sitasi.hari_ini()
        st.code(sitasi.sitasi_proyek(gaya_sitasi, tanggal_akses), language=sitasi.bahasa_kode(gaya_sitasi),
                wrap_lines=True)
        st.markdown("**Sumber data asli**")
        st.dataframe(pd.DataFrame(sitasi.tabel_sumber()), hide_index=True, width="stretch",
                     column_config={"Tautan": st.column_config.LinkColumn("Tautan")})
        st.code(sitasi.sitasi_sumber(gaya_sitasi, tanggal_akses), language=sitasi.bahasa_kode(gaya_sitasi),
                wrap_lines=True)
        st.download_button("⬇️ Unduh semua kutipan (.bib)", sitasi.berkas_bib(tanggal_akses),
                           sitasi.nama_berkas_bib(), "application/x-bibtex", key="unduh_bib")
    with st.expander("💡 Semua tips"):
        st.caption("Tips yang sama tampil bergiliran di atas setiap tab, satu per hari.")
        st.markdown(panduan.tips_markdown(LABEL_TAB))
    with st.expander("📖 Glosarium istilah"):
        kueri_istilah = st.text_input("Cari istilah", placeholder="contoh: magnitudo", key="cari_istilah")
        hasil_istilah = glosarium.cari_istilah(kueri_istilah)
        if not hasil_istilah:
            st.caption("Istilah tidak ditemukan. Coba kata lain.")
        for istilah, arti in hasil_istilah:
            st.markdown(f"**{istilah}**: {arti}")

    st.markdown(
        """
        #### Alur data

        ```
        BMKG JSON ─┐
        USGS GeoJSON ├─► src/sumber.py ──► DataFrame standar ──► src/analisis.py ──► src/grafik.py (Plotly)
        MAGMA HTML ─┘      (parse, gabung,      (10 kolom)          (kelas kedalaman,      src/peta.py (Folium)
                            dedup, fallback)                         b-value, energi,      app.py (Streamlit)
        data/sample/* ──────┘                                        jarak ke gunung)
        ```

        1. **Ambil.** Tiga permintaan HTTP sederhana. BMKG dan USGS memberi JSON; MAGMA hanya menyediakan halaman HTML, sehingga dibaca dengan ekspresi reguler.
        2. **Normalisasi.** Setiap sumber dipetakan ke kolom yang sama: `waktu_utc, lat, lon, magnitudo, kedalaman_km, wilayah, sumber`. Kedalaman BMKG berbentuk teks `"10 km"`, sehingga angkanya diambil dulu.
        3. **Gabung dan dedup.** USGS dan BMKG sering mencatat gempa yang sama dengan selisih detik dan beberapa kilometer. Dua catatan dianggap satu bila jatuh di jendela 2 menit dan setengah derajat yang sama.
        4. **Fallback.** Jika salah satu sumber gagal, bagian itu diganti berkas contoh di `data/sample/`, dan spanduk peringatan muncul di atas.
        5. **Analisis.** Kelas kedalaman, energi (`log10 E = 1,5M + 4,8`), b-value Gutenberg–Richter, jeda antar gempa, gunung api terdekat (haversine), dan kotak 2°×2° paling ramai.
        6. **Tampil.** Folium menggambar peta di atas tile gelap; Plotly menggambar grafik; Streamlit menyusun semuanya dan menyimpan hasil pengambilan selama 10 menit.

        Penjelasan lebih panjang ada di `docs/BELAJAR.md`, dan latihannya di `docs/LATIHAN.md`.
        """
    )
