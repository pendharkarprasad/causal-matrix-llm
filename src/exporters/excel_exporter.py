"""src/exporters/excel_exporter.py — Colour-coded Excel export."""
import pandas as pd
from datetime import datetime
from openpyxl import Workbook
from openpyxl.styles import PatternFill, Font, Alignment, Border, Side
from openpyxl.utils import get_column_letter

def _fill(h): return PatternFill("solid", fgColor=h)
def _bdr():
    s=Side(style="thin",color="BFBFBF"); return Border(left=s,right=s,top=s,bottom=s)
def _sc(cell,bg=None,fc="000000",bold=False,sz=10,ha="left",wrap=True):
    if bg: cell.fill=bg
    cell.font=Font(color=fc,bold=bold,size=sz,name="Calibri")
    cell.alignment=Alignment(horizontal=ha,vertical="center",wrap_text=wrap)
    cell.border=_bdr()
def _cw(ws,ci,w): ws.column_dimensions[get_column_letter(ci)].width=w

F={
    "hdr":_fill("1F4E79"),"hdr2":_fill("2E75B6"),
    "vhi":_fill("375623"),"hi":_fill("C6EFCE"),"med":_fill("FFEB9C"),
    "lo":_fill("FFC7CE"),"art":_fill("D9D9D9"),"grey":_fill("F5F5F5"),
    "iv":_fill("DAEEF3"),"dv":_fill("E2EFDA"),"fb":_fill("FCE4D6"),
}
CONF_F={"VERY HIGH":(F["vhi"],"FFFFFF",True),"HIGH":(F["hi"],"375623",True),
         "MEDIUM":(F["med"],"7F6000",False),"LOW":(F["lo"],"9C0006",False),
         "ARTIFACT":(F["art"],"666666",False)}
TYPE_F={"X→X":(_fill("FFF2CC"),"7F6000"),"X→Y":(_fill("C6EFCE"),"375623"),
         "X→X→Y":(_fill("DAEEF3"),"1F4E79"),"X→Y→Y":(_fill("E2D9F3"),"4B0082"),
         "X→X→Y→Y":(_fill("FCE4D6"),"833C00"),"Y→Y":(_fill("F2DCDB"),"9C0006")}

