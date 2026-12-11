# 📒 Kamus data · The Pulse of the Ring of Fire

Dibuat otomatis dari isi folder `data/` pada 11 Des 2026 20:07 WIB dengan `python -m src.kamus_data`. 3 berkas data, 20 kolom, 282 baris. Jenis kolom: 4 angka bulat, 3 angka desimal, 8 kategori, 5 teks.

| Berkas | Baris | Kolom | Jenis kolom |
|---|---:|---:|---|
| `gunung_api.csv` | 69 | 6 | 1 angka bulat, 2 angka desimal, 2 kategori, 1 teks |
| `sample/magma_level.csv` | 69 | 5 | 1 angka bulat, 2 kategori, 2 teks |
| `sample/usgs.json` | 144 | 9 | 2 angka bulat, 1 angka desimal, 4 kategori, 2 teks |

## `gunung_api.csv`

69 baris · 6 kolom

| Kolom | Jenis | Terisi | Unik | Min | Maks | Contoh |
|---|---|---:|---:|---|---|---|
| `nama` | teks | 69 | 69 |  |  | Agung · Ambang · Anak Krakatau |
| `lat` | angka desimal | 69 | 68 | -8.9 | 5.45 | -8.34 · 0.75 · -6.1 |
| `lon` | angka desimal | 69 | 69 | 95.66 | 129.87 | 115.51 · 124.42 · 105.42 |
| `elevasi_m` | angka bulat | 69 | 68 | 0 | 3800 | 3031 · 1795 · 155 |
| `provinsi` | kategori | 69 | 18 |  |  | Nusa Tenggara Timur · Sulawesi Utara · Jawa Barat |
| `sumber` | kategori | 69 | 1 |  |  | Smithsonian GVP |

## `sample/magma_level.csv`

69 baris · 5 kolom

| Kolom | Jenis | Terisi | Unik | Min | Maks | Contoh |
|---|---|---:|---:|---|---|---|
| `nama` | teks | 69 | 69 |  |  | Anak Krakatau · Merapi · Semeru |
| `provinsi` | kategori | 69 | 19 |  |  | Nusa Tenggara Timur · Sulawesi Utara · Jawa Barat |
| `level` | angka bulat | 69 | 3 | 1 | 3 | 3 · 2 · 1 |
| `status` | kategori | 69 | 3 |  |  | Normal · Waspada · Siaga |
| `url_laporan` | teks | 69 | 69 |  |  | https://magma.esdm.go.id/v1/gunung-api/… · https://magma.esdm.go.id/v1/gunung-api/… · https://magma.esdm.go.id/v1/gunung-api/… |

## `sample/usgs.json`

144 baris · 9 kolom

| Kolom | Jenis | Terisi | Unik | Min | Maks | Contoh |
|---|---|---:|---:|---|---|---|
| `mag` | angka desimal | 144 | 17 | 4 | 5.7 | 4.3 · 4.2 · 4.4 |
| `place` | teks | 144 | 138 |  |  | Banda Sea · 262 km NNE of Lospalos, Timor Leste · 26 km SW of Tambolaka, Indonesia |
| `time` | angka bulat | 144 | 144 | 1790919534869 | 1793452208987 | 1793452208987 · 1793379282737 · 1793309677360 |
| `url` | teks | 144 | 144 |  |  | https://earthquake.usgs.gov/earthquakes… · https://earthquake.usgs.gov/earthquakes… · https://earthquake.usgs.gov/earthquakes… |
| `magType` | kategori | 144 | 2 |  |  | mb · mww |
| `status` | kategori | 144 | 1 |  |  | reviewed |
| `tsunami` | angka bulat | 144 | 1 | 0 | 0 | 0 |
| `type` | kategori | 144 | 1 |  |  | earthquake |
| `geometri` | kategori | 144 | 1 |  |  | Point |
