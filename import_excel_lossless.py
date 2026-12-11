"""Lossless Excel importer. Preserves every column and row in JSONB, across all worksheets.
Requires: pip install openpyxl requests
Run SQL from sql/lab_excel_rows.sql first.
Set SUPABASE_URL and SUPABASE_SERVICE_ROLE_KEY locally (never commit them).
Default is preview; set LAB_IMPORT_CONFIRM=YES to actually upload.
"""
import os, sys, json
from datetime import date, datetime
from openpyxl import load_workbook
import requests

def encode(v):
    if isinstance(v,(datetime,date)): return v.isoformat()
    if isinstance(v,(str,int,float,bool)) or v is None: return v
    return str(v)

def main():
    if len(sys.argv)!=2: raise SystemExit("Usage: python import_excel_lossless.py PrograMill_Guncel.xlsx")
    wb=load_workbook(sys.argv[1],read_only=True,data_only=True)
    all_rows=[]
    for ws in wb.worksheets:
        values=iter(ws.values)
        columns=[str(v) if v is not None else f"Unnamed_{i+1}" for i,v in enumerate(next(values))]
        for row_num,values in enumerate(values,start=2):
            if all(v is None for v in values): continue
            row_data={columns[i]:encode(v) for i,v in enumerate(values)}
            all_rows.append({"sheet_name":ws.title,"row_number":row_num,"row_data":row_data})
    from collections import Counter
    print("Excel sheets:",dict(Counter(r["sheet_name"] for r in all_rows)))
    print("Total rows:",len(all_rows))
    if os.getenv("LAB_IMPORT_CONFIRM")!="YES":
        print("Preview only. No data sent. Set LAB_IMPORT_CONFIRM=YES to upload.")
        return
    url=os.getenv("SUPABASE_URL","").rstrip("/")
    key=os.getenv("SUPABASE_SERVICE_ROLE_KEY","")
    if not url.startswith("https://") or not key: raise SystemExit("Missing Supabase URL or service role key")
    headers={"apikey":key,"Authorization":"Bearer "+key,"Content-Type":"application/json","Prefer":"resolution=merge-duplicates,return=minimal"}
    for i in range(0,len(all_rows),100):
        res=requests.post(url+"/rest/v1/lab_excel_rows?on_conflict=sheet_name,row_number",headers=headers,json=all_rows[i:i+100],timeout=40)
        res.raise_for_status()
        print("Uploaded",min(i+100,len(all_rows)),"/",len(all_rows))
    print("Done. Table remains inaccessible to anonymous site visitors.")
if __name__=="__main__":main()
