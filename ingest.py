"""Layer 1: read and clean input data."""
import pandas as pd


def load_tickets(path: str) -> pd.DataFrame:
    df = pd.read_csv(path)
    df["message"] = df["message"].fillna("").astype(str).str.strip()
    df = df.drop_duplicates(subset="message").reset_index(drop=True)
    return df
