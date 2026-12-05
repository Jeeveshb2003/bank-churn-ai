"""Streamlit dashboard: churn analytics, model results, risk tiers, AI insights.
Run:  streamlit run app.py   (after running the pipeline: see README)"""
import json, sys, pandas as pd, streamlit as st
from pathlib import Path
ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "src"))
import insights

st.set_page_config(page_title="Bank Churn AI", layout="wide")
st.title("Bank Customer Churn Prediction with AI-Generated Insights")
scored = pd.read_csv(ROOT / "results" / "scored_customers.csv")
metrics = json.load(open(ROOT / "results" / "metrics.json"))
shap_df = pd.read_csv(ROOT / "results" / "shap_importance.csv")
tiers = pd.read_csv(ROOT / "results" / "risk_tiers.csv")

c1, c2, c3, c4 = st.columns(4)
x = metrics["models"]["XGBoost"]
c1.metric("Customers", f"{len(scored):,}"); c1.caption("Kaggle Bank Customer Churn")
c2.metric("Overall churn", f"{scored.Exited.mean():.1%}")
c3.metric("XGBoost ROC-AUC (test)", f"{x['roc_auc']:.3f}")
c4.metric("XGBoost recall / precision", f"{x['recall']:.2f} / {x['precision']:.2f}")

tab1, tab2, tab3, tab4 = st.tabs(["Explore", "Model", "Risk tiers", "AI insights"])
with tab1:
    dim = st.selectbox("Churn rate by", ["Geography", "Gender", "NumOfProducts", "IsActiveMember", "HasCrCard"])
    st.bar_chart(scored.groupby(dim).Exited.mean().mul(100).rename("churn rate (%)"))
    ab = pd.cut(scored.Age, [0, 29, 39, 49, 59, 120], labels=["<30", "30-39", "40-49", "50-59", "60+"])
    st.subheader("By age band"); st.bar_chart(scored.groupby(ab, observed=True).Exited.mean().mul(100))
with tab2:
    st.dataframe(pd.DataFrame(metrics["models"]).T[["roc_auc", "recall", "precision", "f1"]].round(3))
    st.image(str(ROOT / "charts" / "roc_curves.png")); st.image(str(ROOT / "charts" / "shap_summary.png"))
    st.dataframe(shap_df.head(10).round(3))
with tab3:
    st.dataframe(tiers.round(3)); st.image(str(ROOT / "charts" / "risk_tiers.png"))
    tier = st.selectbox("Show customers in tier", ["High", "Medium", "Low"])
    st.dataframe(scored[scored.risk_tier == tier].sort_values("churn_prob", ascending=False).head(50)
                 [["CustomerId", "Geography", "Age", "NumOfProducts", "IsActiveMember", "Balance", "churn_prob"]])
with tab4:
    res = insights.generate()
    st.caption(f"Insight generator backend: **{res['backend']}**")
    st.write("Top drivers:", res["top_drivers"])
    for t, v in res["segments"].items():
        st.subheader(f"{t} risk"); st.write(v["stats"]); st.success(v["recommendation"])
