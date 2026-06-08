"""src/parsers/excel_parser.py — Read any plant variable Excel."""
import os
import pandas as pd
import openpyxl
from src.config import ROLE_MAP

def read_plant_excel(filepath, sheet_name=None, tag_col=2, vartype_col=12,
                     vardef_col=13, unit_col=7, lower_col=8, curr_col=9,
                     target_col=10, upper_col=11, header_row=3):
    wb = openpyxl.load_workbook(filepath, read_only=True, data_only=True)
    if not sheet_name:
        candidates = ["Variable Details","Variables","Tags","Tag List","Sheet1"]
        sheet_name = next((s for s in candidates if s in wb.sheetnames), wb.sheetnames[0])
    ws = wb[sheet_name]
    print(f"  Reading '{sheet_name}' from {os.path.basename(filepath)}")

    def sf(v):
        try: return float(v) if v not in (None,"") and str(v).strip() not in ("None","nan") else None
        except: return None
    def ss(v): return str(v).strip() if v is not None else ""

    tags, desc = [], []
    for idx, row in enumerate(ws.iter_rows(values_only=True), 1):
        if idx <= header_row: continue
        col_c = ss(row[tag_col]) if len(row) > tag_col else ""
        if col_c and len(col_c) > 40 and any(
            kw in col_c.lower() for kw in
            ["plant","compressor","tower","effluent","stage","cracker",
             "located","section","description","routed","quench"]):
            desc.append(col_c); continue
        if not col_c or col_c.lower() in ("none","nan","description","tag","variable"): continue
        vt = ss(row[vartype_col]).lower() if len(row) > vartype_col else ""
        vd = ss(row[vardef_col]).lower()  if len(row) > vardef_col  else ""
        role = next((v for k, v in ROLE_MAP.items() if k in vt), None)
        if not role: role = next((v for k, v in ROLE_MAP.items() if k in vd), "IV")
        tags.append({
            "tag_name":  col_c, "role": role,
            "unit":      ss(row[unit_col])   if len(row) > unit_col   else "",
            "lower":     sf(row[lower_col])  if len(row) > lower_col  else None,
            "current":   sf(row[curr_col])   if len(row) > curr_col   else None,
            "target":    sf(row[target_col]) if len(row) > target_col else None,
            "upper":     sf(row[upper_col])  if len(row) > upper_col  else None,
            "raw_type":  vt, "apc_def": vd.upper() if vd else "",
        })
    df = pd.DataFrame(tags)
    print(f"  Tags: {len(df)} — {dict(df.role.value_counts())}")
    return df, " ".join(desc)
