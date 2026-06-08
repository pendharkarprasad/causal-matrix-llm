"""Cross-Correlation Function (CCF) algorithm — finds best time lag."""
import numpy as np
MIN_N = 30

def _pval(r, n):
    from scipy import stats
    if n <= 2: return 1.0
    t = r * np.sqrt(max(n-2,1) / max(1-r**2, 1e-12))
    return float(2 * stats.t.sf(abs(t), df=max(n-2,1)))

def run_ccf(historian, tags, max_lag=20, min_corr=0.25):
    results = []
    for c in tags:
        for e in tags:
            if c == e: continue
            s = historian[[c, e]].dropna()
            if len(s) < MIN_N + max_lag: continue
            xn = (s[c].values - s[c].mean()) / (s[c].std() + 1e-9)
            yn = (s[e].values - s[e].mean()) / (s[e].std() + 1e-9)
            best_r, best_lag = 0.0, 0
            for lag in range(1, max_lag + 1):
                xi = xn[:-lag]; yi = yn[lag:]
                if len(xi) < MIN_N: break
                r = float(np.corrcoef(xi, yi)[0, 1])
                if abs(r) > abs(best_r): best_r, best_lag = r, lag
            if best_lag > 0 and abs(best_r) >= min_corr:
                p = _pval(best_r, len(xn) - best_lag)
                if p < 0.05:
                    results.append({"cause": c, "effect": e,
                        "score": round(abs(best_r), 4),
                        "lag": best_lag, "p_value": round(p, 6), "algo": "CCF"})
    return results
