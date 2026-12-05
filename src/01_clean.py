"""
01_clean.py  —  ทำความสะอาดข้อมูล สยามมาร์ท รีเทล
อ่าน data_raw/ (ไม่แก้ไฟล์ต้นฉบับ) -> เขียน outputs/clean/ + outputs/cleaning_log.csv + reports/quality_report.txt
รัน: python src/01_clean.py
"""
import re
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW, CLEAN, REP = ROOT / "data_raw", ROOT / "outputs/clean", ROOT / "outputs"
CLEAN.mkdir(parents=True, exist_ok=True); REP.mkdir(parents=True, exist_ok=True)

log = []  # (step, table, rule, rows_affected, action, reason, before_example, after_example)
def L(step, table, rule, n, action, reason, before="", after=""):
    log.append(dict(step=step, table=table, issue=rule, rows_affected=int(n), action=action,
                    reason=reason, before_example=str(before), after_example=str(after)))

rd = lambda f: pd.read_csv(RAW / f, dtype=str, keep_default_na=False, encoding="utf-8-sig")
sales, stores, cust = rd("sales_transactions.csv"), rd("stores.csv"), rd("customers.csv")
prod = pd.read_excel(RAW / "products.xlsx", dtype=str, keep_default_na=False)
raw_counts = {n: len(d) for n, d in [("sales", sales), ("stores", stores), ("customers", cust), ("products", prod)]}

def parse_th_date(v):
    """รองรับ YYYY-MM-DD, DD/MM/YYYY (ค.ศ.) และ DD/MM/YYYY (พ.ศ. > 2400 -> ลบ 543)"""
    v = str(v).strip()
    if re.fullmatch(r"\d{4}-\d{2}-\d{2}", v):
        y, m, d = map(int, v.split("-"))
    elif re.fullmatch(r"\d{1,2}/\d{1,2}/\d{4}", v):
        d, m, y = map(int, v.split("/"))
    else:
        return pd.NaT
    if y > 2400: y -= 543
    return pd.Timestamp(y, m, d)

# ------------------------------------------------------------------ PRODUCTS
p = prod.copy()
for c in p.columns: p[c] = p[c].str.strip()
cat_map = {"Beverage": "เครื่องดื่ม", "Snack": "ขนมขบเคี้ยว", "Household": "ของใช้ในบ้าน"}
n = (prod.category != prod.category.str.strip()).sum()
L(1, "products", "category มีช่องว่างท้ายคำ", n, "strip()", "ทำให้หมวดเดียวกันถูกนับแยกเป็น 2 หมวด", "'อาหารสด '", "'อาหารสด'")
n = p.category.isin(cat_map).sum()
L(2, "products", "category เป็นภาษาอังกฤษปนไทย (Beverage/Snack/Household)", n, "map เป็นชื่อไทยตาม sub_category เดียวกัน",
  "หมวดเดียวกันใช้สองภาษา", "Beverage", "เครื่องดื่ม")
p["category"] = p.category.replace(cat_map)
dup = p[p.product_id.duplicated(keep=False)]
L(3, "products", "product_id ซ้ำ (P0102 มี 2 แถว ราคา 60 และ 65)", len(dup) - 1, "เก็บแถวราคา 60 ลบแถว 65",
  "รหัสซ้ำทำให้ join แล้วยอดขาย P0102 นับซ้ำ 2 เท่า; ราคาในใบเสร็จทุกรายการของ P0102 = 60",
  dup[["product_id", "unit_price"]].values.tolist(), "P0102, 60")