def export_excel(prop_df, causal_df, tag_df, cfg, output_path):
    wb = Workbook()
    sub = (f"Generated: {datetime.now():%d-%b-%Y %H:%M}  |  {cfg.plant_id}  |  "
           f"LLM: {cfg.llm_model if not cfg.skip_llm else 'stats only'}")

    def wtitle(ws,title,s,nc):
        ws.merge_cells(f"A1:{get_column_letter(nc)}1"); t=ws["A1"]; t.value=title
        _sc(t,bg=F["hdr"],fc="FFFFFF",bold=True,sz=13,ha="left"); ws.row_dimensions[1].height=28
        ws.merge_cells(f"A2:{get_column_letter(nc)}2"); s2=ws["A2"]; s2.value=s
        _sc(s2,bg=F["hdr2"],fc="FFFFFF",sz=9,ha="left"); ws.row_dimensions[2].height=14
    def whdr(ws,hdrs,row=3,widths=None):
        for ci,h in enumerate(hdrs,1):
            cell=ws.cell(row,ci,h); _sc(cell,bg=F["hdr2"],fc="FFFFFF",bold=True,sz=11,ha="center")
            ws.row_dimensions[row].height=22
            if widths: _cw(ws,ci,widths[ci-1])

    # Sheet 1: Propagation Paths
    ws1=wb.active; ws1.title="Propagation Paths"; ws1.sheet_view.showGridLines=False
    cols1=["Relation Type","Root Cause","Root Role","Final KPI","KPI Role",
           "Propagation Path","Hops","Strength","Avg Score","Cum. Lag","Confidence",
           "Algorithms","Domain Reasoning"]
    w1=[14,28,10,28,10,60,7,12,10,10,12,28,80]
    wtitle(ws1,f"{cfg.plant_name} — Causal Propagation Paths",
           sub+f"  |  Paths:{len(prop_df)}",len(cols1))
    whdr(ws1,cols1,widths=w1)
    prev_type=prev_root=None
    for ri,row in prop_df.iterrows():
        er=ri+4; ws1.row_dimensions[er].height=80
        rtype=row.get("Relation Type",""); tf=TYPE_F.get(rtype,(F["grey"],"000000"))
        for ci,col in enumerate(cols1,1):
            val=row.get(col,""); cell=ws1.cell(er,ci,val)
            bg,fc,bold=None,"000000",False
            if col=="Relation Type":
                bg,fc,bold=tf[0],tf[1],True
                if val==prev_type: cell.value=""
            elif col=="Root Cause":
                bg,fc,bold=F["iv"],"1F4E79",True
                if str(val)==str(prev_root) and rtype==prev_type: cell.value=""
            elif col=="Final KPI":    bg,fc,bold=_fill("E2D9F3"),"4B0082",True
            elif col=="Propagation Path": bg=_fill("EBF3FB"); fc="1F4E79"
            elif col=="Strength":
                bg=(_fill("C6EFCE") if val=="Strong" else _fill("FFEB9C") if val=="Moderate" else _fill("FFC7CE"))
            elif col=="Confidence":
                meta=CONF_F.get(str(val),(F["grey"],"000000",False)); bg,fc,bold=meta
            elif col in ("Avg Score","Cum. Lag","Hops"): bg=F["grey"]; fc="1F4E79"
            elif col=="Domain Reasoning": bg=_fill("F0F7FF"); fc="1F4E79"
            _sc(cell,bg=bg,fc=fc,bold=bold,sz=9,ha="left" if ci in (2,4,6,12,13) else "center")
        prev_type=rtype; prev_root=row.get("Root Cause")
    ws1.freeze_panes="A4"

    # Sheet 2: Causal Matrix
    ws2=wb.create_sheet("Causal Matrix"); ws2.sheet_view.showGridLines=False
    all_tags=sorted(set(causal_df.cause)|set(causal_df.effect))
    lookup={(r.cause,r.effect):r for _,r in causal_df.iterrows()}
    role_map=dict(zip(tag_df.tag_name,tag_df.role))
    wtitle(ws2,f"{cfg.plant_name} — Causal Matrix",sub+f"  |  Links:{len(causal_df)}",len(all_tags)+1)
    corner=ws2.cell(3,1,"Cause↓\\Effect→"); _sc(corner,bg=F["hdr2"],fc="FFFFFF",bold=True,sz=9)
    _cw(ws2,1,34); ws2.row_dimensions[3].height=42
    for ci,tag in enumerate(all_tags,2):
        r=role_map.get(tag,"IV"); bg=F["iv"] if r in ("IV","MV","FF") else F["dv"]
        cell=ws2.cell(3,ci,tag)
        _sc(cell,bg=bg,fc="1F4E79" if r in ("IV","MV","FF") else "375623",bold=True,sz=9)
        _cw(ws2,ci,15)
    for ri2,cause in enumerate(all_tags,4):
        cr=role_map.get(cause,"IV"); bg=F["iv"] if cr in ("IV","MV","FF") else F["dv"]
        _sc(ws2.cell(ri2,1,cause),bg=bg,fc="1F4E79" if cr in ("IV","MV","FF") else "375623",bold=True,sz=9,ha="left")
        ws2.row_dimensions[ri2].height=34
        for ci,effect in enumerate(all_tags,2):
            if cause==effect: ws2.cell(ri2,ci,"─").fill=F["grey"]; continue
            rel=lookup.get((cause,effect)); cell=ws2.cell(ri2,ci)
            if rel is not None:
                meta=CONF_F.get(str(rel.final_confidence),(F["grey"],"000000",False))
                mark="✓" if rel.llm_is_causal else ("✗" if rel.llm_is_causal is False else "?")
                cell.value=f"{rel.avg_score:.3f}\n{mark}{rel.final_confidence[:2]}"
                _sc(cell,bg=meta[0],fc=meta[1],bold=meta[2],sz=8)
            else:
                cell.value="—"; _sc(cell,bg=F["grey"],fc="BFBFBF",sz=9)
    ws2.freeze_panes="B4"

    # Sheet 3: Tag Registry
    ws3=wb.create_sheet("Tag Registry"); ws3.sheet_view.showGridLines=False
    hdrs3=["Tag Name","Role","Unit","Lower","Current","Target","Upper","APC Def"]
    widths3=[42,10,12,10,14,12,10,10]
    wtitle(ws3,f"{cfg.plant_name} — Tag Registry",sub,len(hdrs3))
    whdr(ws3,hdrs3,widths=widths3)
    for ri4,row in enumerate(tag_df.to_dict("records"),4):
        vals=[row.get("tag_name"),row.get("role"),row.get("unit"),
              row.get("lower"),row.get("current"),row.get("target"),row.get("upper"),row.get("apc_def","")]
        for ci,v in enumerate(vals,1):
            cell=ws3.cell(ri4,ci,v)
            role=row.get("role","")
            bg=(F["iv"] if role in ("IV","MV","FF") else F["dv"]) if ci<=2 else (F["grey"] if ri4%2==0 else None)
            _sc(cell,bg=bg,fc="000000",bold=(ci==1),sz=10,ha="left" if ci in (1,3) else "center")
        ws3.row_dimensions[ri4].height=20

    wb.save(output_path)
    print(f"  Excel → {output_path}")
