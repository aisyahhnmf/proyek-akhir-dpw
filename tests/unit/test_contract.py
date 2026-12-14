import pandas as pd

from src.validation.contract import split_records

GOOD = {"city": "Surabaya", "time": "2025-01-01T00:00", "pm2_5": 10.0, "pm10": 20.0,
        "carbon_monoxide": 100.0, "nitrogen_dioxide": 5.0, "ozone": 30.0}


def test_invalid_rows_are_quarantined_with_reason():
    rows = [GOOD,
            GOOD,  # duplikat
            {**GOOD, "time": "2025-01-01T01:00", "pm2_5": -1.0},
            {**GOOD, "time": "2025-01-01T02:00", "pm2_5": None},
            {**GOOD, "time": "2025-01-01T03:00", "pm2_5": 99.0},
            {**GOOD, "city": "Atlantis"}]
    valid, rejected = split_records(pd.DataFrame(rows))
    assert len(valid) == 1
    assert len(rejected) == 5
    assert rejected["reason"].str.len().gt(0).all()
