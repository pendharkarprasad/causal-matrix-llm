"""Mutual Information algorithm."""
from sklearn.feature_selection import mutual_info_regression
MIN_N = 30

def run_mutual_info(historian, tags, k=5, min_mi=0.05):
    results = []
    for e in tags:
        causes = [c for c in tags if c != e and c in historian.columns and e in historian.columns]
        sub = historian[causes + [e]].dropna()
        if len(sub) < MIN_N: continue
        try:
            scores = mutual_info_regression(sub[causes].values, sub[e].values,
                                            n_neighbors=k, random_state=42)
        except: continue
        for i, c in enumerate(causes):
            mi = float(scores[i])
            if mi >= min_mi:
                results.append({"cause": c, "effect": e,
                    "score": round(mi, 4), "lag": 0, "p_value": None, "algo": "MI"})
    return results
