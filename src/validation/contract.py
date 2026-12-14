import logging
from datetime import datetime

import pandas as pd
from pydantic import BaseModel, ConfigDict, Field, ValidationError, field_validator, model_validator

from src import config

logger = logging.getLogger("pipeline.validation")


class AirQualityRecord(BaseModel):
    model_config = ConfigDict(extra="forbid", allow_inf_nan=False)

    city: str
    time: datetime
    pm2_5: float = Field(ge=0, le=1000)
    pm10: float = Field(ge=0, le=2000)
    carbon_monoxide: float = Field(ge=0, le=50000)
    nitrogen_dioxide: float = Field(ge=0, le=2000)
    ozone: float = Field(ge=0, le=1000)

    @field_validator("city")
    @classmethod
    def known_city(cls, v):
        if v not in config.CITIES:
            raise ValueError("kota tidak dikenal")
        return v

    @model_validator(mode="after")
    def pm25_within_pm10(self):
        if self.pm2_5 > self.pm10 + 1:  # toleransi pembulatan
            raise ValueError("pm2_5 melebihi pm10")
        return self


def split_records(df: pd.DataFrame):
    valid, rejected, seen = [], [], set()
    for row in df.to_dict("records"):
        clean = {k: (None if pd.isna(v) else v) for k, v in row.items()}
        try:
            rec = AirQualityRecord(**clean)
            key = (rec.city, rec.time)
            if key in seen:
                raise ValueError("duplikat city+time")
            seen.add(key)
            valid.append(rec.model_dump())
        except (ValidationError, ValueError) as exc:
            if isinstance(exc, ValidationError):
                reason = "; ".join(
                    f"{'.'.join(map(str, e['loc'])) or 'aturan_bisnis'}: {e['msg']}" for e in exc.errors())
            else:
                reason = str(exc)
            rejected.append({**{k: str(v) for k, v in clean.items()}, "reason": reason})
    return pd.DataFrame(valid), pd.DataFrame(rejected)


def validate(max_reject_ratio: float = 0.2) -> dict:
    files = sorted(config.RAW.glob("*.parquet"))
    if not files:
        raise FileNotFoundError("data raw belum ada, jalankan ingest")
    valid, rejected = split_records(pd.concat(map(pd.read_parquet, files), ignore_index=True))
    total = len(valid) + len(rejected)
    config.QUARANTINE.mkdir(parents=True, exist_ok=True)
    rejected.to_csv(config.QUARANTINE / "rejected.csv", index=False)
    stats = {"total": total, "valid": len(valid), "rejected": len(rejected)}
    logger.info("validasi %s", stats)
    if total == 0 or len(rejected) / total > max_reject_ratio:
        raise ValueError(f"fail-fast: terlalu banyak data ditolak {stats}")
    config.CLEAN.mkdir(parents=True, exist_ok=True)
    valid.to_parquet(config.CLEAN / "validated.parquet", index=False)
    return stats
