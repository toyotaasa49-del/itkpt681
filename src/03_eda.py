"""
03_eda.py — หลักฐานคุณภาพข้อมูล + สำรวจข้อมูล (EDA) + พจนานุกรมข้อมูล
รัน: python src/03_eda.py   (หลัง 01_clean.py และ 02_analysis.py)
ผลลัพธ์:
  outputs/quality/*.csv     shape/dtypes, %missing ก่อน-หลัง, duplicate rate, FK check, outliers, reconciliation
  outputs/eda/*.csv         สถิติสรุป, สัดส่วนหมวด, correlation, ตารางแบ่งชั้น
  outputs/figures/*.png     กราฟ 14 รูป
  docs/data_dictionary.csv / .xlsx
  outputs/sample/*.csv      ไฟล์ตัวอย่างเล็ก (500 แถว) ไว้ทดสอบเร็ว
"""
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
RAW, CLEAN, OUT = ROOT / "data_raw", ROOT / "outputs/clean", ROOT / "outputs"
Q, E, FIG, SAMPLE, DOCS = OUT / "quality", OUT / "eda", OUT / "figures", OUT / "sample", ROOT / "docs"
for d in (Q, E, FIG, SAMPLE, DOCS): d.mkdir(parents=True, exist_ok=True)
enc = "utf-8-sig"
plt.rcParams.update({"font.family": ["Tahoma", "Leelawadee UI", "DejaVu Sans"], "font.size": 10, "axes.spines.top": False,
                     "axes.spines.right": False, "figure.dpi": 110, "savefig.bbox": "tight"})
NAVY, TEAL, ORANGE, GREY, RED = "#0B1F3A", "#0F8B8D", "#E07A1F", "#9AA5B1", "#C0392B"
SRC = "ที่มา: ชุดซ้อม สยามมาร์ท ข้อมูลสุ่มใบเสร็จ 1 ม.ค. 2567 – 31 ธ.ค. 2568"
def save(fig, name, note=SRC):
    fig.text(0.01, -0.02, note, fontsize=8, color="#5B6573")
    fig.savefig(FIG / name); plt.close(fig)

# ------------------------------------------------------------------ load
rd = lambda f: pd.read_csv(RAW / f, dtype=str, keep_default_na=False, encoding="utf-8-sig")
raw = {"sales_transactions": rd("sales_transactions.csv"), "stores": rd("stores.csv"), "customers": rd("customers.csv"),
       "products": pd.read_excel(RAW / "products.xlsx", dtype=str, keep_default_na=False)}
t = pd.read_csv(CLEAN / "fact_sales.csv", parse_dates=["order_date", "month"], dtype={"customer_id": str})
t["customer_id"] = t.customer_id.fillna("")
prod = pd.read_csv(CLEAN / "dim_product.csv")
store = pd.read_csv(CLEAN / "dim_store.csv", parse_dates=["open_date"])
cust = pd.read_csv(CLEAN / "dim_customer.csv", parse_dates=["join_date"], dtype={"customer_id": str})
clean = {"fact_sales": t, "dim_store": store, "dim_customer": cust, "dim_product": prod}
s = t[t.in_scope].merge(store[["store_id", "store_name", "region", "store_type", "area_sqm"]], on="store_id", how="left")

# ------------------------------------------------------------------ 1 shape / dtypes / missing / duplicates
def kind(sr):
    if pd.api.types.is_datetime64_any_dtype(sr): return "date"
    if pd.api.types.is_bool_dtype(sr): return "boolean"
    if pd.api.types.is_numeric_dtype(sr): return "numeric"
    return "categorical/text"
rows = []
for n, d in raw.items():
    for c in d.columns:
        blank = (d[c].astype(str).str.strip() == "").mean()
        rows.append(dict(stage="ก่อน (ดิบ)", table=n, column=c, dtype="text (อ่านเป็นข้อความ)", kind="-", rows=len(d),
                         missing_pct=round(blank * 100, 2), n_unique=d[c].nunique()))
for n, d in clean.items():
    for c in d.columns:
        miss = (d[c].isna() | (d[c].astype(str) == "")).mean()
        rows.append(dict(stage="หลัง (สะอาด)", table=n, column=c, dtype=str(d[c].dtype), kind=kind(d[c]), rows=len(d),
                         missing_pct=round(miss * 100, 2), n_unique=d[c].nunique()))
prof = pd.DataFrame(rows); prof.to_csv(Q / "profile_missing_before_after.csv", index=False, encoding=enc)

shape = pd.DataFrame([dict(table=n, stage="ดิบ", rows=len(d), cols=d.shape[1]) for n, d in raw.items()] +
                     [dict(table=n, stage="สะอาด", rows=len(d), cols=d.shape[1]) for n, d in clean.items()])
shape.to_csv(Q / "shape.csv", index=False, encoding=enc)

rs = raw["sales_transactions"]
dups = pd.DataFrame([
    dict(table="sales", key="แถวซ้ำทั้งแถว", before=int(rs.duplicated().sum()), before_pct=rs.duplicated().mean() * 100,
         after=int(t.drop(columns=["in_scope", "is_return"]).duplicated().sum()), after_pct=0.0),
    dict(table="sales", key="order_id + line_no (คีย์หลัก)", before=int(rs.duplicated(["order_id", "line_no"]).sum()),
         before_pct=rs.duplicated(["order_id", "line_no"]).mean() * 100, after=int(t.duplicated(["order_id", "line_no"]).sum()),
         after_pct=t.duplicated(["order_id", "line_no"]).mean() * 100),
    dict(table="products", key="product_id", before=int(raw["products"].product_id.duplicated().sum()),
         before_pct=raw["products"].product_id.duplicated().mean() * 100, after=int(prod.product_id.duplicated().sum()), after_pct=0.0),
    dict(table="stores", key="store_id", before=0, before_pct=0.0, after=int(store.store_id.duplicated().sum()), after_pct=0.0),
    dict(table="customers", key="customer_id", before=int(raw["customers"].customer_id.duplicated().sum()), before_pct=0.0,
         after=int(cust.customer_id.duplicated().sum()), after_pct=0.0)])
