import pandas as pd

from src import config


def add_features(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df["date_key"] = df["time"].dt.strftime("%Y%m%d").astype(int)
    df["date"] = df["time"].dt.date
    df["hour"] = df["time"].dt.hour
    # outlier hanya ditandai, tidak dibuang: lonjakan polusi bisa nyata
    grouped = df.groupby("city")["pm2_5"]
    q1, q3 = grouped.transform("quantile", 0.25), grouped.transform("quantile", 0.75)
    df["is_outlier"] = df["pm2_5"] > q3 + 1.5 * (q3 - q1)
    return df


def transform() -> int:
    df = add_features(pd.read_parquet(config.CLEAN / "validated.parquet"))
    df.to_parquet(config.CLEAN / "transformed.parquet", index=False)
    return len(df)