p = p[~((p.product_id == "P0102") & (p.unit_price == "65"))]
p["unit_price"] = p.unit_price.astype(float)
p["unit_cost"] = pd.to_numeric(p.unit_cost.replace("", np.nan))
p["cost_ratio"] = p.unit_cost / p.unit_price
miss = p.unit_cost.isna()
ratio_sub = p.groupby("sub_category").cost_ratio.median()
before = p.loc[miss, ["product_id", "unit_cost"]].values.tolist()
p.loc[miss, "unit_cost"] = (p.loc[miss, "unit_price"] * p.loc[miss, "sub_category"].map(ratio_sub)).round(2)
p["cost_imputed"] = miss
L(4, "products", "unit_cost ว่าง", miss.sum(), "เติมด้วย ราคาขาย × median(ต้นทุน/ราคา) ของ sub_category เดียวกัน และติดธง cost_imputed",
  "ถ้าลบจะเสียยอดขายของ 3 สินค้า ถ้าใส่ 0 กำไรจะสูงเกินจริง", before, p.loc[miss, ["product_id", "unit_cost"]].values.tolist())
p = p.drop(columns="cost_ratio")
p["gross_margin_list"] = (1 - p.unit_cost / p.unit_price).round(4)

# ------------------------------------------------------------------ STORES
s = stores.copy()
for c in s.columns: s[c] = s[c].str.strip()
n = (s.province == "Bangkok").sum()
L(5, "stores", "province = 'Bangkok' ปนกับ 'กรุงเทพฯ'", n, "เปลี่ยนเป็น 'กรุงเทพฯ'", "จังหวัดเดียวกันสะกดต่างกัน", "Bangkok", "กรุงเทพฯ")
s.loc[s.province == "Bangkok", "province"] = "กรุงเทพฯ"
n = (s.region == "").sum()
L(6, "stores", "region ว่าง (S023 สุราษฎร์ธานี)", n, "เติม 'ภาคใต้' จากจังหวัด", "สุราษฎร์ธานีอยู่ภาคใต้ สาขาอื่นในภาคใต้ใช้ค่านี้", "''", "ภาคใต้")
s.loc[(s.region == "") & (s.province == "สุราษฎร์ธานี"), "region"] = "ภาคใต้"
s["open_date"] = s.open_date.map(parse_th_date)
L(7, "stores", "open_date เป็น พ.ศ. รูปแบบ วว/ดด/ปปปป", len(s), "แปลงเป็น ค.ศ. (ปี − 543) รูปแบบ ISO", "ให้คำนวณอายุสาขา/เทียบกับวันขายได้",
  stores.open_date.iloc[0], s.open_date.iloc[0].date())
s["area_sqm"] = s.area_sqm.astype(int)

# ------------------------------------------------------------------ CUSTOMERS
c = cust.copy()
for col in c.columns: c[col] = c[col].str.strip()
g_map = {"F": "F", "female": "F", "หญิง": "F", "ญ": "F", "M": "M", "male": "M", "ชาย": "M", "ช": "M", "": "ไม่ระบุ"}
n = (~c.gender.isin(["F", "M"])).sum()
L(8, "customers", "gender 9 แบบ (F/female/หญิง/ญ, M/male/ชาย/ช, ว่าง)", n, "รวมเป็น F / M / ไม่ระบุ", "ค่าเดียวกันหลายรูปแบบ",
  sorted(cust.gender.unique()), ["F", "M", "ไม่ระบุ"])
c["gender"] = c.gender.map(g_map).fillna("ไม่ระบุ")
by = pd.to_numeric(c.birth_year)
be = by > 2400
L(9, "customers", "birth_year เป็น พ.ศ.", be.sum(), "ลบ 543", "ปีเกิด พ.ศ. ปนกับ ค.ศ.", "2523", "1980")
by = by.where(~be, by - 543)
bad = (by < 1920) | (by > 2010)
L(10, "customers", "birth_year ผิดปกติ (0, 1900, 2030)", bad.sum(), "ตั้งเป็นค่าว่าง (ไม่ลบลูกค้า)",
  "อายุเป็นไปไม่ได้ แต่ลูกค้ายังมีธุรกรรมจริง", sorted(pd.to_numeric(cust.birth_year)[bad].unique().tolist()), "NaN")
c["birth_year"] = by.where(~bad).astype("Int64")
c["age_2025"] = (2025 - c.birth_year).astype("Int64")
c["age_group"] = pd.cut(c.age_2025, [0, 24, 34, 44, 54, 200], labels=["<25", "25-34", "35-44", "45-54", "55+"]).astype(str).replace("nan", "ไม่ระบุ")
c["join_date"] = pd.to_datetime(c.join_date)

