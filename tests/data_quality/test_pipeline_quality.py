from datetime import date

import duckdb

from src import config
from src.analytics.analyze import analyze
from src.ingestion.openmeteo import ingest
from src.modeling.warehouse import load, quality_check
from src.transformation.transform import transform
from src.validation.contract import validate
from tests.conftest import FakeSession


def test_end_to_end_is_idempotent(tmp_env):
    def run():
        added = ingest(end=date(2025, 3, 1), session=FakeSession())
        validate()
        transform()
        load()
        quality_check()
        with duckdb.connect(str(config.WAREHOUSE), read_only=True) as con:
            return added, con.execute("SELECT count(*) FROM fact_air_quality").fetchone()[0]

    first_added, first_total = run()
    second_added, second_total = run()
    assert first_added == first_total == 60 * 24 * len(config.CITIES)
    assert second_added == 0 and second_total == first_total
    analyze()
    assert (config.REPORTS / "hasil_analisis.md").exists()
