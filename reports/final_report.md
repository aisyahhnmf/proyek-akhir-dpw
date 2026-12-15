# Laporan Akhir: Pipeline Kualitas Udara Lima Kota
> Catatan: angka di laporan ini berasal dari run 14 Desember 2026 (data 1 Januari 2025 s.d. 13 Desember 2026, 85.440 baris).
> File `reports/hasil_analisis.md` dan grafiknya dibuat ulang otomatis setiap kali pipeline dijalankan, sehingga angkanya
> bisa sedikit berbeda karena data harian bertambah (watermark mengambil data baru).

## 1. Masalah dan pertanyaan analitik
Kota mana yang memiliki PM2.5 tertinggi, bagaimana polanya, dan dapatkah rata-rata PM2.5 besok diprediksi?

## 2. Arsitektur
Lihat `docs/architecture.md`.

## 3. Data dan cleaning
Lihat `docs/data_dictionary.md`. Record invalid dikarantina, bukan diimputasi, sehingga rata-rata harian
bisa dihitung dari kurang dari 24 jam (lihat `n_hours`). Outlier hanya ditandai karena lonjakan bisa nyata.
Jumlah baris ditolak: 0 dari 85.440 baris (5 kota × 712 hari × 24 jam, 1 Januari 2025 s.d. 13 Desember 2026).
Seluruh data dari API lolos kontrak, dan tidak ada jam yang hilang. Aturan kontrak tetap aktif: unit test
`tests/unit` membuktikan bahwa record dengan nilai negatif, pm2_5 > pm10, kota tidak terdaftar, atau
duplikat (city, time) masuk karantina beserta alasannya.

## 4. Hasil dan evaluasi
Lihat `reports/hasil_analisis.md`. Interpretasi:

**Perbandingan antarkota.** Selama 1 Januari 2025 s.d. 13 Desember 2026, Bandung memiliki rata-rata PM2.5
harian tertinggi (69,98 µg/m³), disusul Jakarta (49,92), Surabaya (42,51), Medan (33,36), dan Semarang (29,42).
Median Bandung (69,58 µg/m³) berada di atas baku mutu nasional 24 jam (55 µg/m³, PP 22/2021). Artinya,
lebih dari separuh hari di Bandung melampaui baku mutu harian. Kota lain memiliki median di bawah 55 µg/m³,
tetapi nilai maksimumnya tetap melampaui batas itu (Jakarta 105,48; Surabaya 119,53; Medan 106,44;
Semarang 66,63), sehingga semua kota pernah mengalami hari dengan udara tidak sehat. Rata-rata kelima kota
juga jauh di atas baku mutu tahunan nasional (15 µg/m³) dan pedoman WHO 2021 (5 µg/m³ tahunan,
15 µg/m³ 24 jam).

**Pola waktu.** Secara musiman, PM2.5 cenderung rendah pada Desember–Februari (musim hujan) dan naik pada
Juni–Oktober (musim kemarau). Bandung mencapai rata-rata bulanan tertinggi pada September–Oktober 2026
(sekitar 92 µg/m³) dan terendah pada Januari 2026 (sekitar 46 µg/m³). Semarang juga paling rendah pada
Januari 2026 (sekitar 14 µg/m³). Surabaya menunjukkan lonjakan tajam pada November 2025 (sekitar 77 µg/m³)
yang tidak terjadi di kota lain, sehingga perlu ditelusuri lebih lanjut. Dalam sehari, PM2.5 di sebagian
besar kota tinggi pada malam hingga pagi dan paling rendah pada pukul 10.00–16.00. Surabaya dan Jakarta
memiliki puncak pagi sekitar pukul 06.00–07.00 (Surabaya sekitar 76, Jakarta sekitar 67 µg/m³), bertepatan
dengan jam berangkat kerja. Bandung memiliki puncak tertinggi pada pukul 22.00–00.00 (sekitar 108 µg/m³).
Semarang relatif datar sepanjang hari (sekitar 27–34 µg/m³). Pola rendah di siang hari kemungkinan
terjadi karena udara bercampur lebih baik saat siang, sedangkan pada malam hari polutan lebih mudah
tertahan di dekat permukaan.

**Prediksi.** Pada data uji (25 Juli s.d. 13 Desember 2026, dipisah menurut waktu), Random Forest
menghasilkan MAE 8,12 dan RMSE 10,83 µg/m³, lebih baik daripada baseline "besok = hari ini" (MAE 8,58;
RMSE 11,29). Penurunan MAE sekitar 5,4% dan RMSE sekitar 4,1% menunjukkan bahwa model memberi nilai
tambah, tetapi kecil. PM2.5 hari ini sudah menjadi prediktor yang kuat untuk esok hari. Rata-rata kesalahan
sekitar 8 µg/m³ masih cukup untuk memberi peringatan dini, misalnya untuk menandai hari yang berpotensi
melewati 55 µg/m³. Akurasinya kemungkinan bisa naik bila variabel cuaca (angin, hujan) ditambahkan.

**Catatan.** Nilai ini berasal dari model CAMS dengan resolusi sekitar 45 km pada satu titik per kota,
bukan dari sensor lapangan. Jadi angka ini lebih tepat dibaca sebagai perbandingan relatif antarkota
daripada sebagai ukuran paparan warga yang pasti.

## 5. Keterbatasan
Data hasil model, bukan sensor; model prediksi belum memakai variabel cuaca; kurang dari dua tahun data.

## 6. Rekomendasi
Tambahkan variabel cuaca dan validasi terhadap data sensor lapangan.

## 7. Pembagian kerja
Dikerjakan secara individu: perancangan, implementasi pipeline, pengujian, analisis, dan dokumentasi.
