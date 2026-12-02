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


def test_laporan_markdown_lengkap():
    df = analisis.tambah_kolom(buat_gempa(40))
    sekarang = df["waktu_utc"].max() + pd.Timedelta(hours=1)
    teks = laporan.laporan_markdown(df, 30, 2.5, sekarang)
    assert teks.startswith("# Ring of Fire Pulse: gempa M ≥ 2.5 dalam 30 hari terakhir")
    assert "Jumlah gempa: **40**" in teks
    assert f"Terkuat: **M{df['magnitudo'].max():.1f}**" in teks
    assert "## 5 gempa terkuat" in teks and teks.count("\n| ") >= 8
    assert "## Wilayah teramai" in teks


def test_laporan_markdown_kosong():
    teks = laporan.laporan_markdown(analisis.tambah_kolom(buat_gempa(0)), 7, 4.0)
    assert "Tidak ada gempa" in teks


def test_teks_bagikan_lengkap_dan_dipotong():
    df = analisis.tambah_kolom(buat_gempa(30))
    sekarang = df["waktu_utc"].max() + pd.Timedelta(hours=1)
    teks = laporan.teks_bagikan(df, 30, 2.5, sekarang)
    assert teks.startswith("Ring of Fire Pulse: 30 gempa M ≥ 2.5 di Indonesia dalam 30 hari terakhir")
    assert f"Terkuat M{df['magnitudo'].max():.1f}" in teks
    assert teks.endswith("#gempa #RingOfFire") and len(teks) <= 280
    pendek = laporan.teks_bagikan(df, 30, 2.5, sekarang, batas=40)
    assert len(pendek) == 40 and pendek.endswith("…")


def test_teks_bagikan_kosong():
    assert "tidak ada gempa M ≥ 5.0" in laporan.teks_bagikan(buat_gempa(0), 7, 5.0)


def test_kamus_kolom_terisi_contoh_keterangan():
    df = buat_gempa(4)
    df.loc[0, "kedalaman_km"] = float("nan")
    kamus = laporan.kamus_kolom(df).set_index("kolom")
    assert kamus.loc["kedalaman_km", "terisi_persen"] == 75.0
    assert kamus.loc["keterangan", "terisi_persen"] == 0.0 and kamus.loc["keterangan", "contoh"] == ""
    assert kamus.loc["id", "contoh"] == "s0"
    assert kamus.loc["kelas_kedalaman", "keterangan"] if "kelas_kedalaman" in kamus.index else True
    assert kamus.loc["magnitudo", "keterangan"] == "Magnitudo (skala sumber)"


def test_kamus_kolom_kosong_dan_kustom():
    kamus = laporan.kamus_kolom(pd.DataFrame(columns=["x"]), {"x": "uji"})
    assert kamus.iloc[0].to_dict() == {"kolom": "x", "tipe": "object", "terisi_persen": 0.0, "contoh": "", "keterangan": "uji"}
