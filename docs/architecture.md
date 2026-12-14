# Arsitektur dan Data Flow

```mermaid
flowchart LR
  API[Open-Meteo Air Quality API] -->|jendela 90 hari, retry, watermark| RAW[(Raw Parquet)]
  RAW --> VAL{Data contract Pydantic}
  VAL -->|invalid| Q[(Quarantine CSV + alasan)]
  VAL -->|valid| T[Transformasi: fitur waktu, flag outlier]
  T --> DW[(DuckDB Star Schema)]
  DW --> QC{Quality check}
  QC --> AN[EDA + prediksi PM2.5]
  AF[Airflow DAG harian] -. mengatur .-> API
  AF -. kegagalan .-> AL[alerts.log / Discord]
  GIT[Git push] --> CI[GitHub Actions: lint, test, build image] --> DEP[docker compose up]
```

## Keputusan desain
- **Batch harian**, karena data berubah per jam dan analisisnya harian.
- **Idempotent:** raw dideduplikasi per (city, time); tabel warehouse dibangun ulang penuh.
- **Pagination:** API ini tidak memiliki nomor halaman, sehingga data diambil per jendela tanggal.
