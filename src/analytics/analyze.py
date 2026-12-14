"""Pertanyaan: kota mana yang PM2.5-nya tertinggi, dan bisakah rata-rata besok diprediksi?"""
import duckdb
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402
from sklearn.ensemble import RandomForestRegressor  # noqa: E402
from sklearn.metrics import mean_absolute_error, mean_squared_error  # noqa: E402

from src import config  # noqa: E402

FEATURES = ["city_code", "lag0", "lag1", "lag6", "mean7", "month", "dow"]


def make_supervised(daily: pd.DataFrame) -> pd.DataFrame:
    parts = []
    for code, (city, g) in enumerate(daily.groupby("city")):
        g = g.assign(date=pd.to_datetime(g["date"])).set_index("date").asfreq("D")
        s = g["pm2_5"]
        x = pd.DataFrame({"lag0": s, "lag1": s.shift(1), "lag6": s.shift(6),
                          "mean7": s.rolling(7).mean(), "target": s.shift(-1)})
        x["month"], x["dow"] = x.index.month, x.index.dayofweek
        x["city"], x["city_code"] = city, code
        parts.append(x.dropna())
    return pd.concat(parts).sort_index()


def evaluate(data: pd.DataFrame, test_fraction: float = 0.2):
    dates = data.index.unique().sort_values()
    cut = dates[int(len(dates) * (1 - test_fraction))]
    # buang baris latih yang targetnya sudah masuk periode uji
    train, test = data[data.index < cut - pd.Timedelta(days=1)], data[data.index >= cut]
    model = RandomForestRegressor(n_estimators=200, min_samples_leaf=5, random_state=42)
    model.fit(train[FEATURES], train["target"])
    preds = {"baseline (besok = hari ini)": test["lag0"], "random forest": model.predict(test[FEATURES])}
    scores = pd.DataFrame([
        {"model": n, "MAE": mean_absolute_error(test["target"], p),
         "RMSE": mean_squared_error(test["target"], p) ** 0.5} for n, p in preds.items()])
    return scores, cut, len(train), len(test)


def table(df: pd.DataFrame) -> str:
    rows = [list(df.columns), ["---"] * len(df.columns)]
    rows += [[f"{v:.2f}" if isinstance(v, float) else str(v) for v in r] for r in df.values]
    return "\n".join("| " + " | ".join(map(str, r)) + " |" for r in rows)


def analyze() -> None:
    with duckdb.connect(str(config.WAREHOUSE), read_only=True) as con:
        daily = con.execute("SELECT * FROM mart_daily ORDER BY city, date").df()
        hourly = con.execute("""SELECT c.city, f.hour, avg(f.pm2_5) AS pm2_5
            FROM fact_air_quality f JOIN dim_city c USING (city_key)
            GROUP BY ALL ORDER BY 1, 2""").df()
    config.REPORTS.mkdir(parents=True, exist_ok=True)
    summary = (daily.groupby("city")["pm2_5"].agg(rata_rata="mean", median="median", maksimum="max")
               .sort_values("rata_rata", ascending=False).reset_index())

    charts = {
        "tren_bulanan.png": daily.assign(date=pd.to_datetime(daily["date"]))
        .pivot(index="date", columns="city", values="pm2_5").resample("MS").mean(),
        "pola_jam.png": hourly.pivot(index="hour", columns="city", values="pm2_5"),
    }
    for name, frame in charts.items():
        frame.plot(figsize=(10, 4), title=name[:-4].replace("_", " "), ylabel="PM2.5 (µg/m³)")
        plt.tight_layout()
        plt.savefig(config.REPORTS / name, dpi=120)
        plt.close()

    scores, cut, n_train, n_test = evaluate(make_supervised(daily))
    (config.REPORTS / "hasil_analisis.md").write_text(f"""# Hasil Analisis (dibuat otomatis)

Periode data: {daily['date'].min():%Y-%m-%d} s.d. {daily['date'].max():%Y-%m-%d}

## PM2.5 harian per kota (µg/m³)
{table(summary)}

![tren](tren_bulanan.png)
![jam](pola_jam.png)

## Prediksi PM2.5 rata-rata besok
Data latih {n_train} baris, data uji {n_test} baris (mulai {cut:%Y-%m-%d}, dipisah menurut waktu).

{table(scores)}
""", encoding="utf-8")
