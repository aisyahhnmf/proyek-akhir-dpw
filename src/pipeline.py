"""Jalankan: python -m src.pipeline [all|ingest|validate|transform|load|quality|analyze]"""
import os
import sys

from src.alerting import send_alert, setup_logging
from src.analytics.analyze import analyze
from src.ingestion.openmeteo import ingest
from src.modeling.warehouse import load, quality_check
from src.transformation.transform import transform
from src.validation.contract import validate


def run_step(name: str):
    if os.getenv("SIMULATE_FAILURE") == name:
        raise RuntimeError(f"kegagalan simulasi pada task {name}")
    return STEPS[name]()


STEPS = {"ingest": ingest, "validate": validate, "transform": transform,
         "load": load, "quality": quality_check, "analyze": analyze}


def main(argv):
    setup_logging()
    target = argv[0] if argv else "all"
    for name in (STEPS if target == "all" else [target]):
        try:
            print(f"== {name}: {run_step(name)}")
        except Exception as exc:
            send_alert(f"GAGAL step={name} error={exc}")
            raise SystemExit(1) from exc


if __name__ == "__main__":
    main(sys.argv[1:])
