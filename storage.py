"""Layer 5: save results to SQLite and CSV."""
import sqlite3
import pandas as pd

COLUMNS = ["id", "message", "status", "ignore_reason", "category", "priority",
           "sentiment", "product", "auto_reply", "processed_at"]


def save(rows: list, db_path: str, csv_path: str):
    df = pd.DataFrame(rows, columns=COLUMNS)
    df.to_csv(csv_path, index=False)
    with sqlite3.connect(db_path) as conn:
        df.to_sql("tickets", conn, if_exists="replace", index=False)
    return df
