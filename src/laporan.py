"""Laporan dan pemeriksaan kualitas katalog gempa.

Fungsi murni (tanpa Streamlit) supaya mudah diuji: memeriksa kesehatan katalog, menyusun laporan Markdown,
dan membuat teks ringkas yang siap dibagikan.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from src import analisis


def cek_kualitas(df: pd.DataFrame, sekarang: pd.Timestamp | None = None) -> pd.DataFrame:
    """Pemeriksaan kualitas katalog gempa: kolom pemeriksaan, nilai, status ("ok" / "perhatian")."""
    baris: list[tuple[str, str, str]] = []

    def catat(nama: str, nilai: int | float | str, bermasalah: bool) -> None:
        baris.append((nama, str(nilai), "perhatian" if bermasalah else "ok"))

    catat("Jumlah gempa", len(df), len(df) == 0)
    if df.empty:
        return pd.DataFrame(baris, columns=["pemeriksaan", "nilai", "status"])

    dobel = int(df["id"].duplicated().sum())
    catat("ID ganda", dobel, dobel > 0)

    mag = pd.to_numeric(df["magnitudo"], errors="coerce")
    mag_aneh = int((mag.isna() | ~np.isfinite(mag) | (mag < 0) | (mag > 10)).sum())
    catat("Magnitudo kosong atau di luar 0–10", mag_aneh, mag_aneh > 0)

    kedalaman = pd.to_numeric(df["kedalaman_km"], errors="coerce")
    kedalaman_aneh = int((kedalaman < 0).sum() + (kedalaman > 800).sum())
    catat("Kedalaman negatif atau > 800 km", kedalaman_aneh, kedalaman_aneh > 0)

    lat = pd.to_numeric(df["lat"], errors="coerce")
    lon = pd.to_numeric(df["lon"], errors="coerce")
    koordinat_aneh = int((lat.isna() | lon.isna() | (lat.abs() > 90) | (lon.abs() > 180)).sum())
    catat("Koordinat kosong atau di luar jangkauan", koordinat_aneh, koordinat_aneh > 0)

    waktu = pd.to_datetime(df["waktu_utc"], errors="coerce", utc=True)
    waktu_kosong = int(waktu.isna().sum())
    catat("Waktu kosong", waktu_kosong, waktu_kosong > 0)

    batas = analisis._sekarang(sekarang) + pd.Timedelta(minutes=5)
    masa_depan = int((waktu > batas).sum())
    catat("Waktu di masa depan", masa_depan, masa_depan > 0)

    wilayah_kosong = int(df["wilayah"].fillna("").astype(str).str.strip().eq("").sum())
    catat("Wilayah kosong", wilayah_kosong, wilayah_kosong > 0)

    return pd.DataFrame(baris, columns=["pemeriksaan", "nilai", "status"])


def laporan_markdown(df: pd.DataFrame, hari: int, mag_min: float, sekarang: pd.Timestamp | None = None, n_teratas: int = 5) -> str:
    """Laporan Markdown: filter, angka utama, gempa terkuat, dan sebaran per wilayah."""
    baris = [f"# Ring of Fire Pulse: gempa M ≥ {mag_min:.1f} dalam {hari} hari terakhir", ""]
    if df.empty:
        baris += ["_Tidak ada gempa yang cocok dengan filter._"]
        return "\n".join(baris)
    r = analisis.ringkasan(df, sekarang)
    baris += [
        f"- Jumlah gempa: **{r['jumlah']:,}** (≈ {r['per_hari']:.1f} per hari)",
        f"- Terkuat: **M{r['m_maks']:.1f}** di {r['terbesar']['wilayah']}",
        f"- Magnitudo median: **M{r['m_median']:.1f}**, kedalaman median **{r['kedalaman_median']:.0f} km**",
        f"- Gempa dangkal (< 70 km): **{r['persen_dangkal']:.0f}%**",
    ]
    for kalimat in analisis.temuan_cepat(df):
        baris.append(f"- {kalimat}")
    kuat = analisis.terkuat(df, n_teratas)
    baris += ["", f"## {len(kuat)} gempa terkuat", "", "| Waktu (WIB) | M | Kedalaman | Wilayah |", "|---|---|---|---|"]
    for g in kuat.itertuples():
        waktu = pd.Timestamp(g.waktu_utc).tz_convert("Asia/Jakarta").strftime("%d %b %H:%M")
        kedalaman = f"{g.kedalaman_km:.0f} km" if pd.notna(g.kedalaman_km) else "-"
        baris.append(f"| {waktu} | {g.magnitudo:.1f} | {kedalaman} | {g.wilayah} |")
    wilayah = df["wilayah"].value_counts().head(n_teratas)
    baris += ["", "## Wilayah teramai", "", "| Wilayah | Gempa |", "|---|---|"]
    baris += [f"| {nama} | {jumlah} |" for nama, jumlah in wilayah.items()]
    baris += ["", "_Sumber: USGS, BMKG, MAGMA Indonesia; diolah di Ring of Fire Pulse._"]
    return "\n".join(baris)


def teks_bagikan(df: pd.DataFrame, hari: int, mag_min: float, sekarang: pd.Timestamp | None = None, batas: int = 280) -> str:
    """Satu paragraf pendek (maks. `batas` karakter) yang merangkum filter saat ini, siap ditempel ke media sosial."""
    if df.empty:
        return f"Ring of Fire Pulse: tidak ada gempa M ≥ {mag_min:.1f} dalam {hari} hari terakhir."
    r = analisis.ringkasan(df, sekarang)
    teks = (
        f"Ring of Fire Pulse: {r['jumlah']:,} gempa M ≥ {mag_min:.1f} di Indonesia dalam {hari} hari terakhir "
        f"(≈ {r['per_hari']:.1f}/hari). Terkuat M{r['m_maks']:.1f} di {r['terbesar']['wilayah']}; "
        f"{r['persen_dangkal']:.0f}% dangkal. #gempa #RingOfFire"
    )
    if len(teks) > batas:
        teks = teks[: batas - 1].rstrip() + "…"
    return teks


KETERANGAN_KOLOM = {
    "id": "ID kejadian dari sumber (USGS/BMKG)",
    "waktu_utc": "Waktu kejadian (UTC)", "waktu_wib": "Waktu kejadian (WIB)",
    "lat": "Lintang episentrum", "lon": "Bujur episentrum",
    "magnitudo": "Magnitudo (skala sumber)", "kedalaman_km": "Kedalaman hiposentrum (km)",
    "kelas_kedalaman": "Dangkal (< 70 km), menengah (70–300 km), dalam (> 300 km)",
    "wilayah": "Nama wilayah menurut sumber", "sumber": "USGS atau BMKG",
    "keterangan": "Catatan tambahan (mis. dirasakan)", "url": "Tautan ke halaman kejadian",
    "energi_joule": "Energi yang dilepaskan (joule)", "setara_hiroshima": "Energi dalam satuan bom Hiroshima",
    "gunung_terdekat": "Gunung api terdekat", "jarak_gunung_km": "Jarak ke gunung api terdekat (km)",
}


def kamus_kolom(df: pd.DataFrame, keterangan: dict[str, str] | None = None) -> pd.DataFrame:
    """Kamus kolom otomatis: nama, tipe data, persentase terisi, contoh nilai, dan keterangan."""
    keterangan = KETERANGAN_KOLOM if keterangan is None else keterangan
    baris = []
    for kolom in df.columns:
        seri = df[kolom]
        terisi = seri.notna() & ~seri.astype(str).str.strip().eq("")
        contoh = seri[terisi]
        baris.append({
            "kolom": kolom,
            "tipe": str(seri.dtype),
            "terisi_persen": round(float(terisi.mean() * 100), 1) if len(seri) else 0.0,
            "contoh": str(contoh.iloc[0]) if len(contoh) else "",
            "keterangan": keterangan.get(kolom, ""),
        })
    return pd.DataFrame(baris, columns=["kolom", "tipe", "terisi_persen", "contoh", "keterangan"])
