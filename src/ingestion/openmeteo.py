import json
import logging
import random
import time
from datetime import date, timedelta

import pandas as pd
import requests

from src import config

logger = logging.getLogger("pipeline.ingestion")
RETRYABLE = {429, 500, 502, 503, 504}


def request_with_retry(params, session=None, max_attempts=5, sleep=time.sleep):
    session = session or requests.Session()
    for attempt in range(1, max_attempts + 1):
        wait = 2 ** (attempt - 1) + random.random()
        try:
            resp = session.get(config.API_URL, params=params, timeout=(5, 60))
            if resp.status_code not in RETRYABLE:
                resp.raise_for_status()  # error 4xx lain langsung dilempar
                return resp.json()
            header = resp.headers.get("Retry-After", "")
            if header.isdigit():
                wait = int(header)
            reason = f"HTTP {resp.status_code}"
        except (requests.ConnectionError, requests.Timeout) as exc:
            reason = type(exc).__name__
        if attempt == max_attempts:
            raise RuntimeError(f"Ingestion gagal setelah {max_attempts} percobaan: {reason}")
        logger.warning("percobaan %s gagal (%s), tunggu %.1f dtk", attempt, reason, wait)
        sleep(wait)


def date_windows(start: date, end: date, size: int):
    while start <= end:
        stop = min(start + timedelta(days=size - 1), end)
        yield start, stop
        start = stop + timedelta(days=1)


def load_watermark() -> dict:
    return json.loads(config.STATE.read_text()) if config.STATE.exists() else {}


def fetch_city(city, start, end, session=None) -> pd.DataFrame:
    lat, lon = config.CITIES[city]
    frames = []
    for page, (a, b) in enumerate(date_windows(start, end, config.CHUNK_DAYS), 1):
        payload = request_with_retry({
            "latitude": lat, "longitude": lon, "timezone": config.TIMEZONE,
            "hourly": ",".join(config.POLLUTANTS),
            "start_date": a.isoformat(), "end_date": b.isoformat(),
        }, session=session)
        frame = pd.DataFrame(payload["hourly"])
        logger.info("%s halaman=%s %s..%s baris=%s", city, page, a, b, len(frame))
        frames.append(frame)
    out = pd.concat(frames, ignore_index=True)
    out.insert(0, "city", city)
    return out


def ingest(end: date | None = None, session=None) -> int:
    end = end or date.today() - timedelta(days=1)
    config.RAW.mkdir(parents=True, exist_ok=True)
    state = load_watermark()
    added = 0
    for city in config.CITIES:
        start = config.START_DATE
        if city in state:
            start = max(start, date.fromisoformat(state[city]) - timedelta(days=config.LOOKBACK_DAYS))
        if start > end:
            continue
        new = fetch_city(city, start, end, session)
        path = config.RAW / f"{city.lower()}.parquet"
        old = pd.read_parquet(path) if path.exists() else new.iloc[0:0]
        merged = new if old.empty else pd.concat([old, new], ignore_index=True)
        merged = merged.drop_duplicates(["city", "time"], keep="last").sort_values("time")
        tmp = path.with_suffix(".tmp")
        merged.to_parquet(tmp, index=False)
        tmp.replace(path)
        added += len(merged) - len(old)
        # watermark disimpan hanya setelah data berhasil ditulis
        state[city] = end.isoformat()
        config.STATE.parent.mkdir(parents=True, exist_ok=True)
        config.STATE.write_text(json.dumps(state, indent=2))
    logger.info("ingestion selesai, baris baru=%s", added)
    return added
