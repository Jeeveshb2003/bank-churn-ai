"""AI insights step: segment stats + SHAP drivers -> plain-English retention recommendations.

Pluggable: if OPENAI_API_KEY is set, calls the OpenAI chat-completions API (model from OPENAI_MODEL,
default gpt-4o-mini). Otherwise (or on any API error) falls back to a deterministic template generator.
The output records which backend produced it ("backend" field)."""
import json, os, urllib.request
import pandas as pd
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]

def _facts():
    tiers = pd.read_csv(ROOT / "results" / "risk_tiers.csv")
    shap = pd.read_csv(ROOT / "results" / "shap_importance.csv").head(5)
    return tiers, shap

def _dir(c):
    # |corr| between feature value and its SHAP value; weak correlation = non-monotonic effect
    return "raises risk" if c > 0.5 else "lowers risk" if c < -0.5 else "non-linear / mixed effect"

def _template(tiers, shap):
    drivers = ", ".join(f"{r.feature} ({_dir(r.direction_corr)})" for r in shap.itertuples())
    out = {"top_drivers": drivers, "segments": {}}
    for r in tiers.itertuples():
        stat = (f"{r.customers:,} customers ({r.pct_of_customers:.0%}), actual churn {r.actual_churn_rate:.1%}, "
                f"avg age {r.avg_age:.0f}, {r.avg_products:.2f} products, {r.active_share:.0%} active, "
                f"avg balance ${r.avg_balance:,.0f}; holds {r.share_of_all_churners:.0%} of all churners.")
        if r.risk_tier == "High":
            rec = ("Priority retention outreach: relationship-manager calls and tailored offers for older, "
                   "inactive customers with few products; review product bundles (3-4 product holders churn heavily) "
                   "and Germany-specific service gaps.")
        elif r.risk_tier == "Medium":
            rec = ("Re-engagement campaigns: nudge inactive members with usage incentives and cross-sell a second "
                   "suitable product, since 2-product customers churn least.")
        else:
            rec = "Maintain service quality; low-cost loyalty touches and monitor for drift in activity or product count."
        out["segments"][str(r.risk_tier)] = {"stats": stat, "recommendation": rec}
    out["backend"] = "template"
    return out

def _llm(tiers, shap, key):
    prompt = ("You are a retail-banking retention analyst. Using ONLY these facts, write for each risk tier "
              "(High, Medium, Low) a 2-sentence plain-English retention recommendation. Return JSON: "
              '{"segments": {"High": "...", "Medium": "...", "Low": "..."}}.\n'
              f"Risk tiers: {tiers.round(3).to_json(orient='records')}\nTop SHAP churn drivers: {shap.round(3).to_json(orient='records')}")
    body = json.dumps({"model": os.getenv("OPENAI_MODEL", "gpt-4o-mini"), "response_format": {"type": "json_object"},
                       "messages": [{"role": "user", "content": prompt}]}).encode()
    req = urllib.request.Request("https://api.openai.com/v1/chat/completions", body,
                                 {"Authorization": f"Bearer {key}", "Content-Type": "application/json"})
    msg = json.load(urllib.request.urlopen(req, timeout=60))["choices"][0]["message"]["content"]
    segs = json.loads(msg)["segments"]
    base = _template(tiers, shap)
    for t, text in segs.items():
        if t in base["segments"]: base["segments"][t]["recommendation"] = text
    base["backend"] = f"llm:{os.getenv('OPENAI_MODEL', 'gpt-4o-mini')}"
    return base

def generate():
    tiers, shap = _facts()
    key = os.getenv("OPENAI_API_KEY")
    if key:
        try: return _llm(tiers, shap, key)
        except Exception as e: print("LLM call failed, using template:", e)
    return _template(tiers, shap)

if __name__ == "__main__":
    res = generate()
    (ROOT / "results" / "insights.json").write_text(json.dumps(res, indent=2))
    print("backend:", res["backend"]); print("Top drivers:", res["top_drivers"])
    for t, v in res["segments"].items(): print(f"\n[{t}] {v['stats']}\n  -> {v['recommendation']}")
