# Hasil Analisis (dibuat otomatis)

Periode data: 2025-01-01 s.d. 2026-12-14

## PM2.5 harian per kota (µg/m³)
| city | rata_rata | median | maksimum |
| --- | --- | --- | --- |
| Bandung | 69.94 | 69.56 | 120.78 |
| Jakarta | 49.92 | 49.07 | 105.48 |
| Surabaya | 42.54 | 39.67 | 119.53 |
| Medan | 33.36 | 32.05 | 106.44 |
| Semarang | 29.43 | 30.00 | 66.63 |

![tren](tren_bulanan.png)
![jam](pola_jam.png)

## Prediksi PM2.5 rata-rata besok
Data latih 2815 baris, data uji 710 baris (mulai 2026-07-25, dipisah menurut waktu).

| model | MAE | RMSE |
| --- | --- | --- |
| baseline (besok = hari ini) | 8.54 | 11.25 |
| random forest | 8.15 | 10.90 |
