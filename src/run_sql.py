"""Run every sql/*.sql file against SQLite; save each result to results/sql_*.csv and print it."""
import sqlite3, pandas as pd
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
con = sqlite3.connect(ROOT / "data" / "churn.db")
for f in sorted((ROOT / "sql").glob("*.sql")):
    out = pd.read_sql_query(f.read_text(), con)
    out.to_csv(ROOT / "results" / f"sql_{f.stem}.csv", index=False)
    print(f"\n== {f.name} ==\n{out.to_string(index=False)}")
