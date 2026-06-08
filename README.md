# 🏭 Causal Matrix LLM

> **Build causal matrices for any process plant — runs 100% offline using a local LLM**

[![Python](https://img.shields.io/badge/Python-3.10%2B-blue)](https://python.org)
[![Ollama](https://img.shields.io/badge/LLM-Ollama%20%7C%20Mistral--7B-orange)](https://ollama.com)
[![License](https://img.shields.io/badge/License-MIT-green)](LICENSE)
[![No Internet Required](https://img.shields.io/badge/Offline-100%25%20Local-brightgreen)]()

---

## What This Does

Given any process plant's variable file and historian data, this system:

1. **Reads** variable definitions (MV / CV / DV / FF roles) from Excel
2. **Runs** 6 statistical causal algorithms (Pearson, CCF, Granger, Transfer Entropy, MI, PC)
3. **Sends** structured context to a **local LLM** (Mistral-7B, no internet)
4. **LLM reasons** about physical causality using process engineering knowledge
5. **Outputs** a colour-coded Excel causal matrix + propagation paths + domain reasoning

```
Plant Excel (variables)  +  Historian CSV/Excel
           ↓
   Statistical Algorithms (Pearson · CCF · Granger · MI)
           ↓
   Local LLM Reasoning (Mistral-7B via Ollama — offline)
           ↓
   Causal Matrix Excel  +  Propagation Paths  +  Plant Brain JSON
```

---

## Quick Start (5 minutes)

```bash
# 1. Clone the repo
git clone https://github.com/YOUR_USERNAME/causal-matrix-llm.git
cd causal-matrix-llm

# 2. Install Python dependencies
pip install -r requirements.txt

# 3. Install Ollama + pull the model (one-time, ~4 GB)
# Download Ollama from: https://ollama.com
ollama pull mistral

# 4. Run on the included CGC sample data
python run.py \
  --tags      data/samples/CGC_Causal.xlsx \
  --historian data/samples/CGC_Historian.xlsx \
  --plant-id  CGC_01 \
  --plant-name "CGC Compressor Unit" \
  --output    ./output
```

Output files appear in `./output/`:
- `CGC_01_CausalMatrix_LLM_<timestamp>.xlsx` — full causal matrix
- `CGC_01_PlantBrain_<timestamp>.json` — plant brain for downstream models

---

## Supported Plant Types

This system is **plant-agnostic**. It has been tested on:

| Plant Type | Variables | Notes |
|---|---|---|
| Cracked Gas Compressor (CGC) | 9 | Included as sample data |
| Distillation columns | Any | Works with reboiler/reflux/overhead variables |
| Furnace / heater trains | Any | Works with COT, feed flow, firing |
| Compressor trains | Any | Multi-stage with turbine speeds |
| Any continuous process | Any | Provide your own Excel + historian |

---

## Three Propagation Scenarios

The system generates physics-based propagation paths for three key scenarios:

| Scenario | Starting Point | Use Case |
|---|---|---|
| **A — MV Start** | APC setpoints (MVs) | Normal APC operation |
| **B — Speed/Limit Start** | CV hitting upper limit | Constraint activation events |
| **C — Feed Backward** | Downstream back-pressure | Downstream blockage propagation |
| **D — FF Disturbance** | Feed forward variables | Cracker throughput / temperature disturbances |

---

## Repository Structure

```
causal-matrix-llm/
│
├── run.py                      ← Main entry point (start here)
├── requirements.txt            ← Python dependencies
├── README.md                   ← This file
├── LICENSE
│
├── src/
│   ├── algorithms/
│   │   ├── pearson.py          ← Pearson correlation
│   │   ├── ccf.py              ← Cross-correlation (lag detection)
│   │   ├── granger.py          ← Granger causality
│   │   ├── transfer_entropy.py ← Transfer entropy
│   │   ├── mutual_info.py      ← Mutual information
│   │   ├── pc_algorithm.py     ← PC algorithm skeleton
│   │   └── runner.py           ← Algorithm dispatcher
│   │
│   ├── llm/
│   │   ├── context_builder.py  ← Builds structured prompt context
│   │   ├── ollama_client.py    ← Local Ollama LLM interface
│   │   ├── prompts.py          ← System + user prompt templates
│   │   └── merger.py           ← Merges stats + LLM results
│   │
│   ├── parsers/
│   │   ├── excel_parser.py     ← Reads any plant variable Excel
│   │   ├── historian_parser.py ← Reads historian CSV/Excel
│   │   └── pid_parser.py       ← P&ID image parser (LLaVA)
│   │
│   ├── exporters/
│   │   ├── excel_exporter.py   ← Colour-coded Excel output
│   │   ├── json_exporter.py    ← Plant brain JSON
│   │   └── paths_builder.py    ← Propagation path generator
│   │
│   └── config.py               ← All configuration settings
│
├── data/
│   └── samples/
│       ├── CGC_Causal.xlsx     ← Sample: CGC variable definitions
│       └── README.md           ← How to format your own data
│
├── notebooks/
│   ├── 01_explore_data.ipynb       ← Explore your historian data
│   ├── 02_run_algorithms.ipynb     ← Run and compare algorithms
│   ├── 03_llm_reasoning.ipynb      ← Test LLM causal reasoning
│   └── 04_build_plant_brain.ipynb  ← Full pipeline walkthrough
│
├── tests/
│   ├── test_algorithms.py
│   ├── test_parsers.py
│   └── test_llm.py
│
├── scripts/
│   ├── setup.sh                ← One-command setup (Linux/Mac)
│   ├── setup.bat               ← One-command setup (Windows)
│   ├── generate_finetune_data.py ← Generate LLM training data
│   └── finetune_llm.py         ← Fine-tune Mistral on plant data
│
└── docs/
    ├── VARIABLE_FORMAT.md      ← How to format your variable Excel
    ├── ALGORITHMS.md           ← Algorithm explanations
    ├── LLM_REASONING.md        ← How LLM reasoning works
    ├── FINE_TUNING.md          ← How to fine-tune the LLM
    └── ADDING_PLANT_TYPES.md   ← How to add new plant templates
```

---

## Variable Excel Format

Your variable Excel needs these columns (column positions configurable):

```
tag_name | units | lower_limit | current_value | ss_target | upper_limit | variable_type | variable_definition
```

`variable_type` values:
- `Independent` or `MV` → Manipulated Variable
- `Dependent` or `CV` → Controlled Variable
- `Feed Forward` or `FF` → Feedforward disturbance
- `Feed Backward` → Variable driven by downstream conditions

See `docs/VARIABLE_FORMAT.md` for full details and examples.

---

## Historian Data Format

```csv
Timestamp,TAG1,TAG2,TAG3,...
2024-01-01 00:00,850.2,195.3,42.1,...
2024-01-01 00:01,851.1,196.0,42.3,...
```

- First column: Timestamp (any parseable format)
- Remaining columns: one per tag (header = exact tag name matching variable Excel)
- Format: CSV or Excel

---

## LLM Models Supported

| Model | Command | RAM | Best For |
|---|---|---|---|
| Mistral 7B | `ollama pull mistral` | 8 GB | Default — good for process plants |
| LLaMA 3 8B | `ollama pull llama3` | 8 GB | Alternative general reasoner |
| Mixtral 8x7B | `ollama pull mixtral` | 24 GB | Best quality, slower |
| LLaVA (vision) | `ollama pull llava` | 8 GB | For reading P&ID images |

---

## Output Files

### Excel (4 sheets)
1. **Propagation Paths** — Root Cause → Path → Final KPI, colour-coded by type and confidence
2. **Causal Matrix** — Full pivot grid of all tag pairs with LLM confidence scores
3. **LLM Assessment** — Each link with statistical evidence, LLM verdict, mechanism, domain reasoning
4. **Tag Registry** — All variables with roles and operating limits

### JSON (Plant Brain)
```json
{
  "plant_id": "CGC_01",
  "plant_name": "CGC Compressor Unit",
  "tag_registry": [...],
  "causal_matrix": [...],
  "propagation_paths": [...],
  "llm_used": "mistral"
}
```

---

## How Confidence Is Calculated

```
Weighted Score = Σ(algorithm_weight × 1_if_confirmed) / Σ(all_weights)

Algorithm       Weight   What It Detects
─────────────── ──────   ────────────────────────────────────────
Pearson         1.0      Linear correlation
CCF             1.0      Best-lag time-shifted correlation
Granger         1.5  ★   Predictive causality (gold standard)
Mutual Info     1.0      Nonlinear dependencies
Transfer Ent.   1.5  ★   Directed information flow
LLM Reasoning   2.0  ★★  Physical causality validation

VERY HIGH ≥ 0.80 — confirmed by multiple high-weight algorithms + LLM
HIGH      ≥ 0.60 — confirmed by most algorithms
MEDIUM    ≥ 0.40 — partial confirmation
LOW       < 0.40 — weak evidence
ARTIFACT         — LLM flagged as control loop artifact
```

---

## Fine-Tuning the LLM

After running the system on several plants, generate training data and fine-tune:

```bash
# Generate training examples from your results
python scripts/generate_finetune_data.py --output training_data.json

# Fine-tune with Unsloth (fastest, free)
pip install unsloth
python scripts/finetune_llm.py --data training_data.json --model mistral

# Or create a custom Ollama model
ollama create causal-plant-llm -f scripts/Modelfile

# Use your fine-tuned model
python run.py --llm-model causal-plant-llm ...
```

---

## Privacy

- ✅ All data stays on your machine
- ✅ No API calls to OpenAI, Anthropic, or any external service
- ✅ No internet required after initial model download
- ✅ Historian data never leaves your computer

---

## Contributing

1. Fork the repository
2. Create a feature branch: `git checkout -b feature/new-algorithm`
3. Add tests in `tests/`
4. Submit a pull request

See `docs/ADDING_PLANT_TYPES.md` to add templates for new plant types.

---

## License

MIT License — free for commercial and personal use. See [LICENSE](LICENSE).

---

## Citation

If you use this in research or publications:
```
Causal Matrix LLM — Physics-driven causal analysis for process plants
https://github.com/YOUR_USERNAME/causal-matrix-llm
```