# ------------------------------------------------------------------ SALES
t = sales.copy()
n0 = len(t)
nd = t.duplicated().sum()
t = t[~t.duplicated()]
L(11, "sales", "แถวซ้ำทั้งแถว (order_id + line_no ซ้ำ)", nd, "ลบแถวซ้ำ เก็บแถวแรก", "การนำเข้าซ้ำ ทำให้ยอดขายสูงเกินจริง", f"{n0:,} แถว", f"{len(t):,} แถว")

# product_id
pid_raw = t.product_id
t["product_id"] = t.product_id.str.strip().str.upper()
n = (pid_raw != t.product_id).sum()
L(12, "sales", "product_id มีช่องว่างหน้า/หลัง หรือเป็นตัวพิมพ์เล็ก", n, "strip() + upper()",
  "รหัสเดียวกัน join ไม่ติด (FK match ดิบ 97.6%)", "' P0054 ', 'p0004'", "'P0054', 'P0004'")

# dates
t["order_date_raw"] = t.order_date
t["order_date"] = t.order_date.map(parse_th_date)
isbe = t.order_date_raw.str.contains("/") & (t.order_date_raw.str[-4:].astype(str).str.isnumeric()) & (t.order_date_raw.str[-4:] > "2400")
isslash = t.order_date_raw.str.contains("/")
L(13, "sales", "order_date รูปแบบ วว/ดด/ปปปป (ค.ศ.)", (isslash & ~isbe).sum(), "parse เป็นวัน/เดือน/ปี (ไม่ใช่ เดือน/วัน)",
  "ถ้าให้โปรแกรมเดาจะสลับวันกับเดือน", "28/12/2024", "2024-12-28")
L(14, "sales", "order_date เป็น พ.ศ.", isbe.sum(), "ลบ 543", "ถ้าไม่แก้จะได้ปี 2567/2568 หลุดออกจากช่วงวิเคราะห์",
  t.loc[isbe, "order_date_raw"].iloc[0], t.loc[isbe, "order_date"].iloc[0].date())
assert t.order_date.notna().all()
t = t.drop(columns="order_date_raw")

# channel
ch_raw = t.channel
ch = t.channel.str.strip().str.lower()
t["channel"] = np.select([ch.isin(["หน้าร้าน", "store"]), ch.isin(["online", "ออนไลน์"]), ch.isin(["line", "line oa"])],
                         ["หน้าร้าน", "Online", "LINE"], "ไม่ทราบ")
L(15, "sales", "channel 10 รูปแบบ", (ch_raw != t.channel).sum(), "รวมเป็น หน้าร้าน / Online / LINE",
  "ช่องทางเดียวกันหลายตัวสะกด", sorted(ch_raw.unique()), ["หน้าร้าน", "Online", "LINE"])

# store_id blank -> recover from other lines of same order
blank = t.store_id == ""
m = t[~blank].groupby("order_id").store_id.first()
t.loc[blank, "store_id"] = t.loc[blank, "order_id"].map(m).fillna("")
rec = blank & (t.store_id != "")
L(16, "sales", "store_id ว่าง", blank.sum(), f"เติมจากบรรทัดอื่นในใบเสร็จเดียวกัน ได้ {rec.sum()} แถว ที่เหลือ {(blank & ~rec).sum()} แถว = 'UNKNOWN'",
  "ใบเสร็จเดียวต้องมาจากสาขาเดียว (ตรวจแล้วไม่มีใบเสร็จใดมี 2 สาขา)", "''", "S0xx / UNKNOWN")
t.loc[t.store_id == "", "store_id"] = "UNKNOWN"

