"""Train logistic regression baseline + XGBoost, evaluate on held-out test set, SHAP, risk tiers."""
import json, joblib, numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt, shap
from pathlib import Path
from sklearn.model_selection import train_test_split, StratifiedKFold, cross_val_predict
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import roc_auc_score, recall_score, precision_score, f1_score, roc_curve, confusion_matrix
from xgboost import XGBClassifier
from features import build

ROOT = Path(__file__).resolve().parents[1]
SEED = 42
raw = pd.read_csv(ROOT / "data" / "Churn_Modelling.csv")
X, y = build(raw)
Xtr, Xte, ytr, yte = train_test_split(X, y, test_size=0.2, stratify=y, random_state=SEED)
print(f"train={len(Xtr)} test={len(Xte)} churn rate train={ytr.mean():.4f} test={yte.mean():.4f}")

lr = make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000, class_weight="balanced", random_state=SEED))
spw = (ytr == 0).sum() / (ytr == 1).sum()
xgb_kw = dict(n_estimators=300, max_depth=4, learning_rate=0.05, subsample=0.8, colsample_bytree=0.8,
              scale_pos_weight=spw, eval_metric="auc", random_state=SEED, n_jobs=2)
xgb = XGBClassifier(**xgb_kw)
res, probs = {}, {}
for name, m in [("Logistic Regression (baseline)", lr), ("XGBoost", xgb)]:
    m.fit(Xtr, ytr)
    p = m.predict_proba(Xte)[:, 1]; pred = (p >= 0.5).astype(int); probs[name] = p
    res[name] = dict(roc_auc=roc_auc_score(yte, p), recall=recall_score(yte, pred),
                     precision=precision_score(yte, pred), f1=f1_score(yte, pred),
                     confusion_matrix=confusion_matrix(yte, pred).tolist())
    print(name, {k: (round(v, 4) if not isinstance(v, list) else v) for k, v in res[name].items()})

# 5-fold CV ROC-AUC on the training set (sanity check on stability)
cv = StratifiedKFold(5, shuffle=True, random_state=SEED)
from sklearn.model_selection import cross_val_score
res["XGBoost"]["cv_roc_auc_train_mean"] = float(cross_val_score(XGBClassifier(**xgb_kw), Xtr, ytr, cv=cv, scoring="roc_auc").mean())
res["Logistic Regression (baseline)"]["cv_roc_auc_train_mean"] = float(cross_val_score(lr, Xtr, ytr, cv=cv, scoring="roc_auc").mean())
print("CV AUC", {k: round(v["cv_roc_auc_train_mean"], 4) for k, v in res.items()})

# ROC curve chart
plt.rcParams.update({"figure.dpi": 130, "axes.spines.top": False, "axes.spines.right": False})
fig, ax = plt.subplots(figsize=(5.5, 5))
for name, p in probs.items():
    fpr, tpr, _ = roc_curve(yte, p); ax.plot(fpr, tpr, label=f"{name} (AUC {res[name]['roc_auc']:.3f})")
ax.plot([0, 1], [0, 1], "k--", lw=1); ax.set_xlabel("False positive rate"); ax.set_ylabel("True positive rate")
ax.set_title("ROC curves – held-out test set"); ax.legend(loc="lower right"); fig.tight_layout()
fig.savefig(ROOT / "charts" / "roc_curves.png"); fig.savefig(ROOT / "charts" / "roc_curves.svg"); plt.close(fig)

# SHAP on XGBoost (test set)
expl = shap.TreeExplainer(xgb); sv = expl.shap_values(Xte)
shap.summary_plot(sv, Xte, show=False, max_display=12); plt.title("SHAP: drivers of churn (XGBoost)")
plt.tight_layout(); plt.savefig(ROOT / "charts" / "shap_summary.png", dpi=130, bbox_inches="tight"); plt.savefig(ROOT / "charts" / "shap_summary.svg", bbox_inches="tight"); plt.close()
imp = pd.Series(np.abs(sv).mean(0), index=X.columns).sort_values(ascending=False)
direction = {c: float(np.corrcoef(Xte[c], sv[:, i])[0, 1]) if Xte[c].nunique() > 1 else 0.0 for i, c in enumerate(X.columns)}
shap_df = pd.DataFrame({"feature": imp.index, "mean_abs_shap": imp.values,
                        "direction_corr": [direction[c] for c in imp.index]})
shap_df.to_csv(ROOT / "results" / "shap_importance.csv", index=False)
print("Top SHAP drivers:\n", shap_df.head(8).round(4).to_string(index=False))

# Out-of-fold XGBoost probabilities for ALL 10,000 customers -> risk tiers (no in-sample leakage)
oof = cross_val_predict(XGBClassifier(**{**xgb_kw, "scale_pos_weight": (y == 0).sum() / (y == 1).sum()}), X, y, cv=cv, method="predict_proba")[:, 1]
scored = raw.copy(); scored["churn_prob"] = oof
scored["risk_tier"] = pd.cut(oof, [-1, 0.33, 0.66, 2], labels=["Low", "Medium", "High"])
scored.to_csv(ROOT / "results" / "scored_customers.csv", index=False)
tier = scored.groupby("risk_tier", observed=True).agg(customers=("Exited", "size"), actual_churn_rate=("Exited", "mean"),
        avg_prob=("churn_prob", "mean"), avg_balance=("Balance", "mean"), avg_age=("Age", "mean"),
        avg_products=("NumOfProducts", "mean"), active_share=("IsActiveMember", "mean")).reset_index()
tier["pct_of_customers"] = tier.customers / len(scored)
tier["share_of_all_churners"] = scored.groupby("risk_tier", observed=True).Exited.sum().values / scored.Exited.sum()
tier.to_csv(ROOT / "results" / "risk_tiers.csv", index=False)
print("Risk tiers (OOF):\n", tier.round(3).to_string(index=False))
fig, ax = plt.subplots(figsize=(5.5, 4))
b = ax.bar(tier.risk_tier.astype(str), tier.actual_churn_rate * 100, color=["#27ae60", "#f39c12", "#c0392b"])
for r, v in zip(b, tier.actual_churn_rate * 100): ax.text(r.get_x()+r.get_width()/2, v+1, f"{v:.1f}%", ha="center")
ax.set_ylabel("Actual churn rate (%)"); ax.set_title("Actual churn by predicted risk tier (5-fold out-of-fold)"); fig.tight_layout()
fig.savefig(ROOT / "charts" / "risk_tiers.png"); fig.savefig(ROOT / "charts" / "risk_tiers.svg"); plt.close(fig)

joblib.dump({"model": xgb, "columns": list(X.columns)}, ROOT / "results" / "xgb_model.joblib")
json.dump({"dataset_rows": len(raw), "train_rows": len(Xtr), "test_rows": len(Xte), "seed": SEED,
           "models": res}, open(ROOT / "results" / "metrics.json", "w"), indent=2)
print("saved")
