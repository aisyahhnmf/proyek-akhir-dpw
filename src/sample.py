"""Simpan sampel data mentah untuk dikumpulkan: python -m src.sample"""
import pandas as pd

from src import config

if __name__ == "__main__":
    out = config.ROOT / "data" / "sample" / "raw_sample.csv"
    out.parent.mkdir(parents=True, exist_ok=True)
    frames = [pd.read_parquet(p).head(48) for p in sorted(config.RAW.glob("*.parquet"))]
    pd.concat(frames).to_csv(out, index=False)
    print(out)
