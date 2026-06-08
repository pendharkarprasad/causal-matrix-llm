"""src/parsers/historian_parser.py — Read historian time-series data."""
import pandas as pd

def read_historian(filepath):
    print(f"  Reading: {filepath}")
    df = pd.read_excel(filepath) if filepath.endswith((".xlsx",".xls")) else pd.read_csv(filepath)
    ts = next((c for c in df.columns if c.lower() in ("timestamp","datetime","date","time")), df.columns[0])
    df[ts] = pd.to_datetime(df[ts], errors="coerce")
    df = df.dropna(subset=[ts]).set_index(ts).sort_index()
    df = df.apply(pd.to_numeric, errors="coerce")
    print(f"  Rows: {len(df):,}  Tags: {len(df.columns)}  "
          f"{df.index.min().date()} → {df.index.max().date()}")
    return df
