"""Glosarium istilah gempa dan gunung api.

APA: daftar istilah yang sering muncul di aplikasi beserta penjelasan singkatnya, plus pencarian yang
tidak peka huruf besar dan aksen. MENGAPA: banyak singkatan teknis di grafik dan tabel; pembaca baru
bisa langsung mencari artinya tanpa meninggalkan aplikasi.
"""
from __future__ import annotations

import unicodedata
from collections.abc import Mapping

GLOSARIUM: dict[str, str] = {
    'Magnitudo': (
        'Ukuran energi gempa. Naik 1 angka berarti energi sekitar 32 kali lebih besar.'
    ),
    'Episenter': (
        'Titik di permukaan bumi tepat di atas sumber gempa.'
    ),
    'Hiposenter': (
        'Titik sumber gempa di dalam bumi; kedalamannya dicatat dalam kilometer.'
    ),
    'Gempa dangkal': (
        'Gempa dengan kedalaman kurang dari 70 km. Umumnya paling merusak karena dekat permukaan.'
    ),
    'Gempa menengah': (
        'Gempa dengan kedalaman 70 sampai 300 km.'
    ),
    'Gempa dalam': (
        'Gempa dengan kedalaman lebih dari 300 km, biasanya terjadi di lempeng yang menunjam.'
    ),
    'Cincin Api Pasifik': (
        'Sabuk gunung api dan zona gempa yang mengelilingi Samudra Pasifik; Indonesia berada di jalurnya.'
    ),
    'Zona subduksi': (
        'Batas tempat satu lempeng menunjam ke bawah lempeng lain, sumber gempa besar dan tsunami.'
    ),
    'BMKG': (
        'Badan Meteorologi, Klimatologi, dan Geofisika, sumber data gempa Indonesia.'
    ),
    'USGS': (
        'United States Geological Survey, katalog gempa global yang dipakai sebagai pembanding.'
    ),
    'MAGMA Indonesia': (
        'Portal PVMBG yang memuat status aktivitas gunung api di Indonesia.'
    ),
    'Status gunung api': (
        'Empat tingkat aktivitas: Normal (I), Waspada (II), Siaga (III), dan Awas (IV).'
    ),
    'Penampang': (
        'Irisan vertikal kedalaman gempa terhadap bujur; memperlihatkan bentuk lempeng yang menunjam.'
    ),
}


def normalkan(teks: str) -> str:
    """Huruf kecil, tanpa aksen, spasi dirapikan: "  Café " -> "cafe"."""
    teks = unicodedata.normalize("NFKD", str(teks or ""))
    teks = "".join(c for c in teks if not unicodedata.combining(c))
    return " ".join(teks.casefold().split())


def cari_istilah(kueri: str, glosarium: Mapping[str, str] | None = None) -> list[tuple[str, str]]:
    """Istilah yang cocok dengan kueri, sebagai daftar (istilah, penjelasan).

    Cocok di nama istilah didahulukan, lalu cocok di penjelasan; masing-masing urut abjad.
    Kueri kosong mengembalikan seluruh glosarium dalam urutan abjad.
    """
    glosarium = GLOSARIUM if glosarium is None else glosarium
    urut = sorted(glosarium.items(), key=lambda kv: normalkan(kv[0]))
    k = normalkan(kueri)
    if not k:
        return urut
    di_nama = [kv for kv in urut if k in normalkan(kv[0])]
    di_arti = [kv for kv in urut if k not in normalkan(kv[0]) and k in normalkan(kv[1])]
    return di_nama + di_arti