# numerics
t["quantity"] = t.quantity.astype(int)
t["line_no"] = t.line_no.astype(int)
d = t.discount_pct.astype(float)
pct = d > 1
L(17, "sales", "discount_pct บันทึกเป็นเปอร์เซ็นต์ (5, 10, 15, 20, 25)", pct.sum(), "หาร 100",
  "นิยามกำหนดให้อยู่ระหว่าง 0–1; ถ้าไม่แก้ยอดขายสุทธิจะติดลบ", "10.0", "0.10")
t["discount_pct"] = np.where(pct, d / 100, d)

price_master = p.set_index("product_id").unit_price
up = pd.to_numeric(t.unit_price.replace("", np.nan))
mp = t.product_id.map(price_master)
nprice = up.isna()
t["unit_price"] = up
t.loc[nprice, "unit_price"] = mp[nprice]
L(18, "sales", "unit_price ว่าง", nprice.sum(), f"เติมจากราคาในตารางสินค้า (เติมไม่ได้ {(nprice & mp.isna()).sum()} แถวเพราะสินค้าไม่อยู่ในทะเบียน)",
  "ราคาในใบเสร็จตรงกับราคาตั้งในทุกแถวที่มีค่า", "''", "ราคาตั้ง")
x100 = (t.unit_price.round(2) == (mp * 100).round(2)) & mp.notna()
L(19, "sales", "unit_price สูงเกิน 100 เท่า (ลืมจุดทศนิยม/สตางค์)", x100.sum(), "หาร 100",
  "ราคาเท่ากับราคาตั้ง × 100 พอดี", t.loc[x100, "unit_price"].iloc[0], t.loc[x100, "unit_price"].iloc[0] / 100)
t.loc[x100, "unit_price"] = t.loc[x100, "unit_price"] / 100

# flags for exclusion (keep rows, decide in analysis via in_scope)
qbad = t.quantity.isin([888, 999, 1000])
L(20, "sales", "quantity = 888 / 999 / 1000 (รหัสทดสอบ/พิมพ์ผิด ปกติ 1–7)", qbad.sum(), "ไม่นำเข้าวิเคราะห์ (in_scope=False)",
  "ปริมาณปกติ 1–7 ชิ้น ค่าเหล่านี้เป็นตัวเลขซ้ำแบบรหัส 1 แถวทำให้ยอดขายสาขาเพี้ยนได้มาก", "1000", "ตัดออก")
unk_prod = ~t.product_id.isin(p.product_id)
L(21, "sales", "product_id ไม่มีในทะเบียนสินค้า (P09xx)", unk_prod.sum(), "ไม่นำเข้าวิเคราะห์ (ไม่มีหมวด/ต้นทุน)",
  "คำนวณกำไรและหมวดไม่ได้; เป็นส่วนที่เหลือหลังแก้รูปแบบรหัส", t.loc[unk_prod, "product_id"].iloc[0], "ตัดออก")
ret = t.quantity < 0
L(22, "sales", "quantity ติดลบ = รับคืนสินค้า (ไม่ใช่ข้อผิดพลาด)", ret.sum(), "เก็บไว้ ยอดขายสุทธิติดลบหักออกเอง",
  "นิยามโจทย์: ติดลบคือรับคืน ถ้าลบทิ้งยอดขายสุทธิจะสูงเกินจริง", "-2", "-2 (คงไว้)")
blank_c = t.customer_id == ""
L(23, "sales", "customer_id ว่าง = ลูกค้าไม่ใช้บัตรสมาชิก (ไม่ใช่ข้อผิดพลาด)", blank_c.sum(), "เก็บไว้ จัดกลุ่ม 'ลูกค้าทั่วไป'",
  "นิยามโจทย์; ประมาณ 26% ของรายการ ถ้าลบจะเสียยอดขายมาก", "''", "ลูกค้าทั่วไป")
orphan = ~blank_c & ~t.customer_id.isin(c.customer_id)
L(24, "sales", "customer_id ไม่มีในทะเบียนสมาชิก (C09xxx)", orphan.sum(), "เก็บธุรกรรมไว้ จัดกลุ่มระดับ 'ไม่พบในทะเบียน'",
  "ยอดขายเกิดขึ้นจริง แต่ไม่ทราบระดับสมาชิก", t.loc[orphan, "customer_id"].iloc[0], "ไม่พบในทะเบียน")