dups.round(3).to_csv(Q / "duplicates_before_after.csv", index=False, encoding=enc)

def fk(sales, pid, sid, cid):
    a = sales.product_id.isin(pid); b = sales.store_id.isin(sid); c = (sales.customer_id == "") | sales.customer_id.isin(cid)
    return [("product_id → products", a.mean()), ("store_id → stores", b.mean()), ("customer_id → customers (ว่าง = ไม่ใช่สมาชิก)", c.mean()),
            ("ทุก FK พร้อมกัน", (a & b & c).mean())]
fb = fk(rs, set(raw["products"].product_id), set(raw["stores"].store_id), set(raw["customers"].customer_id))
fa = fk(t, set(prod.product_id), set(store.store_id), set(cust.customer_id))
fkdf = pd.DataFrame([dict(relationship=a[0], before_pct=round(a[1] * 100, 2), after_pct=round(b[1] * 100, 2),
                          pass_99=("ผ่าน" if b[1] >= 0.99 else "ไม่ผ่าน")) for a, b in zip(fb, fa)])
fkdf.to_csv(Q / "fk_check.csv", index=False, encoding=enc)

# key missing (หลังทำความสะอาด)
keymiss = pd.DataFrame([
    dict(field="fact_sales.order_id (คีย์)", missing_pct=t.order_id.isna().mean() * 100, note="ไม่มีค่าว่าง"),
    dict(field="fact_sales.product_id (คีย์)", missing_pct=0.0, note="ไม่มีค่าว่าง; 0.40% ไม่พบในทะเบียน ถูกตัดออกจากการวิเคราะห์"),
    dict(field="fact_sales.store_id (คีย์)", missing_pct=(t.store_id == "UNKNOWN").mean() * 100,
         note="ว่างเดิม 0.20% เติมจากใบเสร็จเดียวกันได้ 125 แถว เหลือ 19 แถว (0.03%) = UNKNOWN"),
    dict(field="fact_sales.customer_id (ฟีเจอร์)", missing_pct=(t.customer_id == "").mean() * 100,
         note="ว่าง = ลูกค้าไม่ใช้บัตรสมาชิก ตามนิยามโจทย์ ไม่ใช่ข้อมูลขาด แยกเป็นกลุ่ม 'ลูกค้าทั่วไป'"),
    dict(field="fact_sales.unit_price (ฟีเจอร์)", missing_pct=t.unit_price.isna().mean() * 100, note="เดิมว่าง 0.50% เติมจากราคาตั้ง"),
    dict(field="dim_product.unit_cost (ฟีเจอร์)", missing_pct=prod.unit_cost.isna().mean() * 100, note="เดิมว่าง 3 สินค้า (2.5%) เติมด้วยสัดส่วนต้นทุนของหมวดย่อย"),
    dict(field="dim_customer.birth_year (ฟีเจอร์)", missing_pct=cust.birth_year.isna().mean() * 100,
         note="ค่าที่เป็นไปไม่ได้ (0/1900/2030) ตั้งเป็นว่าง 1.5% ไม่ลบลูกค้า; รายงานอายุใช้กลุ่ม 'ไม่ระบุ'"),
    dict(field="dim_customer.gender (ฟีเจอร์)", missing_pct=(cust.gender == "ไม่ระบุ").mean() * 100, note="ว่างในต้นฉบับ 3.5% = 'ไม่ระบุ'")])
keymiss["missing_pct"] = keymiss.missing_pct.round(2)
keymiss.to_csv(Q / "key_missing.csv", index=False, encoding=enc)

# missing map (ก่อน) — สัดส่วนว่างต่อคอลัมน์ของทุกตาราง
mm = prof[prof.stage == "ก่อน (ดิบ)"]
fig, ax = plt.subplots(figsize=(9, 6))
lab = mm.table + "." + mm.column
ax.barh(lab, mm.missing_pct, color=[RED if v > 0 else GREY for v in mm.missing_pct])
for y, v in enumerate(mm.missing_pct):
    if v > 0: ax.text(v + 0.3, y, f"{v:.2f}%", va="center", fontsize=8)
ax.invert_yaxis(); ax.set_xlabel("% ค่าว่าง (แกนเริ่มที่ 0)"); ax.set_title("ค่าว่างต่อคอลัมน์ในข้อมูลดิบ: customer_id ว่าง 26.5% คือลูกค้าไม่ใช้บัตร ไม่ใช่ข้อผิดพลาด", loc="left")
ax.tick_params(axis="y", labelsize=7)
save(fig, "01_missing_by_column_before.png")

# missing co-occurrence map (sales sample)
cols = ["store_id", "customer_id", "unit_price"]
smp = rs.sample(400, random_state=1)
mat = np.array([(smp[c].str.strip() == "").values for c in cols]).astype(int)
fig, ax = plt.subplots(figsize=(9, 2.4))
ax.imshow(mat, aspect="auto", cmap="Greys", interpolation="nearest")
ax.set_yticks(range(len(cols)), cols); ax.set_xlabel("แถวตัวอย่าง 400 แถวจาก sales_transactions (สีดำ = ว่าง)")
ax.set_title("รูปแบบการขาดร่วมกัน: ค่าว่างของ 3 คอลัมน์ไม่เกิดพร้อมกัน (ขาดแบบสุ่ม ไม่ผูกกัน)", loc="left")
co = pd.DataFrame({c: (rs[c].str.strip() == "") for c in cols}).astype(int)
co.T.dot(co).to_csv(Q / "missing_cooccurrence.csv", encoding=enc)
save(fig, "02_missing_pattern.png")

