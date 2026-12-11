# Lab Tracker – özel Excel aktarımı
# Gereksinimler: pip install openpyxl requests
# Kullanım (PowerShell):
# $env:SUPABASE_URL="https://PROJE.supabase.co"
# $env:SUPABASE_SERVICE_ROLE_KEY="GIZLI_ANAHTAR"
# python import_excel.py "PrograMill_Guncel.xlsx"
# Anahtarı GitHub'a veya tarayıcı koduna koymayın.

import os, sys, json
from pathlib import Path
import requests
from openpyxl import load_workbook

COLUMNS = ["patient_name","doctor_clinic","unit_count","milling_date","posted_date","material","shade","block_id","job_id","block_name","needs_review"]
def value(v):
    if v is None: return None
    if hasattr(v,"isoformat"): return v.isoformat()
    return str(v).strip()
def main():
    if len(sys.argv)!=2: raise SystemExit("Kullanım: python import_excel.py PrograMill_Guncel.xlsx")
    url=os.environ.get("SUPABASE_URL","").rstrip("/")
    key=os.environ.get("SUPABASE_SERVICE_ROLE_KEY","")
    if not url.startswith("https://") or not key: raise SystemExit("SUPABASE_URL ve SUPABASE_SERVICE_ROLE_KEY ortam değişkenleri gerekli.")
    book=load_workbook(Path(sys.argv[1]),read_only=True,data_only=True)
    sheet=book["Tek tek işler"]
    headers=next(sheet.values)
    names={str(v).strip():i for i,v in enumerate(headers) if v is not None}
    required=["Hasta adı / kodu","Hekim / Klinik","Üye sayısı","Materyal","Renk","Blok ID","İş no"]
    if any(x not in names for x in required): raise SystemExit("Beklenen Excel sütunları bulunamadı.")
    rows=[]; skipped=0; duplicates=set()
    for raw in list(sheet.values)[1:]:
        def get(k): return raw[names[k]] if k in names else None
        block=value(get("Blok ID"));job=value(get("İş no"))
        if not block or not job: skipped+=1;continue
        unique=(block,job)
        if unique in duplicates: skipped+=1;continue
        duplicates.add(unique)
        try: count=int(get("Üye sayısı"))
        except (ValueError,TypeError): skipped+=1;continue
        if count<1: skipped+=1;continue
        record=dict(patient_name=value(get("Hasta adı / kodu")) or "-",
          doctor_clinic=value(get("Hekim / Klinik")) or "-",
          unit_count=count,
          milling_date=value(get("Kazınma tarihi")),
          posted_date=value(get("Üretime gönderilme tarihi")),
          material=value(get("Materyal")) or "-",
          shade=value(get("Renk")) or "-",
          block_id=block,job_id=job,
          block_name=None,
          needs_review=False)
        rows.append(record)
    print(f"Excel: {len(rows)} benzersiz iş, {skipped} atlanan/tekrar. ÖN İZLEME.")
    print("İlk 3 kayıt (kişisel verileri terminalde göstermemek için):",json.dumps([{"block_id":r["block_id"],"job_id":r["job_id"]} for r in rows[:3]]))
    if os.environ.get("LAB_IMPORT_CONFIRM")!="YES":
        print("Veriler GÖNDERİLMEDİ. Kontrol sonrası $env:LAB_IMPORT_CONFIRM='YES' ayarlayıp tekrar çalıştırın.")
        return
    headers_http={"apikey":key,"Authorization":"Bearer "+key,"Content-Type":"application/json","Prefer":"resolution=merge-duplicates,return=minimal"}
    for i in range(0,len(rows),100):
        response=requests.post(url+"/rest/v1/lab_records?on_conflict=block_id,job_id",headers=headers_http,json=rows[i:i+100],timeout=40)
        response.raise_for_status()
        print(f"Aktarıldı: {min(i+100,len(rows))}/{len(rows)}")
    print("Aktarım tamamlandı. Not: Bu işlem tek başına siteye okuma izni vermez.")
if __name__=="__main__": main()
