"""Tes src/laporan.py: cek kualitas, laporan Markdown, teks bagikan, kamus kolom."""
from __future__ import annotations

import pandas as pd

from src import analisis, laporan
from tests.test_analisis import buat_gempa


def _idx(hasil: pd.DataFrame) -> pd.DataFrame:
    return hasil.set_index("pemeriksaan")


def test_cek_kualitas_katalog_sintetis_bersih():
    df = analisis.tambah_kolom(buat_gempa(50))
    sekarang = df["waktu_utc"].max() + pd.Timedelta(hours=1)
    hasil = _idx(laporan.cek_kualitas(df, sekarang))
    assert (hasil["status"] == "ok").all()
    assert hasil.loc["Jumlah gempa", "nilai"] == "50"


def test_cek_kualitas_menangkap_masalah():
    df = buat_gempa(10)
    sekarang = df["waktu_utc"].max()
    df.loc[1, "id"] = "s0"
    df.loc[2, "magnitudo"] = 12.0
    df.loc[3, "kedalaman_km"] = -5.0
    df.loc[4, "lon"] = 190.0
    df.loc[5, "waktu_utc"] = sekarang + pd.Timedelta(hours=2)
    df.loc[6, "wilayah"] = ""
    hasil = _idx(laporan.cek_kualitas(df, sekarang))
    assert hasil.loc["ID ganda", "nilai"] == "1"
    assert hasil.loc["Magnitudo kosong atau di luar 0–10", "status"] == "perhatian"
    assert hasil.loc["Kedalaman negatif atau > 800 km", "nilai"] == "1"
    assert hasil.loc["Koordinat kosong atau di luar jangkauan", "nilai"] == "1"
    assert hasil.loc["Waktu di masa depan", "nilai"] == "1"
    assert hasil.loc["Wilayah kosong", "status"] == "perhatian"


def test_cek_kualitas_kosong():
    hasil = laporan.cek_kualitas(buat_gempa(0))
    assert len(hasil) == 1 and hasil.iloc[0]["status"] == "perhatian"
