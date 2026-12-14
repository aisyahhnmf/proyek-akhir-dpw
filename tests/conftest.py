"""Data di sini hanya untuk pengujian, BUKAN dataset proyek."""
from datetime import date, datetime, timedelta

import pytest

from src import config


class FakeResponse:
    def __init__(self, status, payload=None, headers=None):
        self.status_code, self.payload, self.headers = status, payload, headers or {}

    def json(self):
        return self.payload

    def raise_for_status(self):
        pass


class FakeSession:
    def get(self, url, params, timeout):
        a, b = date.fromisoformat(params["start_date"]), date.fromisoformat(params["end_date"])
        start = datetime.combine(a, datetime.min.time())
        n = ((b - a).days + 1) * 24
        hourly = {"time": [(start + timedelta(hours=i)).strftime("%Y-%m-%dT%H:%M") for i in range(n)]}
        base = {"pm2_5": 20, "pm10": 40, "carbon_monoxide": 300, "nitrogen_dioxide": 15, "ozone": 50}
        for key, value in base.items():
            hourly[key] = [value + (i % 24) * 0.5 + (i // 24) % 5 for i in range(n)]
        return FakeResponse(200, {"hourly": hourly})


@pytest.fixture
def tmp_env(tmp_path, monkeypatch):
    for name in ["RAW", "CLEAN", "QUARANTINE", "LOGS", "REPORTS"]:
        monkeypatch.setattr(config, name, tmp_path / name.lower())
    monkeypatch.setattr(config, "STATE", tmp_path / "state.json")
    monkeypatch.setattr(config, "WAREHOUSE", tmp_path / "wh.duckdb")
    monkeypatch.setattr(config, "START_DATE", date(2025, 1, 1))
    return tmp_path
