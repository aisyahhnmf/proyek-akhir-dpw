import os
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = Path(os.getenv("DATA_DIR", ROOT / "data"))
RAW = DATA / "raw"
CLEAN = DATA / "clean"
QUARANTINE = DATA / "quarantine"
STATE = DATA / "state" / "watermark.json"
WAREHOUSE = DATA / "warehouse" / "air_quality.duckdb"
LOGS = DATA / "logs"
REPORTS = Path(os.getenv("REPORTS_DIR", ROOT / "reports"))

API_URL = os.getenv("API_URL", "https://air-quality-api.open-meteo.com/v1/air-quality")
START_DATE = date.fromisoformat(os.getenv("START_DATE", "2025-01-01"))
TIMEZONE = "Asia/Jakarta"
POLLUTANTS = ["pm2_5", "pm10", "carbon_monoxide", "nitrogen_dioxide", "ozone"]
CHUNK_DAYS = 90       # satu "halaman" = satu jendela tanggal
LOOKBACK_DAYS = 2     # ambil ulang untuk menangkap data yang direvisi
CITIES = {
    "Surabaya": (-7.25, 112.75),
    "Jakarta": (-6.20, 106.85),
    "Bandung": (-6.91, 107.61),
    "Semarang": (-6.97, 110.42),
    "Medan": (3.59, 98.67),
}
