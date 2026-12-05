"""EDA with pandas + matplotlib. Saves charts to charts/."""
import pandas as pd, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
df = pd.read_csv(ROOT / "data" / "Churn_Modelling.csv")
print(df.shape, "nulls:", int(df.isna().sum().sum()), "dupe CustomerIds:", int(df.CustomerId.duplicated().sum()))
print(df[["CreditScore","Age","Tenure","Balance","NumOfProducts","EstimatedSalary"]].describe().round(1).to_string())
print("Overall churn rate: %.2f%%" % (df.Exited.mean()*100))
plt.rcParams.update({"figure.dpi": 130, "axes.spines.top": False, "axes.spines.right": False})
def bar(series, title, fname, xlabel):
    fig, ax = plt.subplots(figsize=(6, 4))
    s = series * 100
    bars = ax.bar(s.index.astype(str), s.values, color="#1f4e79")
    ax.axhline(df.Exited.mean()*100, color="#c0392b", ls="--", label="Overall churn")
    for b, v in zip(bars, s.values): ax.text(b.get_x()+b.get_width()/2, v+0.5, f"{v:.1f}%", ha="center", fontsize=9)
    ax.set_title(title); ax.set_ylabel("Churn rate (%)"); ax.set_xlabel(xlabel); ax.legend()
    fig.tight_layout(); fig.savefig(ROOT / "charts" / fname); fig.savefig(ROOT / "charts" / fname.replace(".png", ".svg")); plt.close(fig)
bar(df.groupby("Geography").Exited.mean(), "Churn rate by country", "eda_churn_by_geography.png", "Country")
bands = pd.cut(df.Age, [0,29,39,49,59,120], labels=["<30","30-39","40-49","50-59","60+"])
bar(df.groupby(bands, observed=True).Exited.mean(), "Churn rate by age band", "eda_churn_by_age.png", "Age band")
bar(df.groupby("NumOfProducts").Exited.mean(), "Churn rate by number of products", "eda_churn_by_products.png", "Products held")
bar(df.groupby("IsActiveMember").Exited.mean(), "Churn rate: inactive (0) vs active (1)", "eda_churn_by_activity.png", "IsActiveMember")
print("charts written")
