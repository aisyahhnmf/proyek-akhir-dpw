# Sumber Data dan Skema

| Item | Keterangan |
|---|---|
| Sumber | https://open-meteo.com/en/docs/air-quality-api |
| Penerbit | Open-Meteo, dengan data model CAMS (Copernicus) |
| Lisensi | CC BY 4.0, wajib atribusi Open-Meteo dan CAMS |
| Tanggal akses | ISI tanggal saat pipeline dijalankan |
| Periode | 2025-01-01 s.d. H-1 |
| Unit observasi | Satu kota, satu jam |
| Keterbatasan | Hasil model global (sekitar 45 km), bukan sensor lapangan; satu titik koordinat per kota |

## Tabel
| Tabel | Grain / kunci | Kolom |
|---|---|---|
| fact_air_quality | city_key, date_key, hour | pm2_5, pm10, carbon_monoxide, nitrogen_dioxide, ozone (µg/m³), is_outlier |
| dim_city | city_key | city, latitude, longitude |
| dim_date | date_key | date, year, month, day_name, is_weekend |
| mart_daily (view) | city, date | pm2_5, pm10, pm2_5_max, n_hours |

## Kontrak data
Semua kolom wajib; nilai tidak negatif dan di bawah batas atas; pm2_5 <= pm10 (+1); kota terdaftar;
(city, time) unik. Jika lebih dari 20% baris ditolak, pipeline berhenti.
