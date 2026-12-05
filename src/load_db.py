"""Load Churn_Modelling.csv into SQLite and verify the row count."""
import sqlite3, pandas as pd
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
df = pd.read_csv(ROOT / "data" / "Churn_Modelling.csv")
assert len(df) == 10000, f"expected 10,000 rows, got {len(df)}"
con = sqlite3.connect(ROOT / "data" / "churn.db")
df.to_sql("customers", con, if_exists="replace", index=False)
n = con.execute("SELECT COUNT(*) FROM customers").fetchone()[0]
print(f"Loaded {n} rows into data/churn.db (table: customers); overall churn rate = "
      f"{df.Exited.mean()*100:.2f}%")
