# Hasil Analisis (dibuat otomatis)

Periode data: 2025-01-01 s.d. 2026-12-13

## PM2.5 harian per kota (µg/m³)
| city | rata_rata | median | maksimum |
| --- | --- | --- | --- |
| Bandung | 69.98 | 69.58 | 120.78 |
| Jakarta | 49.92 | 49.06 | 105.48 |
| Surabaya | 42.51 | 39.63 | 119.53 |
| Medan | 33.36 | 32.06 | 106.44 |
| Semarang | 29.42 | 29.94 | 66.63 |

![tren](tren_bulanan.png)
![jam](pola_jam.png)

## Prediksi PM2.5 rata-rata besok
Data latih 2815 baris, data uji 705 baris (mulai 2026-07-25, dipisah menurut waktu).

| model | MAE | RMSE |
| --- | --- | --- |
| baseline (besok = hari ini) | 8.58 | 11.29 |
| random forest | 8.12 | 10.83 |