# ------------------------------------------------------------------ 2 outliers (IQR + ธุรกิจ) ก่อน-หลัง
qraw = pd.to_numeric(rs.quantity); praw = pd.to_numeric(rs.unit_price.replace("", np.nan))
def iqr_bounds(x):
    q1, q3 = x.quantile([.25, .75]); i = q3 - q1; return q1 - 1.5 * i, q3 + 1.5 * i
out_rows = []
for name, before, after in [("quantity", qraw, t.quantity), ("unit_price", praw, t.unit_price),
                            ("discount_pct", pd.to_numeric(rs.discount_pct), t.discount_pct)]:
    lo, hi = iqr_bounds(before.dropna())
    out_rows.append(dict(variable=name, method="IQR 1.5", lower=round(lo, 2), upper=round(hi, 2),
                         n_outside_before=int(((before < lo) | (before > hi)).sum()),
                         n_outside_after=int(((after < lo) | (after > hi)).sum()),
                         max_before=before.max(), max_after=after.max()))
outl = pd.DataFrame(out_rows)
outl["business_rule"] = ["888/999/1000 = รหัสผิด (ปกติ 1–7) ตัดออก 25 แถว; ค่าติดลบ = รับคืน เก็บไว้",
                         "= ราคาตั้ง × 100 (72 แถว) หาร 100; ราคาสูงตามธรรมชาติของหมวดอาหารสด/ของใช้ เก็บไว้",
                         "5–25 = บันทึกเป็น % (1,172 แถว) หาร 100 ให้อยู่ช่วง 0–1"]
outl["why_method"] = "IQR ไม่ไวต่อค่าสุดโต่งและไม่ต้องสมมติว่าข้อมูลแจกแจงปกติ; ใช้กฎธุรกิจตัดสินว่า 'ผิด' หรือ 'จริงแต่สูง'"
outl.to_csv(Q / "outliers_before_after.csv", index=False, encoding=enc)

fig, axes = plt.subplots(1, 3, figsize=(11, 3.6))
for ax, (n, b, a) in zip(axes, [("quantity (ชิ้น)", qraw, t[t.in_scope].quantity), ("unit_price (บาท)", praw.dropna(), t[t.in_scope].unit_price),
                                ("discount_pct (สัดส่วน)", pd.to_numeric(rs.discount_pct), t[t.in_scope].discount_pct)]):
    ax.boxplot([b, a], tick_labels=["ก่อน", "หลัง"], widths=.5, flierprops=dict(marker=".", markersize=3, alpha=.4))
    ax.set_yscale("symlog"); ax.set_title(n)
axes[0].set_ylabel("ค่า (สเกล symlog เพื่อให้เห็นทั้งค่าปกติและค่าผิด)")
fig.suptitle("Outliers ก่อน-หลัง: ค่าผิดระดับร้อย-พันหายไป ค่าที่เหลือเป็นช่วงจริงทางธุรกิจ", x=0.01, ha="left")
save(fig, "03_outliers_before_after.png", SRC + "  · แกน y เป็นสเกล symlog (แจ้งไว้ ไม่ใช่การตัดแกน)")

# ------------------------------------------------------------------ 3 reconciliation
def f(df):
    q = pd.to_numeric(df.quantity); pr = pd.to_numeric(df.unit_price.replace("", np.nan)).fillna(0); d = pd.to_numeric(df.discount_pct)
    return q * pr * (1 - d)
line_raw = f(rs); dd_raw = rs[~rs.duplicated()]
pct_rows = pd.to_numeric(rs.discount_pct) > 1
steps = [("1 ข้อมูลดิบ คิดตามสูตรตรง ๆ", len(rs), line_raw.sum(),
          f"ปนกันหลายผล: ส่วนลดบันทึกเป็น % ทำให้ติดลบ {line_raw[pct_rows].sum():,.0f} บาท, ราคา ×100 และ quantity 888–1000 ทำให้สูงเกิน → หักล้างกันจนดูใกล้เคียงโดยบังเอิญ"),
         ("2 ลบแถวซ้ำ 578 แถว", len(dd_raw), f(dd_raw).sum(), f"ยอดลดลง {line_raw.sum() - f(dd_raw).sum():,.0f} บาท"),
         ("3 แก้ส่วนลด % / ราคา ×100 / เติมราคา / รหัสสินค้า", len(t), t.net_sales.sum(), "ยังรวม quantity ผิดและสินค้านอกทะเบียน"),
         ("4 ตัด quantity ผิด 25 แถว + สินค้านอกทะเบียน 288 แถว = ชุดวิเคราะห์", int(t.in_scope.sum()), s.net_sales.sum(),
          "ยอดที่ใช้ทุกกราฟ/ตาราง/สไลด์/Power BI: 2567 = 7,146,457.10 · 2568 = 7,123,225.50")]
rec = pd.DataFrame(steps, columns=["step", "rows", "net_sales", "note"]).round(2)
rec.to_csv(Q / "reconciliation.csv", index=False, encoding=enc)
yr = s.groupby("year").agg(rows=("order_id", "size"), orders=("order_id", "nunique"), net_sales=("net_sales", "sum"),
                           gross_profit=("gross_profit", "sum"), units=("quantity", "sum")).round(2)
