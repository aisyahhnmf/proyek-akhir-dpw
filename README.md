# Pipeline Kualitas Udara (Final Project Data Processing Workflow)

Masalah: membandingkan PM2.5 di Surabaya, Jakarta, Bandung, Semarang, Medan dan memprediksi rata-rata besok.
Dataset: Open-Meteo Air Quality API (CAMS), CC BY 4.0. Teknologi: Python, Pydantic, DuckDB, Airflow, Docker.

## Cara menjalankan tanpa Docker
    python -m venv .venv
    .venv\Scripts\Activate.ps1        # Linux/macOS: source .venv/bin/activate
    pip install -r requirements.txt
    pytest
    python -m src.pipeline

## Dengan Airflow
    cp .env.example .env
    docker compose up -d --build
Buka http://localhost:8080 (airflow/airflow), aktifkan lalu trigger `air_quality_pipeline`.
Jadwal otomatis pukul 06.00 WIB.

## Demo kegagalan dan pemulihan
1. Admin > Variables: `simulate_failure` = `validate`, lalu trigger.
2. Task `validate` retry lalu failed; lihat log task dan `data/logs/alerts.log`.
3. Hapus variable, lalu Clear task yang gagal. Pipeline lanjut sampai sukses.

## Hasil
`data/warehouse/air_quality.duckdb`, `data/quarantine/rejected.csv`, `reports/hasil_analisis.md`.

## Alur CI/CD
Push ke GitHub -> lint dan unit test -> build image dan DAG test -> deploy lokal dengan
`git pull && docker compose up -d --build`.

Dokumen lain: `docs/`, `reports/final_report.md`.

## Sampel data
    python -m src.sample
