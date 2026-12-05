"""
04_web_data.py — เตรียม JSON ขนาดเล็กสำหรับเว็บแดชบอร์ด (index.html)
แนวคิดประสิทธิภาพ: ส่ง cube ที่รวมยอดไว้แล้ว (เดือน × สาขา × ช่องทาง × หมวด × กลุ่มลูกค้า) แทน 72k แถว
ทำให้ไฟล์เล็ก และกรองฝั่งเบราว์เซอร์ได้ทันที
รัน: python src/04_web_data.py
"""
import json
from datetime import datetime
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT, WEB = ROOT / "outputs", ROOT / "data"
WEB.mkdir(exist_ok=True)
t = pd.read_csv(OUT / "clean/fact_sales.csv", parse_dates=["order_date", "month"], dtype={"customer_id": str})
t = t[t.in_scope].copy()
st = pd.read_csv(OUT / "clean/dim_store.csv")

months = sorted(t.month.dt.strftime("%Y-%m").unique())
stores = st.sort_values("store_id")[["store_id", "store_name", "region", "province", "store_type", "area_sqm"]]
stores = pd.concat([stores, pd.DataFrame([dict(store_id="UNKNOWN", store_name="ไม่ทราบสาขา", region="ไม่ทราบ", province="-", store_type="-", area_sqm=0)])])
chans = ["หน้าร้าน", "Online", "LINE"]
cats = sorted(t.category.unique())
segs = ["Platinum", "Gold", "Silver", "ลูกค้าทั่วไป", "ไม่พบในทะเบียน"]
idx = lambda vals: {v: i for i, v in enumerate(vals)}
mi, si, ci, ki, gi = idx(months), idx(list(stores.store_id)), idx(chans), idx(cats), idx(segs)
t["m"] = t.month.dt.strftime("%Y-%m").map(mi); t["s"] = t.store_id.map(si); t["c"] = t.channel.map(ci)
t["k"] = t.category.map(ki); t["g"] = t.customer_segment.map(gi)
assert t[["m", "s", "c", "k", "g"]].notna().all().all()

r2 = lambda x: round(float(x), 2)
cube = t.groupby(["m", "s", "c", "k", "g"]).agg(net=("net_sales", "sum"), gross=("gross_sales", "sum"), disc=("discount_amt", "sum"),
                                                 cogs=("cogs", "sum"), units=("quantity", "sum"), orders=("order_id", "nunique"),
                                                 ret=("net_sales", lambda x: x[x < 0].sum())).reset_index()
ocube = t.groupby(["m", "s", "c", "g"]).agg(orders=("order_id", "nunique"), net=("net_sales", "sum"), units=("quantity", "sum")).reset_index()
pack = lambda df, cols: [[int(r[c]) if c in "msckg" or c in ("units", "orders") else r2(r[c]) for c in cols] for _, r in df.iterrows()]
CC = ["m", "s", "c", "k", "g", "net", "gross", "disc", "cogs", "units", "orders", "ret"]
OC = ["m", "s", "c", "g", "orders", "net", "units"]
dump = lambda name, obj: (WEB / name).write_text(json.dumps(obj, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
dump("cube.json", {"cols": CC, "rows": pack(cube, CC)})
dump("ocube.json", {"cols": OC, "rows": pack(ocube, OC)})

F = json.loads((OUT / "marts/facts.json").read_text(encoding="utf-8"))
recs = lambda p: json.loads(pd.read_csv(p, encoding="utf-8-sig").to_json(orient="records", force_ascii=False))
meta = {
    "title": "สยามมาร์ท รีเทล · แดชบอร์ดวิเคราะห์ยอดขาย 2567–2568",
    "data_from": "2024-01-01", "data_to": "2025-12-31", "data_as_of": "ข้อมูลถึง 31 ธ.ค. 2568 23:59",
    "version": "v1.0 · สร้าง " + datetime.now().strftime("%Y-%m-%d %H:%M"),
    "source": "ชุดซ้อม สยามมาร์ท (ข้อมูลสุ่มใบเสร็จ) หลังทำความสะอาดด้วย src/01_clean.py · 71,885 รายการ",
    "note": "ข้อมูลเป็นตัวอย่างสุ่มจากใบเสร็จ ยอดเงินต่ำกว่าร้านจริง ใช้ดูแนวโน้มและสัดส่วน",
    "months": months, "stores": json.loads(stores.to_json(orient="records", force_ascii=False)),
    "channels": chans, "categories": cats, "segments": segs, "facts": F,
    "control": {"net_2024": 7146457.10, "net_2025": 7123225.50, "gp_2024": 1998855.51, "gp_2025": 1744934.16},
}
dump("meta.json", meta)
dump("quality.json", {
    "fk": recs(OUT / "quality/fk_check.csv"), "dups": recs(OUT / "quality/duplicates_before_after.csv"),
    "key_missing": recs(OUT / "quality/key_missing.csv"), "outliers": recs(OUT / "quality/outliers_before_after.csv"),
    "reconciliation": recs(OUT / "quality/reconciliation.csv"), "log": recs(OUT / "cleaning_log.csv"),
    "stats": recs(OUT / "eda/summary_stats.csv"), "shape": recs(OUT / "quality/shape.csv"),
    "alerts": recs(OUT / "marts/store_alerts.csv"),
})
dump("dictionary.json", recs(ROOT / "docs/data_dictionary.csv"))
sizes = {p.name: f"{p.stat().st_size/1024:.0f} KB" for p in WEB.glob("*.json")}
print("web data:", sizes, "| cube rows", len(cube))
