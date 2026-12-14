# Laporan Akhir: Pipeline Kualitas Udara Lima Kota

## 1. Masalah dan pertanyaan analitik
Kota mana yang memiliki PM2.5 tertinggi, bagaimana polanya, dan dapatkah rata-rata PM2.5 besok diprediksi?

## 2. Arsitektur
Lihat `docs/architecture.md`.

## 3. Data dan cleaning
Lihat `docs/data_dictionary.md`. Record invalid dikarantina, bukan diimputasi, sehingga rata-rata harian
bisa dihitung dari kurang dari 24 jam (lihat `n_hours`). Outlier hanya ditandai karena lonjakan bisa nyata.
Jumlah baris ditolak: ISI.

## 4. Hasil dan evaluasi
Lihat `reports/hasil_analisis.md`. Interpretasi: ISI setelah dijalankan.

## 5. Keterbatasan
Data hasil model, bukan sensor; model prediksi belum memakai variabel cuaca; kurang dari dua tahun data.

## 6. Rekomendasi
Tambahkan variabel cuaca dan validasi terhadap data sensor lapangan.

## 7. Pembagian kerja
ISI.
