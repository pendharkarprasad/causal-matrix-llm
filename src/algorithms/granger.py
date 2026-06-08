"""Granger causality test."""
import numpy as np
from scipy import stats
MIN_N = 30

def run_granger(historian, tags, max_lag=5, alpha=0.05):
    results = []
    for c in tags:
        for e in tags:
            if c == e: continue
            s = historian[[c, e]].dropna()
            if len(s) < MIN_N + max_lag * 2: continue
            x = s[c].values; y = s[e].values
            best_p, best_lag = 1.0, 1
            for lag in range(1, max_lag + 1):
                n = len(y) - lag
                if n < MIN_N: break
                Y  = y[lag:]
                Yl = np.column_stack([y[lag-i-1:len(y)-i-1] for i in range(lag)])
                Xl = np.column_stack([x[lag-i-1:len(x)-i-1] for i in range(lag)])
                Ar = np.column_stack([np.ones(n), Yl])
                Au = np.column_stack([np.ones(n), Yl, Xl])
                try:
                    br,*_ = np.linalg.lstsq(Ar, Y, rcond=None)
                    bu,*_ = np.linalg.lstsq(Au, Y, rcond=None)
                    rr = float(((Y - Ar@br)**2).sum())
                    ru = float(((Y - Au@bu)**2).sum())
                    df2 = n - 2*lag - 1
                    if df2 > 0 and ru > 0:
                        F = ((rr - ru) / lag) / (ru / df2)
                        p = float(stats.f.sf(F, lag, df2))
                        if p < best_p: best_p, best_lag = p, lag
                except: continue
            if best_p <= alpha:
                results.append({"cause": c, "effect": e,
                    "score": round(1 - best_p, 4),
                    "lag": best_lag, "p_value": round(best_p, 6), "algo": "Granger"})
    return results
