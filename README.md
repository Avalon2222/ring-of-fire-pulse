# 🌋 The Pulse of the Ring of Fire

[![Tes](https://github.com/Avalon2222/ring-of-fire-pulse/actions/workflows/tes.yml/badge.svg)](https://github.com/Avalon2222/ring-of-fire-pulse/actions/workflows/tes.yml) [![Python 3.12](https://img.shields.io/badge/python-3.12-blue.svg)](https://www.python.org/) [![License: MIT](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE) [![Streamlit App](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://ring-of-fire-pulse.streamlit.app)

> **The ground never sleeps.**
> Peta langsung gempa bumi dan gunung api Indonesia dari umpan publik **BMKG**, **USGS**, dan **MAGMA Indonesia**,
> dilengkapi analisis pola magnitudo, kedalaman, dan waktu. Dibangun dengan Python, pandas, Streamlit, Folium, dan Plotly.

## 🇬🇧 In English

**The ground never sleeps.** A live map of Indonesia's earthquakes and volcanoes, merged from three public feeds (BMKG, USGS, MAGMA Indonesia), with real seismology on top: magnitude, depth, and time patterns, not just dots on a map.

- **Watch** quakes sized by magnitude and colored by depth, plus 69 volcanoes by alert level.
- **Analyze** the Gutenberg–Richter law with a b-value fit, and see the subducting slab in a depth cross-section.
- **Check** a 24-hour "pulse" that compares today's quake rate against the usual rate.
- **Keep working offline**: it falls back to a cached sample when the feeds are down.

**Built with:** Python, pandas, NumPy, Folium, Plotly, Streamlit  
**Data:** BMKG, USGS Earthquake Hazards Program, MAGMA Indonesia (PVMBG)  
**Engineering:** pytest suite with CI on GitHub Actions. Not an early-warning system

*The rest of this README is in Indonesian.*

**🚀 Coba langsung di browser:** [ring-of-fire-pulse.streamlit.app](https://ring-of-fire-pulse.streamlit.app)

![Peta gempa dan gunung api](docs/screenshots/01_peta.png)

> ⚠️ **Disclaimer.** Aplikasi ini menampilkan ulang data publik untuk tujuan edukasi dan portofolio. Ia **bukan sistem
> peringatan dini**, tidak berafiliasi dengan BMKG, PVMBG/Badan Geologi, atau USGS, dan tidak boleh dipakai untuk
> keputusan keselamatan. Rujuk selalu ke [bmkg.go.id](https://www.bmkg.go.id/), [magma.esdm.go.id](https://magma.esdm.go.id/),
> dan [earthquake.usgs.gov](https://earthquake.usgs.gov/).

## Latar belakang

Indonesia duduk di pertemuan tiga lempeng besar dan memiliki gunung api aktif terbanyak di dunia. Setiap beberapa jam,
di suatu tempat di nusantara, bumi bergetar. Umpan datanya tersedia untuk umum, tetapi tersebar di tiga lembaga dengan
tiga format berbeda: JSON BMKG, GeoJSON USGS, dan halaman HTML MAGMA. Proyek ini menyatukannya dalam satu peta,
menghapus catatan ganda, lalu bertanya: adakah pola di balik denyut itu?

## 🚀 Mulai dari sini

**Seberapa sering Indonesia dan sekitarnya diguncang gempa, dan di mana saja?** Buka aplikasinya, lalu coba tiga langkah ini:

1. **🗺️ Map**: Lihat gempa terbaru di Cincin Api, lalu naikkan Minimum magnitude di sidebar untuk gempa yang terasa.
2. **📈 Patterns**: Pelajari pola gempa susulan dan kedalaman gempa pada satu penampang wilayah.
3. **🌋 Volcanoes**: Cek gunung api berstatus Level II ke atas beserta gempa di sekitarnya.

Langkah yang sama juga tampil di aplikasi, di expander **🚀 Mulai dari sini** di atas deretan tab.

## Fitur

| Tab | Isi |
|---|---|
| 🗺️ Map | Peta Folium gelap: gempa sebagai lingkaran (ukuran = magnitudo, warna = kedalaman), 69 gunung api sebagai segitiga berwarna level MAGMA, heatmap, garis palung, daftar 12 gempa terbaru dengan tombol sorot |
| 📈 Patterns | Histogram magnitudo, hukum Gutenberg–Richter dengan **b-value** dan magnitudo kelengkapan, magnitudo vs kedalaman, penampang bujur × kedalaman (zona Wadati–Benioff), gempa per hari dan per jam, jeda antar gempa, energi kumulatif setara bom Hiroshima, zona 2°×2° paling ramai |
| 🌋 Volcanoes | Jumlah gunung api per level (Normal–Awas), tabel Level II ke atas dengan tautan laporan MAGMA, dan gempa dalam radius tertentu dari tiap gunung |
| 📋 Data & Sources | Seluruh tabel dengan gunung api terdekat, download CSV, tabel sumber, catatan pengambilan data |
| 🧭 How it works | Alur data dari umpan ke peta |

Kartu KPI di atas: jumlah gempa, gempa terakhir, gempa terbesar, **denyut 24 jam** (laju gempa sehari terakhir
dibanding laju rata-rata), gunung api Siaga/Awas, dan total energi yang dilepas.

![Pola magnitudo dan kedalaman](docs/screenshots/02_pola.png)
![Gunung api](docs/screenshots/03_gunung_api.png)

## Cara menjalankan

```bash
git clone https://github.com/Avalon2222/ring-of-fire-pulse.git
cd ring-of-fire-pulse
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```

Buka `http://localhost:8501`. Data diambil saat aplikasi dibuka dan disimpan 10 menit; tombol "Reload data"
di sidebar memaksa pengambilan baru. Jika jaringan tidak tersedia, aplikasi otomatis memakai data contoh di
`data/sample/` dan menampilkan spanduk peringatan. Mode offline juga bisa dipilih langsung di sidebar.

Pengujian: `python -m pytest tests/ -v` (27 tes, tanpa jaringan; otomatis jalan di GitHub Actions setiap push dan pull request). Perbarui data contoh:
`python scripts/perbarui_sample.py`.

## Sumber data

| Sumber | Isi | Format |
|---|---|---|
| [BMKG](https://data.bmkg.go.id/) | 15 gempa M5+ terkini dan 15 gempa dirasakan terakhir | JSON |
| [USGS FDSN Event API](https://earthquake.usgs.gov/fdsnws/event/1/) | Katalog gempa 30 hari, M ≥ 2,5, kotak 12°LS–7°LU / 94°–142°BT | GeoJSON |
| [MAGMA Indonesia](https://magma.esdm.go.id/v1/gunung-api/tingkat-aktivitas) (PVMBG) | Tingkat aktivitas 69 gunung api, Level I–IV | HTML |
| [Smithsonian GVP](https://volcano.si.edu/) | Koordinat dan elevasi gunung api (`data/gunung_api.csv`) | CSV statis |

Rincian metodologi, termasuk cara deduplikasi lintas sumber dan rumus yang dipakai, ada di
[`data/SUMBER_DATA.md`](data/SUMBER_DATA.md).

## Cara kerja (ringkas)

```mermaid
flowchart LR
    A[BMKG JSON] --> D[src/sumber.py<br/>parse · normalisasi · gabung · dedup]
    B[USGS GeoJSON] --> D
    C[MAGMA HTML] --> D
    S[data/sample/*] -.fallback.-> D
    D --> E[src/analisis.py<br/>kelas kedalaman · energi · b-value<br/>jeda · haversine · zona]
    E --> F[src/grafik.py<br/>Plotly]
    E --> G[src/peta.py<br/>Folium]
    F --> H[app.py<br/>Streamlit]
    G --> H
    E -.diuji oleh.-> T[tests/]
    D -.diuji oleh.-> T
```

Beberapa rumus inti:

- **Energi**: `log10 E[J] = 1,5 M + 4,8`; satu magnitudo naik berarti energi 32 kali lipat.
- **Gutenberg–Richter**: `log10 N(≥M) = a − b·M`, dengan `b` ditaksir cara Aki (1965) dari gempa di atas magnitudo kelengkapan.
- **Jarak**: haversine, dihitung sekaligus untuk semua pasangan gempa–gunung api dengan broadcasting numpy.

## Struktur proyek

```
ring-of-fire-pulse/
├── app.py                 # antarmuka Streamlit
├── src/
│   ├── sumber.py          # pengambilan, parser, gabung, fallback offline
│   ├── analisis.py        # pola magnitudo, kedalaman, waktu, ruang
│   ├── grafik.py          # grafik Plotly
│   └── peta.py            # peta Folium
├── data/
│   ├── gunung_api.csv     # 69 gunung api: koordinat, elevasi, provinsi
│   ├── sample/            # salinan umpan untuk mode offline dan pengujian
│   └── SUMBER_DATA.md     # sumber dan metodologi
├── scripts/perbarui_sample.py
├── tests/                 # 27 tes pytest, tanpa jaringan
└── docs/
    ├── BELAJAR.md         # panduan belajar
    ├── LATIHAN.md         # latihan bertingkat
    └── screenshots/
```

## Belajar dari proyek ini

- [`docs/BELAJAR.md`](docs/BELAJAR.md): panduan dari nol, mulai dari mengapa Indonesia bergetar, membaca tiga format umpan,
  deduplikasi, energi dan b-value, broadcasting numpy, sampai model mental Streamlit. Sekitar 3–4 jam.
- [`docs/LATIHAN.md`](docs/LATIHAN.md): sembilan latihan dari menambah satu baris CSV hingga deteksi kawanan gempa dan
  katalog SQLite, masing-masing dengan petunjuk dan kunci.

## Keterbatasan

- Jenis magnitudo antar lembaga (mb, mww, ml, skala BMKG) dicampur begitu saja; untuk gempa kecil selisihnya bisa 0,3.
- Deduplikasi memakai jendela 2 menit dan setengah derajat, sehingga gempa susulan yang sangat rapat bisa tergabung.
- b-value dari jendela 30 hari bersifat kasar; nilainya untuk memahami bentuk hukumnya, bukan untuk prakiraan.
- Garis palung digambar tangan sebagai orientasi, bukan data batas lempeng resmi.
- Halaman MAGMA dibaca dengan ekspresi reguler; perubahan tata letak situs akan membuat bagian itu jatuh ke data contoh.

## 📒 Kamus data

Setiap kolom di berkas CSV dan JSON folder `data/` dirangkum otomatis: jenis (angka bulat, angka desimal, tanggal,
boolean, kategori, atau teks), jumlah baris terisi, nilai unik, nilai terkecil dan terbesar, serta beberapa contoh.
Bagian **📒 Kamus data** di tab penjelasan menampilkannya per berkas dan bisa diunduh sebagai Markdown; salinan
yang sudah dibuat tersimpan di [`docs/KAMUS_DATA.md`](docs/KAMUS_DATA.md). Jenisnya ditebak dari isinya, jadi
kolom berisi `ya/tidak` tercatat sebagai boolean dan kolom tanggal berformat ISO 8601 tercatat sebagai tanggal.

Setelah data berubah, perbarui kamusnya:

```bash
python -m src.kamus_data          # tulis ulang docs/KAMUS_DATA.md
python -m src.kamus_data --cek    # pastikan berkas dan kolomnya masih sama (keluar 1 kalau beda)
```

## 🏆 Klasemen

Di tab penjelasan ada ekspander **🏆 Klasemen**. Pilih satu berkas data, kolom kategorinya (misalnya negara atau
provinsi), dan ukurannya: total, rata-rata, atau maksimum satu kolom angka, atau sekadar jumlah baris. Kategori lalu
diurutkan dari yang terbesar (atau terkecil) dalam grafik batang dan tabel, lengkap dengan pangsanya terhadap total;
kategori di luar daftar dilipat menjadi satu baris supaya totalnya tetap utuh.
Bawaannya `provinsi` menurut jumlah baris pada `gunung_api.csv`, sepuluh teratas.

Dari terminal:

```bash
python -m src.klasemen                       # berkas contoh, kategori dan ukuran bawaan, 10 teratas
python -m src.klasemen data/gunung_api.csv provinsi "jumlah baris" - 5 terbawah
```

Semua logikanya murni di `src/klasemen.py` dan diuji di `tests/test_klasemen.py`. Kolom kategori dikenali dari isinya
(teks dengan 2–500 nilai berbeda; tautan, pengenal, dan keterangan panjang dilewati), peringkat memakai aturan
kompetisi (nilai sama berbagi posisi dan posisi berikutnya dilompati), dan baris tanpa kategori dihitung lalu
dilaporkan, bukan dibuang diam-diam.

## 📆 Bandingkan dua periode

Di tab penjelasan ada ekspander **📆 Bandingkan dua periode**. Pilih satu berkas data, kolom waktunya, dan satuan
periode (tahun, bulan, minggu, hari, atau jam), lalu dua periode ditampilkan berdampingan: jumlah baris serta total
dan rata-rata tiap kolom angka, dengan selisih dan persentase perubahannya. Bawaannya dua periode terakhir yang ada
datanya, misalnya `19–25 Okt 2026` dan `26 Okt–1 Nov 2026` pada `sample/usgs.json`.

Dari terminal:

```bash
python -m src.dua_periode                      # berkas contoh, dua periode terakhir
python -m src.dua_periode data/sample/usgs.json time minggu 2026-10-19/2026-10-25 2026-10-26/2026-11-01
```

Semua logikanya murni di `src/dua_periode.py` dan diuji di `tests/test_dua_periode.py`. Kolom waktu dikenali dari
isinya (tanggal ISO, tahun, atau stempel waktu Unix), kolom pengenal seperti id, kode, IMO, dan MMSI serta koordinat
sengaja tidak dijumlahkan, dan periode yang kosong tidak ditawarkan supaya perbandingannya selalu punya isi.

## 🔍 Cari di semua data

Pertanyaan yang paling sering muncul saat membuka folder `data/` adalah "kata ini ada di berkas mana?". Bagian
**🔍 Cari di semua data** di tab penjelasan menjawabnya dengan satu kotak: ketik kata atau angka (minimal 2
karakter), lalu semua berkas CSV dan JSON di `data/` diperiksa sekaligus tanpa peka huruf besar maupun aksen.
Hasilnya berupa tabel berkas yang cocok (jumlah baris cocok, total baris, kolom tempat kata itu muncul) dan
beberapa contoh baris dengan kata kuncinya ditebalkan.

Logikanya ada di `src/pencarian.py` dan bisa dipakai langsung dari Python:

```python
from src import pencarian

for cocokan in pencarian.cari_di_data("Indonesia"):
    print(cocokan.berkas, cocokan.baris_cocok, cocokan.nama_kolom)
```

## 🔄 Apa yang berubah sejak cuplikan terakhir

Berkas di `data/` bisa berubah tanpa terasa, apalagi yang diperbarui otomatis. `data/cuplikan_data.json`
menyimpan cuplikan setiap berkas data pada satu titik waktu: jumlah baris, daftar kolom, ukuran, dan sidik
SHA-256 isinya. Bagian **🔄 Apa yang berubah sejak cuplikan terakhir** di tab penjelasan membandingkan data
yang sedang dipakai aplikasi dengan cuplikan itu, lalu menandai berkas yang baru, hilang, bertambah atau
berkurang baris, dan kolom yang berubah.

Setelah data baru diperiksa, perbarui cuplikannya:

```bash
python -m src.cuplikan          # tulis cuplikan baru
python -m src.cuplikan --cek    # hanya tampilkan perbedaan (keluar 1 kalau ada yang berubah)
```

## 📚 Cara mengutip

Kalau angka, grafik, atau kode dari proyek ini kamu pakai di tulisan, presentasi, atau laporan, kutip seperti ini (gaya APA):

> Avalon2222. (2026). The Pulse of the Ring of Fire [Perangkat lunak]. GitHub. https://github.com/Avalon2222/ring-of-fire-pulse. Aplikasi web: https://ring-of-fire-pulse.streamlit.app.

Versi BibTeX, kutipan untuk setiap sumber data, dan tombol unduh `.bib` ada di aplikasi, bagian **📚 Cara mengutip** (satu tempat dengan glosarium). GitHub juga membaca [`CITATION.cff`](CITATION.cff), jadi tombol **Cite this repository** di sidebar repo langsung memberi format APA dan BibTeX.

Yang paling penting tetap sumber aslinya. Sebutkan juga:

- [Data Terbuka BMKG: gempa terkini dan gempa dirasakan](https://data.bmkg.go.id/), Badan Meteorologi, Klimatologi, dan Geofisika
- [USGS FDSN Event Web Service](https://earthquake.usgs.gov/fdsnws/event/1/), U.S. Geological Survey. Lisensi: Domain publik
- [MAGMA Indonesia: tingkat aktivitas gunung api](https://magma.esdm.go.id/v1/gunung-api/tingkat-aktivitas), PVMBG, Badan Geologi
- [Volcanoes of the World](https://volcano.si.edu/), Smithsonian Institution, Global Volcanism Program

## Lisensi

Kode berlisensi MIT. Data milik lembaga masing-masing dan tunduk pada ketentuan penggunaannya.
