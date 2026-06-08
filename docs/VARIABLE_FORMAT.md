# Variable Excel Format Guide

## Required Columns

Your plant variable Excel must have these columns (exact position is configurable):

| Column | Contents | Example |
|---|---|---|
| Tag name | Exact process tag name | `K1302_5TH_STG_DISCH_PRES` |
| Units | Engineering unit | `KPaG` |
| Lower limit | Min operating value | `3200` |
| Current value | Current operating point | `3735.72` |
| SS Target | Steady-state target | `3736.28` |
| Upper limit | Max operating value | `4000` |
| Variable type | Role classification | `Feed Backward` |
| Variable definition | APC type | `CV` |

## Variable Type Values

| Excel Value | Causal Role | Meaning |
|---|---|---|
| `Independent` or `MV` | MV | APC Manipulated Variable — starting point for causal chains |
| `Dependent` or `CV` | CV | APC Controlled Variable — endpoint of causal chains |
| `Feed Forward` or `FF` | FF | Feedforward disturbance — upstream process variable |
| `Feed Backward` | CV_FB | Driven by downstream backpressure — can start backward chains |
| `Dependent - Limiting variable` | CV_LIM | CV that hits physical limit — special starting point |

## Default Column Positions (0-indexed)

```
Column A (index 0) — usually empty
Column B (index 1) — usually empty  
Column C (index 2) — TAG NAME         ← default --tag-col 2
...
Column H (index 7) — UNITS            ← default --unit-col 7
Column I (index 8) — LOWER LIMIT      ← default --lower-col 8
Column J (index 9) — CURRENT VALUE    ← default --curr-col 9
Column K (index 10)— SS TARGET        ← default --target-col 10
Column L (index 11)— UPPER LIMIT      ← default --upper-col 11
Column M (index 12)— VARIABLE TYPE    ← default --vartype-col 12
Column N (index 13)— VARIABLE DEF     ← default --vardef-col 13
```

## Adapting to Your Excel Layout

If your columns are in different positions, pass them as arguments:

```cmd
python run.py \
  --tags YourPlant.xlsx \
  --tag-col 0 \
  --vartype-col 5 \
  --unit-col 3 \
  --header-row 1
```

## Historian Data Format

```csv
Timestamp,TAG1,TAG2,TAG3
2024-01-01 00:00:00,850.2,195.3,42.1
2024-01-01 00:01:00,851.1,196.0,42.3
```

- Column headers must match tag names exactly
- Timestamp column auto-detected (searches for: Timestamp, DateTime, Date, Time)
- Supports CSV and Excel (.xlsx)
