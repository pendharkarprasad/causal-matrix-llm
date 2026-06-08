"""src/exporters/json_exporter.py — Export plant brain JSON."""
import json
from datetime import datetime

def export_json(prop_df, causal_df, tag_df, cfg, output_path):
    brain = {
        "plant_id":    cfg.plant_id,
        "plant_name":  cfg.plant_name,
        "generated":   datetime.utcnow().isoformat(),
        "llm_used":    cfg.llm_model if not cfg.skip_llm else None,
        "tag_registry":      tag_df.to_dict("records"),
        "causal_matrix":     causal_df.to_dict("records"),
        "propagation_paths": prop_df.to_dict("records"),
    }
    with open(output_path, "w") as f:
        json.dump(brain, f, indent=2, default=str)
    print(f"  JSON  → {output_path}")