yr.to_csv(Q / "control_totals_by_year.csv", encoding=enc)

# ------------------------------------------------------------------ 4 EDA stats
orders = s.groupby("order_id").agg(order_value=("net_sales", "sum"), items=("quantity", "sum"), lines=("line_no", "size"),
                                   gross=("gross_sales", "sum"), disc=("discount_amt", "sum"), gp=("gross_profit", "sum"),
                                   channel=("channel", "first"), segment=("customer_segment", "first"), region=("region", "first"),
                                   customer_id=("customer_id", "first"), year=("year", "first"))
orders = orders[orders.order_value > 0]  # ใบเสร็จรับคืนล้วนไม่เข้าสถิติมูลค่าบิล
orders["discount_rate"] = orders.disc / orders.gross
orders["gm_pct"] = orders.gp / orders.order_value
def stats(x, name, unit):
    q1, q3 = x.quantile([.25, .75])
    return dict(variable=name, unit=unit, n=int(x.count()), mean=x.mean(), median=x.median(), std=x.std(), iqr=q3 - q1,
                min=x.min(), p95=x.quantile(.95), max=x.max())
st = pd.DataFrame([stats(orders.order_value, "มูลค่าต่อบิล (order value)", "บาท"), stats(orders["items"], "ชิ้นต่อบิล", "ชิ้น"),
                   stats(orders.lines, "รายการต่อบิล", "รายการ"), stats(orders.discount_rate, "อัตราส่วนลดต่อบิล", "สัดส่วน 0–1"),
                   stats(s.quantity, "quantity ต่อรายการ", "ชิ้น"), stats(s.unit_price, "unit_price", "บาท"),
                   stats(s.net_sales, "ยอดขายสุทธิต่อรายการ", "บาท"), stats(cust.age_2025.dropna(), "อายุสมาชิก (ปี 2568)", "ปี"),
                   stats(store.area_sqm, "พื้นที่สาขา", "ตร.ม.")]).round(2)
st.to_csv(E / "summary_stats.csv", index=False, encoding=enc)
overview = pd.DataFrame([dict(table=n, rows=d.shape[0], cols=d.shape[1],
                              numeric=sum(kind(d[c]) == "numeric" for c in d), categorical=sum(kind(d[c]) == "categorical/text" for c in d),
                              date=sum(kind(d[c]) == "date" for c in d), boolean=sum(kind(d[c]) == "boolean" for c in d))
                         for n, d in clean.items()])
overview.to_csv(E / "dataset_overview.csv", index=False, encoding=enc)

share = []
for col, lab in [("channel", "ช่องทาง"), ("customer_segment", "กลุ่มลูกค้า"), ("category", "หมวดสินค้า"), ("region", "ภาค"), ("payment_method", "วิธีชำระ")]:
    g = s.groupby(col).agg(net_sales=("net_sales", "sum"), lines=("order_id", "size"))
    g["share_sales_pct"] = g.net_sales / g.net_sales.sum() * 100; g["share_lines_pct"] = g.lines / g.lines.sum() * 100
    share.append(g.reset_index().rename(columns={col: "value"}).assign(dimension=lab))
share = pd.concat(share)[["dimension", "value", "net_sales", "share_sales_pct", "lines", "share_lines_pct"]].round(2)
share.to_csv(E / "category_balance.csv", index=False, encoding=enc)

# histogram + box
fig, axes = plt.subplots(1, 2, figsize=(11, 3.8))
x = orders.order_value.clip(upper=orders.order_value.quantile(.99))
axes[0].hist(x, bins=40, color=TEAL); axes[0].axvline(orders.order_value.mean(), color=ORANGE, ls="--", label=f"mean {orders.order_value.mean():,.0f}")
axes[0].axvline(orders.order_value.median(), color=NAVY, ls=":", label=f"median {orders.order_value.median():,.0f}")
axes[0].set_xlabel("มูลค่าต่อบิล (บาท) · ตัดหาง 1% บนเพื่ออ่านง่าย"); axes[0].set_ylabel("จำนวนบิล"); axes[0].legend()
axes[0].set_title("มูลค่าบิลเบ้ขวา: บิลส่วนใหญ่ไม่ถึง 500 บาท", loc="left")
axes[1].hist(orders["items"], bins=range(1, int(orders["items"].quantile(.99)) + 2), color=NAVY)
axes[1].set_xlabel("ชิ้นต่อบิล"); axes[1].set_ylabel("จำนวนบิล"); axes[1].set_title(f"ชิ้นต่อบิล median {orders['items'].median():.0f} ชิ้น", loc="left")
save(fig, "04_hist_order_value_items.png")

fig, axes = plt.subplots(1, 2, figsize=(11, 3.8))
ch_order = ["หน้าร้าน", "Online", "LINE"]
axes[0].boxplot([orders[orders.channel == c].order_value for c in ch_order], tick_labels=ch_order, showfliers=False)
axes[0].set_ylabel("มูลค่าต่อบิล (บาท) · ไม่แสดงจุด outlier"); axes[0].set_title("มูลค่าบิลแต่ละช่องทางใกล้เคียงกัน", loc="left")
seg_order = ["Platinum", "Gold", "Silver", "ลูกค้าทั่วไป"]
axes[1].boxplot([orders[orders.segment == c].order_value for c in seg_order], tick_labels=seg_order, showfliers=False)
axes[1].set_title("Platinum ซื้อต่อบิลสูงสุด ลดหลั่นตามระดับ", loc="left")
save(fig, "05_box_order_value_by_group.png")

