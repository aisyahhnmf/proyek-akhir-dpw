import duckdb
import pandas as pd

from src import config

CHECKS = {
    "fakta_tidak_kosong": "SELECT CASE WHEN count(*) = 0 THEN 1 ELSE 0 END FROM fact_air_quality",
    "grain_unik": """SELECT count(*) FROM (SELECT city_key, date_key, hour FROM fact_air_quality
                     GROUP BY ALL HAVING count(*) > 1)""",
    "fk_kota": "SELECT count(*) FROM fact_air_quality f ANTI JOIN dim_city d USING (city_key)",
    "fk_tanggal": "SELECT count(*) FROM fact_air_quality f ANTI JOIN dim_date d USING (date_key)",
    "pm25_tidak_null": "SELECT count(*) FROM fact_air_quality WHERE pm2_5 IS NULL",
    "jumlah_sama_dengan_staging": """SELECT abs((SELECT count(*) FROM staging_snapshot)
                                     - (SELECT count(*) FROM fact_air_quality))""",
}


def load() -> None:
    staging = pd.read_parquet(config.CLEAN / "transformed.parquet")
    cities = pd.DataFrame([(c, la, lo) for c, (la, lo) in config.CITIES.items()],
                          columns=["city", "latitude", "longitude"])
    config.WAREHOUSE.parent.mkdir(parents=True, exist_ok=True)
    with duckdb.connect(str(config.WAREHOUSE)) as con:
        con.register("staging", staging)
        con.register("cities", cities)
        con.execute((config.ROOT / "sql" / "star_schema.sql").read_text())
        con.execute("CREATE OR REPLACE TABLE staging_snapshot AS SELECT city, time FROM staging")


def quality_check() -> dict:
    with duckdb.connect(str(config.WAREHOUSE), read_only=True) as con:
        results = {name: con.execute(sql).fetchone()[0] for name, sql in CHECKS.items()}
    failed = {k: v for k, v in results.items() if v}
    if failed:
        raise ValueError(f"quality check gagal: {failed}")
    return results