t["in_scope"] = ~qbad & ~unk_prod
t["is_return"] = ret

# measures
t = t.merge(p[["product_id", "unit_cost", "category", "sub_category", "brand"]], on="product_id", how="left", validate="many_to_one")
t["gross_sales"] = t.quantity * t.unit_price
t["discount_amt"] = t.gross_sales * t.discount_pct
t["net_sales"] = t.gross_sales - t.discount_amt
t["cogs"] = t.quantity * t.unit_cost
t["gross_profit"] = t.net_sales - t.cogs
t["year"] = t.order_date.dt.year
t["month"] = t.order_date.dt.to_period("M").dt.to_timestamp()
tier = t.customer_id.map(c.set_index("customer_id").member_tier)
t["customer_segment"] = np.where(blank_c, "ลูกค้าทั่วไป", tier.fillna("ไม่พบในทะเบียน"))
t = t.sort_values(["order_date", "order_id", "line_no"]).reset_index(drop=True)

# ------------------------------------------------------------------ FK report
def fk(df):
    a = df.product_id.isin(p.product_id); b = df.store_id.isin(s.store_id)
    cc = (df.customer_id == "") | df.customer_id.isin(c.customer_id)
    return a.mean(), b.mean(), cc.mean(), (a & b & cc).mean()
rawfk = fk(sales.assign(product_id=sales.product_id))
cleanfk = fk(t)
scope = t[t.in_scope]

# ------------------------------------------------------------------ WRITE
enc = "utf-8-sig"  # BOM ให้ Excel/Power BI อ่านภาษาไทยถูก
t.to_csv(CLEAN / "fact_sales.csv", index=False, encoding=enc, date_format="%Y-%m-%d")
p.to_csv(CLEAN / "dim_product.csv", index=False, encoding=enc)
s.to_csv(CLEAN / "dim_store.csv", index=False, encoding=enc, date_format="%Y-%m-%d")
c.to_csv(CLEAN / "dim_customer.csv", index=False, encoding=enc, date_format="%Y-%m-%d")
pd.DataFrame(log).to_csv(REP / "cleaning_log.csv", index=False, encoding=enc)

with open(REP / "quality_report.txt", "w", encoding="utf-8") as f:
    w = lambda *a: print(*a, file=f)
    w("รายงานคุณภาพข้อมูล — ก่อน/หลังทำความสะอาด")
    w("จำนวนแถวดิบ:", raw_counts)
    w(f"sales หลังลบซ้ำ: {len(t):,}  | ใช้วิเคราะห์ (in_scope): {len(scope):,}  | ตัดออก: {(~t.in_scope).sum():,}")
    w("FK match ดิบ      product %.2f%%  store %.2f%%  customer %.2f%%  ทุก FK %.2f%%" % tuple(x * 100 for x in rawfk))
    w("FK match หลังแก้  product %.2f%%  store %.2f%%  customer %.2f%%  ทุก FK %.2f%%" % tuple(x * 100 for x in cleanfk))
    w("ช่วงวันที่:", t.order_date.min().date(), "ถึง", t.order_date.max().date())
    w("ช่องทาง:", t.channel.value_counts().to_dict())
    w("รายการรับคืน:", int(t.is_return.sum()), " ลูกค้าทั่วไป:", int(blank_c.sum()))
    for y in (2024, 2025):
        q = scope[scope.year == y]
        w(f"ปี {y}: ยอดขายสุทธิ {q.net_sales.sum():,.2f}  กำไรขั้นต้น {q.gross_profit.sum():,.2f}  GM% {q.gross_profit.sum()/q.net_sales.sum():.2%}  ใบเสร็จ {q.order_id.nunique():,}")
    w("ยอดรวม 2 ปี (in_scope): net_sales %.2f  gross_profit %.2f" % (scope.net_sales.sum(), scope.gross_profit.sum()))
print(open(REP / "quality_report.txt", encoding="utf-8").read())