# class balance
fig, axes = plt.subplots(1, 3, figsize=(12, 3.6))
for ax, dim in zip(axes, ["ช่องทาง", "กลุ่มลูกค้า", "หมวดสินค้า"]):
    g = share[share.dimension == dim].sort_values("share_sales_pct")
    ax.barh(g.value, g.share_sales_pct, color=TEAL)
    for y, v in enumerate(g.share_sales_pct): ax.text(v + .5, y, f"{v:.1f}%", va="center", fontsize=8)
    ax.set_xlim(0, max(g.share_sales_pct) * 1.2); ax.set_xlabel("% ยอดขายสุทธิ"); ax.set_title(dim, loc="left")
fig.suptitle("สัดส่วนหมวด: หน้าร้าน 82% ของยอดขาย, ลูกค้าทั่วไป 26%", x=0.01, ha="left")
save(fig, "06_class_balance.png")

# time trend + rolling
m = s.groupby("month").agg(net=("net_sales", "sum"), gp=("gross_profit", "sum"))
m["roll3"] = m.net.rolling(3).mean()
fig, ax = plt.subplots(figsize=(11, 3.8))
ax.plot(m.index, m.net, color=GREY, marker="o", ms=3, label="ยอดขายสุทธิรายเดือน")
ax.plot(m.index, m.roll3, color=NAVY, lw=2.2, label="ค่าเฉลี่ยเคลื่อนที่ 3 เดือน")
ax.plot(m.index, m.gp, color=ORANGE, marker="o", ms=3, label="กำไรขั้นต้นรายเดือน")
ax.set_ylim(0); ax.set_ylabel("บาท (แกนเริ่มที่ 0)"); ax.legend(loc="lower left", ncol=3)
ax.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: f"{v/1000:,.0f}k"))
ax.set_title("ยอดขายทรงตัว มีฤดูกาลช่วง พ.ย.–ธ.ค.; กำไรขั้นต้นลดระดับตั้งแต่ ม.ค. 2568", loc="left")
save(fig, "07_trend_monthly_rolling.png")

# correlation heatmap (order level)
cc = orders[["order_value", "items", "lines", "discount_rate", "gm_pct"]].rename(columns={
    "order_value": "มูลค่าบิล", "items": "ชิ้น", "lines": "รายการ", "discount_rate": "อัตราส่วนลด", "gm_pct": "GM%"})
corr = cc.corr(method="spearman").round(2); corr.to_csv(E / "correlation_order_level_spearman.csv", encoding=enc)
fig, ax = plt.subplots(figsize=(6, 4.8))
im = ax.imshow(corr, cmap="RdBu_r", vmin=-1, vmax=1)
ax.set_xticks(range(len(corr)), corr.columns, rotation=30); ax.set_yticks(range(len(corr)), corr.columns)
for i in range(len(corr)):
    for j in range(len(corr)): ax.text(j, i, f"{corr.iloc[i, j]:.2f}", ha="center", va="center", fontsize=9,
                                       color="white" if abs(corr.iloc[i, j]) > .6 else "black")
fig.colorbar(im, ax=ax, shrink=.8, label="Spearman ρ")
ax.set_title(f"ระดับบิล: ส่วนลดสูง → GM% ต่ำ (ปานกลาง ρ = {corr.iloc[3, 4]:.2f}); มูลค่าบิลขึ้นกับจำนวนชิ้น (ρ = {corr.iloc[0, 1]:.2f})", loc="left", fontsize=9)
save(fig, "08_corr_heatmap.png")

# scatter discount vs gm (category-month) + store area vs sales
cm = s.groupby(["category", "month"]).agg(d=("discount_amt", "sum"), g=("gross_sales", "sum"), gp=("gross_profit", "sum"), n=("net_sales", "sum"))
cm["dr"] = cm.d / cm.g; cm["gm"] = cm.gp / cm.n
fig, axes = plt.subplots(1, 2, figsize=(11, 4))
for cat, g in cm.groupby(level=0):
    axes[0].scatter(g.dr * 100, g.gm * 100, s=18, label=cat)
dm = cm[["dr", "gm"]] - cm.groupby(level=0)[["dr", "gm"]].transform("mean")   # ภายในหมวด (ตัดผลต่างระหว่างหมวด)
b = np.polyfit(dm.dr * 100, dm.gm * 100, 1)
r_within = np.corrcoef(dm.dr, dm.gm)[0, 1]
for cat_, g in cm.groupby(level=0):
    xs = np.array([g.dr.min(), g.dr.max()]) * 100; mx, my = g.dr.mean() * 100, g.gm.mean() * 100
    axes[0].plot(xs, my + b[0] * (xs - mx), color="black", lw=.8)
axes[0].set_xlabel("อัตราส่วนลด (%) ต่อหมวด-เดือน"); axes[0].set_ylabel("GM % (แกนไม่เริ่มที่ 0)"); axes[0].legend(fontsize=7)
axes[0].set_title(f"ภายในหมวดเดียวกัน ส่วนลด +1 จุด → GM {b[0]:+.2f} จุด (r = {r_within:.2f})", loc="left", fontsize=9)
pd.DataFrame([dict(pair="อัตราส่วนลด vs GM% (หมวด-เดือน, ภายในหมวด)", slope=b[0], r=r_within),
              dict(pair="พื้นที่สาขา vs ยอดขาย (สาขา)", slope=np.nan, r=np.corrcoef(*s.dropna(subset=["area_sqm"]).groupby("store_id").agg(a=("area_sqm","first"), n=("net_sales","sum")).values.T)[0, 1])
              ]).round(3).to_csv(E / "relationships.csv", index=False, encoding=enc)
