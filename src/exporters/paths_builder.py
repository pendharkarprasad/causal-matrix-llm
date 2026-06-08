"""src/exporters/paths_builder.py — Build propagation paths from causal graph."""
import numpy as np
import pandas as pd
from collections import defaultdict
from src.config import IV_ROLES

def build_propagation_paths(causal_df, tag_df, max_hops=4):
    role_map = dict(zip(tag_df.tag_name, tag_df.role))
    valid = causal_df[
        (causal_df.physical_validity == "PHYSICALLY VALID") &
        (causal_df.final_confidence != "ARTIFACT")
    ].copy()
    adj = defaultdict(list)
    link_meta = {}
    for _, r in valid.iterrows():
        adj[r.cause].append(r.effect)
        link_meta[(r.cause, r.effect)] = r

    def dfs(node, visited, path):
        if len(path) > 1: yield list(path)
        if len(path)-1 >= max_hops: return
        for nxt in adj.get(node, []):
            if nxt not in visited:
                path.append(nxt); visited.add(nxt)
                yield from dfs(nxt, visited, path)
                path.pop(); visited.discard(nxt)

    def path_type(path):
        roles = ["X" if role_map.get(n,"IV") in IV_ROLES else "Y" for n in path]
        if all(r=="X" for r in roles): return "X→X"
        if all(r=="Y" for r in roles): return "Y→Y"
        xs, ys = roles.count("X"), roles.count("Y")
        if xs>=2 and ys>=2: return "X→X→Y→Y"
        if xs>=2 and ys==1: return "X→X→Y"
        if xs==1 and ys>=2: return "X→Y→Y"
        return "X→Y"

    rows = []; seen = set()
    for start in list(tag_df.tag_name):
        for path in dfs(start, {start}, [start]):
            if len(path) < 2: continue
            key = tuple(path)
            if key in seen: continue
            seen.add(key)
            scores, lags, confs, algos, reasons = [], [], [], [], []
            for i in range(len(path)-1):
                lm = link_meta.get((path[i], path[i+1]))
                if lm is not None:
                    scores.append(lm.avg_score); lags.append(lm.avg_lag)
                    confs.append(lm.final_confidence); algos.append(lm.algorithms)
                    if lm.domain_reasoning:
                        reasons.append(f"Step {i+1}: {lm.domain_reasoning}")
            if not scores: continue
            conf_rank = {"VERY HIGH":5,"HIGH":4,"MEDIUM":3,"LOW":2,"ARTIFACT":0}
            min_conf  = min(confs, key=lambda c: conf_rank.get(c,1))
            avg_sc    = round(float(np.mean(scores)),4)
            rows.append({
                "Relation Type":    path_type(path),
                "Root Cause":       path[0],
                "Root Role":        "IV/MV" if role_map.get(path[0],"IV") in IV_ROLES else "DV/CV",
                "Final KPI":        path[-1],
                "KPI Role":         "IV/MV" if role_map.get(path[-1],"IV") in IV_ROLES else "DV/CV",
                "Propagation Path": " → ".join(path),
                "Hops":             len(path)-1,
                "Strength":         "Strong" if avg_sc>=0.6 else "Moderate" if avg_sc>=0.3 else "Weak",
                "Avg Score":        avg_sc,
                "Cumulative Lag":   round(float(np.sum(lags)),1),
                "Confidence":       min_conf,
                "Algorithms":       " | ".join(sorted(set(a for al in algos for a in al.split(" | ")))),
                "Domain Reasoning": " | ".join(reasons) if reasons else "",
            })

    df = pd.DataFrame(rows)
    if len(df) == 0: return df
    type_order = {"X→X":1,"X→Y":2,"X→X→Y":3,"X→Y→Y":4,"X→X→Y→Y":5,"Y→Y":6}
    df["_ord"] = df["Relation Type"].map(lambda x: type_order.get(x,9))
    df = df.sort_values(["_ord","Root Cause","Final KPI","Hops"]).drop(columns=["_ord"]).reset_index(drop=True)
    print(f"  Propagation paths: {len(df)}")
    return df
