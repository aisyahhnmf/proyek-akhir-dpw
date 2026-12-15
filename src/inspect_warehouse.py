"""Tampilkan isi warehouse DuckDB untuk bukti/demo: python -m src.inspect_warehouse"""
import duckdb

from src import config

QUERIES = {
    "Daftar tabel": "SHOW TABLES",
    "Jumlah baris per tabel": """
        SELECT 'dim_city' AS tabel, count(*) AS baris FROM dim_city
        UNION ALL SELECT 'dim_date', count(*) FROM dim_date
        UNION ALL SELECT 'fact_air_quality', count(*) FROM fact_air_quality
        UNION ALL SELECT 'mart_daily', count(*) FROM mart_daily""",
    "dim_city": "SELECT * FROM dim_city ORDER BY city_key",
    "fact_air_quality (5 baris)": "SELECT * FROM fact_air_quality LIMIT 5",
    "mart_daily: rata-rata PM2.5 per kota": """
        SELECT city, round(avg(pm2_5), 2) AS rata_rata_pm2_5, count(*) AS jumlah_hari
        FROM mart_daily GROUP BY city ORDER BY rata_rata_pm2_5 DESC""",
}

if __name__ == "__main__":
    con = duckdb.connect(str(config.WAREHOUSE), read_only=True)
    for title, sql in QUERIES.items():
        print(f"\n=== {title} ===")
        con.sql(sql).show()
    con.close()