ss = s.groupby(["store_id", "area_sqm", "store_type"]).net_sales.sum().reset_index()
for ty, g in ss.groupby("store_type"): axes[1].scatter(g.area_sqm, g.net_sales / 1e3, s=30, label=ty)
r = np.corrcoef(ss.area_sqm, ss.net_sales)[0, 1]
axes[1].set_xlabel("พื้นที่สาขา (ตร.ม.)"); axes[1].set_ylabel("ยอดขายสุทธิ 2 ปี (พันบาท)"); axes[1].set_ylim(0); axes[1].set_xlim(0)
axes[1].legend(); axes[1].set_title(f"สาขาใหญ่ขายได้มากกว่า (r = {r:.2f})", loc="left")
save(fig, "09_scatter_discount_gm_area.png")

# cross-group: region x year, channel x year
fig, axes = plt.subplots(1, 2, figsize=(11, 3.8))
for ax, col in zip(axes, ["region", "channel"]):
    g = s.groupby([col, "year"]).net_sales.sum().unstack() / 1e6
    g = g.sort_values(2025)
    yy = np.arange(len(g)); ax.barh(yy - .2, g[2024], .4, color=GREY, label="2567"); ax.barh(yy + .2, g[2025], .4, color=TEAL, label="2568")
    ax.set_yticks(yy, g.index); ax.set_xlabel("ยอดขายสุทธิ (ล้านบาท)"); ax.legend(); ax.set_xlim(0)
axes[0].set_title("ทุกภาคทรงตัว", loc="left"); axes[1].set_title("Online/LINE โต ~60% หน้าร้านลด 10%", loc="left")
save(fig, "10_compare_region_channel.png")

# facet: gender x age group (member only)
mem = s[s.customer_id != ""].merge(cust[["customer_id", "gender", "age_group"]], on="customer_id", how="inner")
pc = mem.groupby(["gender", "age_group", "customer_id"]).net_sales.sum().groupby(["gender", "age_group"]).mean().unstack(0)
pc = pc.reindex(["<25", "25-34", "35-44", "45-54", "55+", "ไม่ระบุ"])
pc.round(0).to_csv(E / "facet_gender_age_sales_per_customer.csv", encoding=enc)
cnt = mem.groupby(["gender", "age_group"]).customer_id.nunique().unstack(0).reindex(pc.index); cnt.to_csv(E / "facet_gender_age_customers.csv", encoding=enc)
fig, ax = plt.subplots(figsize=(9, 3.8))
yy = np.arange(len(pc)); w = .27
for i, (gcol, colr) in enumerate([("F", ORANGE), ("M", NAVY), ("ไม่ระบุ", GREY)]):
    if gcol in pc: ax.bar(yy + (i - 1) * w, pc[gcol], w, color=colr, label={"F": "หญิง", "M": "ชาย"}.get(gcol, gcol))
ax.set_xticks(yy, pc.index); ax.set_ylabel("ยอดซื้อเฉลี่ยต่อสมาชิก 2 ปี (บาท)"); ax.set_xlabel("ช่วงอายุ (ปี 2568)"); ax.legend(); ax.set_ylim(0)
ax.set_title("แบ่งชั้น เพศ × อายุ: ยอดต่อสมาชิกใกล้เคียงกันทุกกลุ่ม → อายุ/เพศไม่ใช่ตัวแบ่งที่ดี ใช้ระดับสมาชิกแทน", loc="left", fontsize=9)
save(fig, "11_facet_gender_age.png")

# Q-specific: category GP change, promo, store alert heat
cat = s.groupby(["category", "year"]).agg(gp=("gross_profit", "sum"), d=("discount_amt", "sum"), g=("gross_sales", "sum")).unstack()
dgp = (cat.gp[2025] - cat.gp[2024]).sort_values()
fig, ax = plt.subplots(figsize=(9, 3.6))
ax.barh(dgp.index, dgp / 1e3, color=[RED if v < 0 else TEAL for v in dgp])
for y, v in enumerate(dgp): ax.text(v / 1e3 + (5 if v >= 0 else -5), y, f"{v/1e3:+,.0f}k", va="center", ha="left" if v >= 0 else "right", fontsize=8)
ax.axvline(0, color="black", lw=.8); ax.set_xlabel("กำไรขั้นต้นเปลี่ยน 2568 − 2567 (พันบาท)")
ax.set_xlim(dgp.min() / 1e3 * 1.25, max(dgp.max() / 1e3 * 3, 40))
ax.set_title("ของใช้ส่วนตัวกำไรหาย 270k บาท = เกินกว่ากำไรที่ลดลงทั้งบริษัท", loc="left")
save(fig, "12_gp_change_by_category.png")

yo = pd.read_csv(OUT / "marts/store_rolling3_yoy.csv", index_col=0)
fig, ax = plt.subplots(figsize=(10, 6.5))
im = ax.imshow(yo.values * 100, cmap="RdBu", vmin=-50, vmax=50, aspect="auto")
ax.set_yticks(range(len(yo)), yo.index, fontsize=8); ax.set_xticks(range(12), [f"{m}/68" for m in range(1, 13)], fontsize=8)
fig.colorbar(im, ax=ax, label="ยอดขาย 3 เดือนเลื่อน YoY (%)")
for i, sid in enumerate(yo.index):
    if sid in ("S013", "S017", "S022"): ax.add_patch(plt.Rectangle((-.5, i - .5), 12, 1, fill=False, ec="black", lw=1.5))
