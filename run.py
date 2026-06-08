"""
run.py — Main entry point for Causal Matrix LLM

Usage:
  python run.py --tags data/samples/CGC_Causal.xlsx \
                --historian data/samples/CGC_Historian.xlsx \
                --plant-id CGC_01 \
                --plant-name "CGC Compressor Unit"
"""
import argparse
import sys
import os

sys.path.insert(0, os.path.dirname(__file__))

from src.parsers.excel_parser     import read_plant_excel
from src.parsers.historian_parser import read_historian
from src.algorithms.runner        import run_all_algorithms
from src.llm.context_builder      import build_context
from src.llm.ollama_client        import ask_llm
from src.llm.merger               import merge_results
from src.exporters.paths_builder  import build_propagation_paths
from src.exporters.excel_exporter import export_excel
from src.exporters.json_exporter  import export_json
from src.config                   import Config


def main():
    ap = argparse.ArgumentParser(
        description="Causal Matrix LLM — physics-driven causal analysis for any process plant"
    )
    ap.add_argument("--tags",        required=True,  help="Plant variable Excel file")
    ap.add_argument("--historian",   required=True,  help="Historian time-series CSV/Excel")
    ap.add_argument("--plant-id",    default="PLANT_01", help="Short plant identifier")
    ap.add_argument("--plant-name",  default="My Plant", help="Full plant name")
    ap.add_argument("--description", default="",    help="Plant process description")
    ap.add_argument("--output",      default="./output", help="Output directory")
    ap.add_argument("--llm-model",   default="mistral",  help="Ollama model name")
    ap.add_argument("--skip-llm",    action="store_true", help="Run statistics only")
    ap.add_argument("--max-hops",    default=4, type=int, help="Max propagation path length")
    ap.add_argument("--min-corr",    default=0.25, type=float, help="Min correlation threshold")
    # Column layout (for non-standard Excel files)
    ap.add_argument("--tag-col",     default=2,  type=int, help="Tag name column index (0=A)")
    ap.add_argument("--vartype-col", default=12, type=int, help="Variable type column index")
    ap.add_argument("--vardef-col",  default=13, type=int, help="Variable definition column index")
    ap.add_argument("--unit-col",    default=7,  type=int, help="Units column index")
    ap.add_argument("--lower-col",   default=8,  type=int, help="Lower limit column index")
    ap.add_argument("--curr-col",    default=9,  type=int, help="Current value column index")
    ap.add_argument("--target-col",  default=10, type=int, help="SS target column index")
    ap.add_argument("--upper-col",   default=11, type=int, help="Upper limit column index")
    ap.add_argument("--header-row",  default=3,  type=int, help="Header row number (1-indexed)")
    args = ap.parse_args()

    cfg = Config(
        plant_id=args.plant_id,
        plant_name=args.plant_name,
        description=args.description,
        output_dir=args.output,
        llm_model=args.llm_model,
        skip_llm=args.skip_llm,
        max_hops=args.max_hops,
        min_corr=args.min_corr,
    )

    os.makedirs(cfg.output_dir, exist_ok=True)

    from datetime import datetime
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    print("\n" + "═"*65)
    print(f"  CAUSAL MATRIX LLM")
    print(f"  Plant : {cfg.plant_name} ({cfg.plant_id})")
    print(f"  LLM   : {cfg.llm_model} via Ollama (offline)")
    print("═"*65)

    # Step 1: Parse inputs
    print("\n[1/6] Reading plant variable file...")
    tag_df, auto_desc = read_plant_excel(
        args.tags,
        tag_col=args.tag_col, vartype_col=args.vartype_col,
        vardef_col=args.vardef_col, unit_col=args.unit_col,
        lower_col=args.lower_col, curr_col=args.curr_col,
        target_col=args.target_col, upper_col=args.upper_col,
        header_row=args.header_row,
    )
    if not cfg.description:
        cfg.description = auto_desc

    print("\n[2/6] Reading historian data...")
    historian = read_historian(args.historian)

    # Step 3: Statistical algorithms
    print("\n[3/6] Running statistical algorithms...")
    stats_results = run_all_algorithms(historian, list(tag_df.tag_name), min_corr=cfg.min_corr)

    # Step 4: LLM reasoning
    llm_results = {}
    if not cfg.skip_llm:
        print("\n[4/6] Asking local LLM for causal reasoning...")
        context = build_context(tag_df, stats_results, cfg.plant_name, cfg.description)
        llm_results = ask_llm(context, model=cfg.llm_model)
    else:
        print("\n[4/6] Skipping LLM (--skip-llm flag set)")

    # Step 5: Merge + build paths
    print("\n[5/6] Merging results and building propagation paths...")
    causal_df = merge_results(stats_results, llm_results, tag_df)
    prop_df   = build_propagation_paths(causal_df, tag_df, max_hops=cfg.max_hops)

    # Step 6: Export
    print("\n[6/6] Exporting outputs...")
    excel_path = os.path.join(cfg.output_dir, f"{cfg.plant_id}_CausalMatrix_{ts}.xlsx")
    json_path  = os.path.join(cfg.output_dir, f"{cfg.plant_id}_PlantBrain_{ts}.json")

    export_excel(prop_df, causal_df, tag_df, cfg, excel_path)
    export_json(prop_df, causal_df, tag_df, cfg, json_path)

    print("\n" + "═"*65)
    print("  COMPLETE")
    print(f"  Excel : {excel_path}")
    print(f"  JSON  : {json_path}")
    print("═"*65)


if __name__ == "__main__":
    main()
