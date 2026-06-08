"""src/llm/merger.py — Merge statistical + LLM results into final causal matrix."""
import pandas as pd
from src.config import IV_ROLES

def merge_results(stats_results, llm_results, tag_df):
    role_map = dict(zip(tag_df.tag_name, tag_df.role))
    rows = []
    for (cause, effect), stat in stats_results.items():
        llm = llm_results.get((cause, effect), {})
        is_causal = llm.get("is_causal", None)
        llm_conf  = llm.get("confidence", "")
        mechanism = llm.get("mechanism", "")
        direction = llm.get("direction", "")
        reasoning = llm.get("reasoning", "")
        lag_exp   = llm.get("lag_expectation", "")

        c_role = role_map.get(cause, "IV")
        e_role = role_map.get(effect, "DV")

        # Final confidence
        if is_causal is True:
            if stat["confidence_stat"] == "HIGH" and llm_conf == "HIGH": final = "VERY HIGH"
            else: final = llm_conf or stat["confidence_stat"]
        elif is_causal is False:
            final = "ARTIFACT"
        else:
            final = stat["confidence_stat"]

        # Physical validity
        if direction in ("control_loop_artifact","spurious_common_cause") or (
                c_role not in IV_ROLES and e_role in IV_ROLES and is_causal is not True):
            phys = "CONTROL LOOP ARTIFACT"
        elif c_role in IV_ROLES or e_role not in IV_ROLES:
            phys = "PHYSICALLY VALID"
        else:
            phys = "REVIEW"

        # Relation type
        if c_role in IV_ROLES and e_role in IV_ROLES:       rel = "X→X"
        elif c_role in IV_ROLES:                             rel = "X→Y"
        elif c_role not in IV_ROLES and e_role not in IV_ROLES: rel = "Y→Y"
        else:                                                rel = "X→Y"

        rows.append({
            "cause": cause, "cause_role": c_role,
            "effect": effect, "effect_role": e_role,
            "relation_type": rel, "physical_validity": phys,
            "n_algos": stat["n_algos"],
            "algorithms": " | ".join(stat["algos"]),
            "avg_score": stat["avg_score"], "avg_lag": stat["avg_lag"],
            "stat_confidence": stat["confidence_stat"],
            "llm_is_causal": is_causal, "llm_confidence": llm_conf,
            "final_confidence": final, "mechanism": mechanism,
            "direction": direction, "domain_reasoning": reasoning,
            "lag_expectation": lag_exp,
            "strength": ("Strong" if stat["avg_score"]>=0.6 else
                         "Moderate" if stat["avg_score"]>=0.3 else "Weak"),
        })
    df = pd.DataFrame(rows)
    df = df.sort_values(["final_confidence","avg_score"], ascending=[True,False])
    print(f"  Final matrix: {len(df)} links  "
          f"(VERY HIGH:{int((df.final_confidence=='VERY HIGH').sum())}, "
          f"HIGH:{int((df.final_confidence=='HIGH').sum())}, "
          f"ARTIFACT:{int((df.final_confidence=='ARTIFACT').sum())})")
    return df