ax.set_title("สาขาผิดปกติ (กรอบดำ): S013, S017 ขอนแก่น และ S022 ภูเก็ต แดงต่อเนื่องครึ่งปีหลัง", loc="left")
save(fig, "13_store_rolling_yoy_heatmap.png")

seg = pd.read_csv(OUT / "marts/segment_summary.csv", index_col=0).reindex(["Platinum", "Gold", "Silver", "ลูกค้าทั่วไป"])
fig, ax = plt.subplots(figsize=(8, 3.6))
ax.bar(seg.index, seg.aov, color=[NAVY, TEAL, GREY, "#C9D1D9"])
for x_, (v, it) in enumerate(zip(seg.aov, seg.items_per_basket)): ax.text(x_, v + 10, f"{v:,.0f} บาท\n{it:.1f} ชิ้น", ha="center", fontsize=9)
ax.set_ylim(0, seg.aov.max() * 1.25); ax.set_ylabel("ยอดขายสุทธิต่อบิล (บาท)")
ax.set_title("Platinum ซื้อต่อบิลเกือบ 2 เท่าของ Silver", loc="left")
save(fig, "14_segment_basket.png")

# outlier stores by z-score of monthly YoY (EDA detection evidence)
zs = (yo - yo.stack().mean()) / yo.stack().std()
zout = zs.stack()[zs.stack() < -2].reset_index(); zout.columns = ["store_id", "month_2568", "z"]
zout.round(2).to_csv(E / "store_month_zscore_below_-2.csv", index=False, encoding=enc)

