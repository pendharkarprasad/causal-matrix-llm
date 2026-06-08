"""Pearson correlation algorithm."""
import numpy as np
from scipy import stats
MIN_N = 30

def run_pearson(historian, tags, min_corr=0.25, alpha=0.05):
    results = []
    for c in tags:
        for e in tags:
            if c == e: continue
            s = historian[[c, e]].dropna()
            if len(s) < MIN_N: continue
            r, p = stats.pearsonr(s[c].values, s[e].values)
            if abs(r) >= min_corr and p <= alpha:
                results.append({"cause": c, "effect": e,
                    "score": round(abs(float(r)), 4),
                    "lag": 0, "p_value": round(float(p), 6), "algo": "Pearson"})
    return results
