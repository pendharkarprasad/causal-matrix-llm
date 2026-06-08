"""src/llm/context_builder.py — Build structured context for the LLM."""
import json

def build_context(tag_df, stats_results, plant_name, plant_description):
    tag_info = {
        row["tag_name"]: {
            "role": row["role"],
            "unit": row.get("unit", ""),
            "range": f"{row.get('lower','')} - {row.get('upper','')} {row.get('unit','')}",
        }
        for _, row in tag_df.iterrows()
    }
    # Send HIGH + MEDIUM links only, sorted by score, top 50
    links = sorted(
        [v for v in stats_results.values() if v["confidence_stat"] in ("HIGH","MEDIUM")],
        key=lambda x: x["avg_score"], reverse=True
    )[:50]

    evidence = [
        {
            "cause":            lnk["cause"],
            "cause_role":       tag_info.get(lnk["cause"], {}).get("role", "?"),
            "effect":           lnk["effect"],
            "effect_role":      tag_info.get(lnk["effect"], {}).get("role", "?"),
            "algorithms_agreed":lnk["algos"],
            "avg_score":        lnk["avg_score"],
            "avg_lag":          lnk["avg_lag"],
            "stat_confidence":  lnk["confidence_stat"],
        }
        for lnk in links
    ]
    return {
        "plant_name":        plant_name,
        "plant_description": plant_description,
        "variable_registry": tag_info,
        "statistical_evidence": evidence,
    }
