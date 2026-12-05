"""Download the Churn Modelling dataset into data/Churn_Modelling.csv.

Original source (Kaggle, login required): https://www.kaggle.com/datasets/shrutimechlearn/churn-modelling
This script uses a public GitHub mirror of the same file."""
import urllib.request
from pathlib import Path

URL = "https://raw.githubusercontent.com/sharmaroshan/Churn-Modelling-Dataset/master/Churn_Modelling.csv"
out = Path(__file__).resolve().parents[1] / "data" / "Churn_Modelling.csv"
out.parent.mkdir(exist_ok=True)
urllib.request.urlretrieve(URL, out)
rows = sum(1 for _ in open(out)) - 1
print(f"Saved {out} ({rows:,} rows)")
