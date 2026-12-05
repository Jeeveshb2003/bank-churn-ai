# Methodology

## 1. Data loading and validation
- CSV → SQLite (`src/load_db.py`). Checked: 10,000 rows, no nulls, no duplicate `CustomerId`s, churn rate 20.37%.

## 2. SQL and exploratory analysis
- Five SQL queries for segment churn rates ([sql_analysis.md](sql_analysis.md)).
- `src/eda.py` plots churn rate by country, age band, product count and activity, each with the overall rate as a
  reference line (`charts/eda_*.svg`, plus PNG copies).

## 3. Feature engineering (`src/features.py`)
- Dropped the identifiers `RowNumber`, `CustomerId` and `Surname`.
- Added `BalanceZero`, `BalanceToSalary`, `AgeTenureRatio` and `ProductsPerTenure`
  ([data_dictionary.md](data_dictionary.md)).
- Encoded Gender as binary (Male = 1) and one-hot encoded Geography.

## 4. Modelling (`src/train.py`)
- **Split:** 80/20 stratified train/test split, `random_state = 42` (8,000 / 2,000 rows).
- **Baseline:** Logistic Regression in a pipeline with `StandardScaler`, `class_weight="balanced"`.
- **Main model:** XGBoost, 300 trees, `max_depth = 4`, `learning_rate = 0.05`, `subsample = colsample_bytree = 0.8`,
  `scale_pos_weight = negatives / positives` (≈ 3.9) to handle the imbalance.
- **Evaluation:** ROC-AUC, recall, precision, F1 and confusion matrix on the held-out test set at a 0.5 threshold,
  plus 5-fold stratified CV ROC-AUC on the training set.
- **Why recall matters:** missing a churner (a false negative) usually costs more than an unneeded retention offer,
  so recall on the churn class is a key metric alongside AUC.

## 5. Explainability
- `shap.TreeExplainer` on the XGBoost model using the test set.
- Importance = mean |SHAP value|. Direction = correlation between a feature's value and its SHAP value
  (> 0.5 raises risk, < −0.5 lowers risk, otherwise non-linear or mixed).

## 6. Risk tiers
- 5-fold `cross_val_predict` gives each of the 10,000 customers a probability from a model that never saw them
  (out-of-fold), which avoids optimistic in-sample scores.
- Tiers: Low < 0.33, Medium 0.33–0.66, High > 0.66. Because `scale_pos_weight` makes probabilities uncalibrated,
  the tiers are validated with the **actual** churn rate in each tier, not the predicted probability.

## 7. Insights (`src/insights.py`)
- Inputs: tier statistics (size, churn rate, average age, products, activity, balance) and the top 5 SHAP drivers.
- Backend used for the published results: **deterministic templates**. An optional LLM backend runs only if
  `OPENAI_API_KEY` is set. It has not been run, so no output in this repo comes from an LLM.
- Output: `results/insights.json`, shown in the dashboard's "AI insights" tab.

## 8. Dashboard (`app.py`)
- Streamlit app with four tabs: Explore (segment charts), Model (metrics, ROC, SHAP), Risk tiers (tier table and
  scored customers) and AI insights. It was checked to start headless and render all tabs without errors.