# ------------------------------------------------------------------ 5 data dictionary
D = {
 ("fact_sales", "order_id"): ("รหัสใบเสร็จ", "", "T0000001–T0028151", "sales_transactions.order_id"),
 ("fact_sales", "line_no"): ("ลำดับรายการในใบเสร็จ (คีย์หลัก = order_id + line_no)", "", "1–60 (≥50 = รายการรับคืนที่ต่อท้าย)", "line_no"),
 ("fact_sales", "order_date"): ("วันที่ขาย ค.ศ.", "date YYYY-MM-DD", "2024-01-01 ถึง 2025-12-31", "order_date (ISO/วว/ดด/ปปปป, พ.ศ. → ลบ 543)"),
 ("fact_sales", "store_id"): ("รหัสสาขา (FK → dim_store)", "", "S001–S024, UNKNOWN", "store_id (ว่าง → เติมจากใบเสร็จเดียวกัน)"),
 ("fact_sales", "customer_id"): ("รหัสสมาชิก (FK → dim_customer); ว่าง = ไม่ใช้บัตรสมาชิก", "", "C00001–C03000 / ว่าง", "customer_id"),
 ("fact_sales", "channel"): ("ช่องทางขาย", "", "หน้าร้าน / Online / LINE", "channel (10 ตัวสะกด → 3)"),
 ("fact_sales", "payment_method"): ("วิธีชำระเงิน", "", "QR พร้อมเพย์ / เงินสด / บัตรเครดิต / e-Wallet", "payment_method"),
 ("fact_sales", "product_id"): ("รหัสสินค้า (FK → dim_product)", "", "P0001–P0120", "product_id (strip + upper)"),
 ("fact_sales", "quantity"): ("จำนวนชิ้น; ติดลบ = รับคืน", "ชิ้น", "−7 ถึง 7", "quantity"),
 ("fact_sales", "unit_price"): ("ราคาขายต่อชิ้นก่อนส่วนลด", "บาท (THB)", "12–298", "unit_price (ว่าง → ราคาตั้ง, ×100 → หาร 100)"),
 ("fact_sales", "discount_pct"): ("สัดส่วนส่วนลด", "สัดส่วน 0–1", "0, 0.05, 0.10, 0.15, 0.20, 0.25", "discount_pct (>1 → หาร 100)"),
 ("fact_sales", "in_scope"): ("ใช้ในการวิเคราะห์หรือไม่ (False = quantity ผิด หรือสินค้านอกทะเบียน)", "boolean", "True/False", "คำนวณ"),
 ("fact_sales", "is_return"): ("เป็นรายการรับคืน (quantity < 0)", "boolean", "True/False", "คำนวณ"),
 ("fact_sales", "unit_cost"): ("ต้นทุนต่อชิ้น (จาก dim_product)", "บาท (THB)", "8.63–192.28", "products.unit_cost"),
 ("fact_sales", "category"): ("หมวดสินค้า (จาก dim_product)", "", "6 หมวด", "products.category"),
 ("fact_sales", "sub_category"): ("หมวดย่อย", "", "25 หมวดย่อย", "products.sub_category"),
 ("fact_sales", "brand"): ("แบรนด์", "", "6 แบรนด์", "products.brand"),
 ("fact_sales", "gross_sales"): ("ยอดขายก่อนส่วนลด = quantity × unit_price", "บาท (THB)", "", "คำนวณ"),
 ("fact_sales", "discount_amt"): ("มูลค่าส่วนลด = gross_sales × discount_pct", "บาท (THB)", "", "คำนวณ"),
 ("fact_sales", "net_sales"): ("ยอดขายสุทธิ = quantity × unit_price × (1 − discount_pct)", "บาท (THB)", "", "คำนวณ (นิยามโจทย์)"),
 ("fact_sales", "cogs"): ("ต้นทุนขาย = quantity × unit_cost", "บาท (THB)", "", "คำนวณ"),
 ("fact_sales", "gross_profit"): ("กำไรขั้นต้น = net_sales − cogs", "บาท (THB)", "", "คำนวณ (นิยามโจทย์)"),
 ("fact_sales", "year"): ("ปี ค.ศ. ของ order_date", "ปี", "2024, 2025", "คำนวณ"),
 ("fact_sales", "month"): ("วันแรกของเดือน", "date", "2024-01-01 …", "คำนวณ"),
 ("fact_sales", "customer_segment"): ("กลุ่มลูกค้า", "", "Platinum/Gold/Silver/ลูกค้าทั่วไป/ไม่พบในทะเบียน", "customer_id + member_tier"),
 ("dim_product", "product_id"): ("รหัสสินค้า (PK)", "", "P0001–P0120", "products.xlsx"),
 ("dim_product", "product_name"): ("ชื่อสินค้า", "", "น้ำดื่ม Siam Best 1", "product_name"),
 ("dim_product", "category"): ("หมวดสินค้า (ภาษาไทย)", "", "เครื่องดื่ม, ขนมขบเคี้ยว, อาหารสด, ของใช้ส่วนตัว, ของใช้ในบ้าน, เครื่องเขียน", "category (strip + แปลอังกฤษ → ไทย)"),
 ("dim_product", "sub_category"): ("หมวดย่อย", "", "น้ำดื่ม, ชาพร้อมดื่ม …", "sub_category"),
 ("dim_product", "brand"): ("แบรนด์", "", "Siam Best, Daily Pro …", "brand"),
 ("dim_product", "unit_price"): ("ราคาตั้ง", "บาท (THB)", "12–298", "unit_price"),
 ("dim_product", "unit_cost"): ("ต้นทุนต่อชิ้น", "บาท (THB)", "8.63–192.28", "unit_cost (ว่าง 3 รายการ → เติม)"),
 ("dim_product", "cost_imputed"): ("ต้นทุนถูกเติมโดยประมาณ", "boolean", "True 3 รายการ", "คำนวณ"),
 ("dim_product", "gross_margin_list"): ("อัตรากำไรที่ราคาตั้ง = 1 − cost/price", "สัดส่วน 0–1", "0.18–0.47", "คำนวณ"),
 ("dim_store", "store_id"): ("รหัสสาขา (PK)", "", "S001–S024", "stores.csv"),
 ("dim_store", "store_name"): ("ชื่อสาขา", "", "สยามมาร์ท เชียงใหม่ 1", "store_name"),
 ("dim_store", "region"): ("ภาค", "", "5 ภาค", "region (ว่าง S023 → ภาคใต้)"),
 ("dim_store", "province"): ("จังหวัด", "", "17 จังหวัด", "province (Bangkok → กรุงเทพฯ)"),
 ("dim_store", "store_type"): ("รูปแบบร้าน", "", "Hyper / Super / Express", "store_type"),
 ("dim_store", "area_sqm"): ("พื้นที่ขาย", "ตารางเมตร", "178–6,043", "area_sqm"),
 ("dim_store", "open_date"): ("วันเปิดสาขา ค.ศ.", "date", "2015-01-09 …", "open_date (พ.ศ. → ค.ศ.)"),
 ("dim_customer", "customer_id"): ("รหัสสมาชิก (PK)", "", "C00001–C03000", "customers.csv"),
 ("dim_customer", "gender"): ("เพศ", "", "F / M / ไม่ระบุ", "gender (9 แบบ → 3)"),
 ("dim_customer", "birth_year"): ("ปีเกิด ค.ศ.", "ปี", "1925–2008 / ว่าง", "birth_year (พ.ศ. → ลบ 543, ค่าเป็นไปไม่ได้ → ว่าง)"),
 ("dim_customer", "member_tier"): ("ระดับสมาชิก", "", "Silver / Gold / Platinum", "member_tier"),
 ("dim_customer", "join_date"): ("วันสมัครสมาชิก", "date", "2019-01-01 ถึง 2023-12-25", "join_date"),
 ("dim_customer", "age_2025"): ("อายุ ณ ปี 2568", "ปี", "17–100", "คำนวณ"),
 ("dim_customer", "age_group"): ("ช่วงอายุ", "", "<25, 25-34, 35-44, 45-54, 55+, ไม่ระบุ", "คำนวณ"),
}
dd = []
for (tb, col), (desc, unit, dom, src) in D.items():
    d = clean[tb][col]
    ex = d.dropna().astype(str)
    ex = ex[ex != ""].iloc[0] if len(ex[ex != ""]) else ""
    dd.append(dict(table=tb, column=col, description=desc, dtype=str(d.dtype), kind=kind(d), unit=unit or "-", domain=dom,
                   example=ex, missing_pct=round((d.isna() | (d.astype(str) == "")).mean() * 100, 2), n_unique=d.nunique(), source_rule=src))
dd = pd.DataFrame(dd)
assert set(zip(dd.table, dd.column)) == {(n, c) for n, d_ in clean.items() for c in d_.columns}, "dictionary ไม่ครบทุกคอลัมน์"
dd.to_csv(DOCS / "data_dictionary.csv", index=False, encoding=enc)
with pd.ExcelWriter(DOCS / "data_dictionary.xlsx") as xw:
    dd.to_excel(xw, sheet_name="data_dictionary", index=False)
    pd.read_csv(OUT / "cleaning_log.csv").to_excel(xw, sheet_name="cleaning_log", index=False)
    fkdf.to_excel(xw, sheet_name="fk_check", index=False)

# ------------------------------------------------------------------ 6 small samples
for n, d in clean.items():
    (d.sample(min(500, len(d)), random_state=7) if len(d) > 500 else d).to_csv(SAMPLE / f"{n}_sample.csv", index=False, encoding=enc)

print("figures:", len(list(FIG.glob("*.png"))), "| fk:", fkdf.after_pct.tolist(), "| dictionary rows:", len(dd))
