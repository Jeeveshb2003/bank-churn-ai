#!/usr/bin/env bash
# Reproduce everything: load DB -> SQL analysis -> EDA -> train/evaluate/SHAP/tiers -> AI insights
set -e
cd "$(dirname "$0")/src"
python load_db.py; python run_sql.py; python eda.py; python train.py; python insights.py
