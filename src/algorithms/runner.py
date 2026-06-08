"""src/algorithms/runner.py — Run all statistical algorithms and aggregate results."""
import time
import numpy as np
from collections import defaultdict
from .pearson         import run_pearson
from .ccf             import run_ccf
from .granger         import run_granger
from .transfer_entropy import run_transfer_entropy
from .mutual_info     import run_mutual_info

ALGO_WEIGHTS = {
    "Pearson": 1.0, "CCF": 1.0, "Granger": 1.5,
    "MI": 1.0, "TransferEntropy": 1.5,
}

def run_all_algorithms(historian, tags, min_corr=0.25):
    """Run all algorithms on all tag pairs. Return aggregated evidence dict."""
    avail = [t for t in tags if t in historian.columns]
    total_weight = sum(ALGO_WEIGHTS.values())
    print(f"  Running on {len(avail)} tags ({len(avail)**2} ordered pairs)")

    all_links = []
    for name, fn, kw in [
        ("Pearson",        run_pearson,          {"min_corr": min_corr}),
        ("CCF",            run_ccf,              {"min_corr": min_corr}),
        ("Granger",        run_granger,          {}),
        ("MI",             run_mutual_info,      {}),
        ("TransferEntropy",run_transfer_entropy, {}),
    ]:
        t0  = time.time()
        res = fn(historian, avail, **kw)
        print(f"    {name:18s} → {len(res):3d} links  ({time.time()-t0:.2f}s)")
        all_links.extend(res)

    # Aggregate per (cause, effect) pair
    votes = defaultdict(lambda: {"algos":[], "scores":[], "lags":[], "p_values":[]})
    for lnk in all_links:
        key = (lnk["cause"], lnk["effect"])
        votes[key]["algos"].append(lnk["algo"])
        votes[key]["scores"].append(lnk["score"])
        votes[key]["lags"].append(lnk.get("lag", 0))
        if lnk.get("p_value") is not None:
            votes[key]["p_values"].append(lnk["p_value"])

    results = {}
    for (cause, effect), v in votes.items():
        n = len(v["algos"])
        earned = sum(ALGO_WEIGHTS.get(a, 1.0) for a in v["algos"])
        stat_score = earned / total_weight
        conf = "HIGH" if stat_score >= 0.45 else "MEDIUM" if stat_score >= 0.25 else "LOW"
        results[(cause, effect)] = {
            "cause": cause, "effect": effect,
            "n_algos":    n,
            "algos":      sorted(set(v["algos"])),
            "avg_score":  round(float(np.mean(v["scores"])), 4),
            "avg_lag":    round(float(np.mean(v["lags"])), 2),
            "min_pval":   min(v["p_values"]) if v["p_values"] else None,
            "stat_score": round(stat_score, 4),
            "confidence_stat": conf,
        }

    print(f"  Total: {len(results)} links  "
          f"(HIGH:{sum(1 for v in results.values() if v['confidence_stat']=='HIGH')}, "
          f"MEDIUM:{sum(1 for v in results.values() if v['confidence_stat']=='MEDIUM')}, "
          f"LOW:{sum(1 for v in results.values() if v['confidence_stat']=='LOW')})")
    return results
