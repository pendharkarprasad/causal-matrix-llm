"""Transfer Entropy algorithm — directional information flow."""
import numpy as np
from collections import Counter
MIN_N = 30

def _te(x, y, lag, bins):
    n = len(y) - lag
    if n < MIN_N: return 0.0
    yt = y[lag:]; yt1 = y[:-lag]; xt1 = x[:-lag]
    def dig(v): return np.digitize(v, np.linspace(v.min(), v.max()+1e-9, bins+1)) - 1
    yt_d = dig(yt); yt1_d = dig(yt1); xt1_d = dig(xt1)
    def je(*arrs):
        c = Counter(zip(*arrs)); tot = sum(c.values())
        p = np.array([v/tot for v in c.values()])
        return float(-np.sum(p * np.log2(p + 1e-12)))
    return max(je(yt_d,yt1_d)-je(yt1_d) - (je(yt_d,yt1_d,xt1_d)-je(yt1_d,xt1_d)), 0.0)

def run_transfer_entropy(historian, tags, lag=1, bins=8, min_te=0.005):
    results = []
    for c in tags:
        for e in tags:
            if c == e: continue
            s = historian[[c, e]].dropna()
            if len(s) < MIN_N + lag: continue
            x = s[c].values.astype(float); y = s[e].values.astype(float)
            te_fwd = _te(x, y, lag, bins)
            te_rev = _te(y, x, lag, bins)
            if te_fwd >= min_te and te_fwd > te_rev:
                score = round(te_fwd / (te_fwd + te_rev + 1e-9), 4)
                results.append({"cause": c, "effect": e,
                    "score": score, "lag": lag, "p_value": None, "algo": "TransferEntropy"})
    return results
