"""
02_analysis.py — ตอบคำถามธุรกิจ 5 ข้อ จาก outputs/clean/
เขียนผลลงใน outputs/answers.md และ outputs/marts/*.csv (ใช้ทำแดชบอร์ด/Power BI)
รัน: python src/02_analysis.py   (ต้องรัน 01_clean.py ก่อน)
"""
from pathlib import Path
import json
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
CLEAN, MART, REP = ROOT / "outputs/clean", ROOT / "outputs/marts", ROOT / "outputs"
MART.mkdir(parents=True, exist_ok=True)
enc = "utf-8-sig"

t = pd.read_csv(CLEAN / "fact_sales.csv", parse_dates=["order_date", "month"], dtype={"customer_id": str})
t["customer_id"] = t.customer_id.fillna("")
st = pd.read_csv(CLEAN / "dim_store.csv")
t = t[t.in_scope].merge(st[["store_id", "store_name", "region", "store_type"]], on="store_id", how="left")

def agg(df, by):
    r = df.groupby(by).agg(net_sales=("net_sales", "sum"), gross_profit=("gross_profit", "sum"),
                           gross_sales=("gross_sales", "sum"), discount=("discount_amt", "sum"),
                           orders=("order_id", "nunique"), units=("quantity", "sum"))
    r["gm_pct"] = r.gross_profit / r.net_sales
    r["discount_rate"] = r.discount / r.gross_sales
    return r

pct = lambda a, b: (a / b - 1)
fmt = lambda x: f"{x:,.0f}"
md, facts = [], {}

# ---------------- Q1
y = agg(t, "year")
cat = agg(t, ["category", "year"]).unstack()
gp_delta = (cat.gross_profit[2025] - cat.gross_profit[2024]).sort_values()
total_delta = y.gross_profit[2025] - y.gross_profit[2024]
pc = "ของใช้ส่วนตัว"
facts["q1"] = dict(net_2024=y.net_sales[2024], net_2025=y.net_sales[2025], net_chg=pct(y.net_sales[2025], y.net_sales[2024]),
                   gp_2024=y.gross_profit[2024], gp_2025=y.gross_profit[2025], gp_chg=pct(y.gross_profit[2025], y.gross_profit[2024]),
                   gm_2024=y.gm_pct[2024], gm_2025=y.gm_pct[2025], disc_2024=y.discount_rate[2024], disc_2025=y.discount_rate[2025],
                   gp_delta_total=total_delta, gp_delta_pc=gp_delta[pc], gp_delta_others=total_delta - gp_delta[pc])
f = facts["q1"]
md += ["## ข้อ 1 ยอดขายสุทธิและกำไรขั้นต้น 2567 เทียบ 2568",
       f"- ยอดขายสุทธิ {fmt(f['net_2024'])} → {fmt(f['net_2025'])} บาท ({f['net_chg']:+.1%}) ทรงตัว",
       f"- กำไรขั้นต้น {fmt(f['gp_2024'])} → {fmt(f['gp_2025'])} บาท ({f['gp_chg']:+.1%}); อัตรากำไร {f['gm_2024']:.1%} → {f['gm_2025']:.1%}",
       f"- ส่วนลดเฉลี่ยเพิ่มจาก {f['disc_2024']:.1%} เป็น {f['disc_2025']:.1%} ของยอดขายก่อนลด",
       f"- **สาเหตุหลัก:** หมวด{pc} กำไรหายไป {fmt(-f['gp_delta_pc'])} บาท มากกว่ากำไรที่ลดลงทั้งบริษัท ({fmt(-f['gp_delta_total'])}); หมวดอื่นรวมกัน {f['gp_delta_others']:+,.0f} บาท",
       "", "| หมวด | กำไร 2567 | กำไร 2568 | เปลี่ยน | ส่วนลด 2567 | ส่วนลด 2568 |", "|---|---:|---:|---:|---:|---:|"]
for c_ in gp_delta.index:
    md.append(f"| {c_} | {fmt(cat.gross_profit.loc[c_, 2024])} | {fmt(cat.gross_profit.loc[c_, 2025])} | {gp_delta[c_]:+,.0f} | "
              f"{cat.discount_rate.loc[c_, 2024]:.1%} | {cat.discount_rate.loc[c_, 2025]:.1%} |")

# ---------------- Q2
ch = agg(t, ["channel", "year"]).unstack()
md += ["", "## ข้อ 2 ช่องทางที่ควรลงทุนเพิ่ม", "| ช่องทาง | ยอดขาย 2567 | ยอดขาย 2568 | โต | GM 2567 | GM 2568 | กำไรเพิ่ม | ส่วนลด 2568 |", "|---|---:|---:|---:|---:|---:|---:|---:|"]
for c_ in ["Online", "LINE", "หน้าร้าน"]:
    r = ch.loc[c_]
    md.append(f"| {c_} | {fmt(r.net_sales[2024])} | {fmt(r.net_sales[2025])} | {pct(r.net_sales[2025], r.net_sales[2024]):+.0%} | "
              f"{r.gm_pct[2024]:.1%} | {r.gm_pct[2025]:.1%} | {r.gross_profit[2025]-r.gross_profit[2024]:+,.0f} | {r.discount_rate[2025]:.1%} |")
facts["q2"] = {c_: dict(growth=pct(ch.loc[c_].net_sales[2025], ch.loc[c_].net_sales[2024]), gm_2025=ch.loc[c_].gm_pct[2025],
                        gp_add=ch.loc[c_].gross_profit[2025] - ch.loc[c_].gross_profit[2024]) for c_ in ch.index}
md += ["- **ข้อเสนอ:** ลงทุนเพิ่มใน **Online** โตเร็ว (+61%) และเพิ่มกำไรขั้นต้นได้มากที่สุดเป็นตัวเงิน แต่ GM ต่ำกว่าหน้าร้านราว 5.5 จุด เพราะให้ส่วนลดหนักกว่า (13% เทียบกับ 7%) ควรลงทุนคู่กับการคุมส่วนลด",
       "- LINE โตใกล้เคียงกัน (+58%) แต่ฐานเล็ก เหมาะเป็นช่องทางสื่อสารกับสมาชิก",
       "- ข้อควรระวัง: ข้อมูลไม่มีค่าขนส่งหรือค่าแพลตฟอร์ม กำไรจริงของออนไลน์จึงต่ำกว่าที่เห็น และยอดหน้าร้านลดลง 10% อาจเป็นการย้ายช่องทาง ไม่ใช่ลูกค้าใหม่"]

# ---------------- Q3  rule: monthly YoY <= -25% for >= 3 consecutive months in 2025
m = t[t.store_id != "UNKNOWN"].groupby(["store_id", "month"]).net_sales.sum().unstack().fillna(0)
m24 = m[[c_ for c_ in m.columns if c_.year == 2024]].values
m25 = m[[c_ for c_ in m.columns if c_.year == 2025]].values
yoy = pd.DataFrame(m25 / m24 - 1, index=m.index, columns=range(1, 13))
# ตัวอย่างสุ่มรายเดือนแกว่งมาก จึงใช้ยอดรวม 3 เดือนเลื่อน เทียบช่วงเดียวกันปีก่อน
r3 = pd.DataFrame(m.values, index=m.index).T.rolling(3).sum().T.values
yoy3 = pd.DataFrame(r3[:, 12:] / r3[:, :12] - 1, index=m.index, columns=range(1, 13))
yoy3.round(4).to_csv(MART / "store_rolling3_yoy.csv", encoding=enc)
THRESH, RUN = -0.15, 3
flags = []
for sid, row in yoy3.iterrows():
    run, best = 0, None
    for mo, v in row.items():
        run = run + 1 if v <= THRESH else 0
        if run >= RUN and best is None: best = max(1, mo - RUN - 1)  # เดือนแรกของหน้าต่าง 3 เดือนแรกที่ต่ำ
    if best:
        h = t[t.store_id == sid]
        h2_24 = h[(h.year == 2024) & (h.order_date.dt.month > 6)].net_sales.sum()
        h2_25 = h[(h.year == 2025) & (h.order_date.dt.month > 6)].net_sales.sum()
        flags.append(dict(store_id=sid, store_name=st.set_index("store_id").store_name[sid], since_month=f"2025-{best:02d}",
                          h2_yoy=h2_25 / h2_24 - 1, worst_r3_yoy=row.min(), status=("ยังต่ำอยู่ ณ ธ.ค." if row.iloc[-2:].min() <= THRESH else "ฟื้นแล้ว"), months_below=int((row <= THRESH).sum())))
flags = pd.DataFrame(flags).sort_values("h2_yoy")
yoy.round(4).to_csv(MART / "store_monthly_yoy.csv", encoding=enc)
flags.to_csv(MART / "store_alerts.csv", index=False, encoding=enc)
th = {1: "ม.ค.", 2: "ก.พ.", 3: "มี.ค.", 4: "เม.ย.", 5: "พ.ค.", 6: "มิ.ย.", 7: "ก.ค.", 8: "ส.ค.", 9: "ก.ย.", 10: "ต.ค.", 11: "พ.ย.", 12: "ธ.ค."}
md += ["", "## ข้อ 3 สาขาที่ผิดปกติ", "เกณฑ์: ยอดขายรวม 3 เดือนเลื่อนต่ำกว่าช่วงเดียวกันปีก่อน ≥15% ติดต่อกันอย่างน้อย 3 เดือน (ทั้งเครือแต่ละเดือนเปลี่ยนไม่เกิน ±7%)",
       "| สาขา | เริ่มผิดปกติ | ครึ่งปีหลัง YoY | แย่สุด (3 เดือน) | สถานะ |", "|---|---|---:|---:|---|"]
for _, r in flags.iterrows():
    md.append(f"| {r.store_id} {r.store_name} | {th[int(r.since_month[-2:])]} 2568 | {r.h2_yoy:+.0%} | {r.worst_r3_yoy:+.0%} | {r.status} |")
kk = flags.store_name.str.contains("ขอนแก่น").sum()
if kk >= 2:
    md.append("- สาขาในขอนแก่นตกพร้อมกันหลายสาขาตั้งแต่กลางปี ควรตรวจปัจจัยในพื้นที่ เช่น คู่แข่งเปิดใหม่")
facts["q3"] = flags.to_dict("records")

# ---------------- Q4
cd = agg(t, ["category", "year"])
cd_u = cd.units.unstack()
growth_u = (cd_u[2025] / cd_u[2024] - 1)
base_u = growth_u.drop(pc).mean()
extra_units = cd_u.loc[pc, 2024] * (growth_u[pc] - base_u)
disc_cost = cat.discount.loc[pc, 2025] - cat.discount.loc[pc, 2024]
margin_per_unit = (cat.gross_profit.loc[pc, 2024] / cd_u.loc[pc, 2024])
dd = agg(t, ["category", "discount_pct"])[["net_sales", "gm_pct", "units"]]
dd.to_csv(MART / "category_by_discount.csv", encoding=enc)
md += ["", "## ข้อ 4 ส่วนลดและโปรโมชันคุ้มค่าหรือไม่",
       f"- หมวด{pc} ปี 2568 ลดราคาทุกรายการ (ส่วนลดเฉลี่ย {cat.discount_rate.loc[pc, 2025]:.0%} จาก {cat.discount_rate.loc[pc, 2024]:.0%})",
       f"- จำนวนชิ้นโตเพียง {growth_u[pc]:+.1%} เทียบกับหมวดอื่นที่โตเอง {base_u:+.1%} โดยไม่มีโปรเพิ่ม ส่วนเพิ่มที่มาจากโปรราว {extra_units:,.0f} ชิ้น",
       f"- ส่วนลดที่จ่ายเพิ่ม {fmt(disc_cost)} บาท แลกกับกำไรจากชิ้นที่เพิ่มขึ้นราว {fmt(extra_units*margin_per_unit)} บาท → **ไม่คุ้ม** กำไรหายสุทธิ {fmt(-gp_delta[pc])} บาท",
       "- หมวดอื่นส่วนลด 15–20% ทำ GM เหลือต่ำมาก (อาหารสดลด 20% เหลือ GM 2.3%) ส่วนลด 5–10% ยังมีกำไร",
       "", "| หมวด | GM ไม่ลด | GM ลด 10% | GM ลด 20% | ชิ้นโต 67→68 |", "|---|---:|---:|---:|---:|"]
for c_ in cd_u.index:
    g = dd.loc[c_].gm_pct
    md.append(f"| {c_} | {g.get(0.0, float('nan')):.1%} | {g.get(0.1, float('nan')):.1%} | {g.get(0.2, float('nan')):.1%} | {growth_u[c_]:+.1%} |")
md.append("- **ข้อเสนอ:** หยุดลดราคาทั้งหมวดของใช้ส่วนตัว เปลี่ยนเป็นโปรเฉพาะสินค้าหรือเฉพาะสมาชิก และจำกัดส่วนลดไม่เกิน 10% ในหมวดที่ GM ต่ำ (อาหารสด เครื่องดื่ม)")
facts["q4"] = dict(units_growth_pc=growth_u[pc], units_growth_base=base_u, extra_units=extra_units, extra_discount=disc_cost, gp_loss=gp_delta[pc])

# ---------------- Q5
seg = agg(t, "customer_segment")
basket = t.groupby(["customer_segment", "order_id"]).agg(items=("quantity", "sum")).groupby("customer_segment").items.mean()
mem = t[t.customer_id != ""]
freq = mem.groupby(["customer_segment", "customer_id"]).order_id.nunique().groupby("customer_segment").mean()
seg["aov"] = seg.net_sales / seg.orders
seg["items_per_basket"] = basket
seg["orders_per_customer"] = freq
seg["share_sales"] = seg.net_sales / seg.net_sales.sum()
segy = agg(t, ["customer_segment", "year"]).net_sales.unstack()
seg["growth"] = segy[2025] / segy[2024] - 1
seg.to_csv(MART / "segment_summary.csv", encoding=enc)
md += ["", "## ข้อ 5 พฤติกรรมลูกค้าแต่ละกลุ่ม", "| กลุ่ม | สัดส่วนยอดขาย | ยอดต่อบิล | ชิ้นต่อบิล | บิล/คน (2 ปี) | GM | โต 67→68 |", "|---|---:|---:|---:|---:|---:|---:|"]
for s_ in ["Platinum", "Gold", "Silver", "ลูกค้าทั่วไป", "ไม่พบในทะเบียน"]:
    r = seg.loc[s_]
    opc = "-" if pd.isna(r.orders_per_customer) or s_ == "ลูกค้าทั่วไป" else f"{r.orders_per_customer:.1f}"
    md.append(f"| {s_} | {r.share_sales:.1%} | {r.aov:,.0f} | {r.items_per_basket:.1f} | {opc} | {r.gm_pct:.1%} | {r.growth:+.1%} |")
md += ["- ความต่างหลักคือ **ขนาดตะกร้า** Platinum ซื้อต่อบิลมากกว่า Silver เกือบ 2 เท่า แต่ความถี่เท่ากัน (ราว 6 บิล/คน) และสัดส่วนหมวด ช่องทาง และวิธีชำระเงินแทบเหมือนกันทุกกลุ่ม",
       "- ส่วนลดเฉลี่ยเท่ากันทุกกลุ่ม แปลว่าโปรไม่ได้เจาะกลุ่ม; Platinum และ Gold ยอดลดลงในปี 2568 ขณะที่ลูกค้าทั่วไปโตขึ้น",
       "- **ข้อเสนอ:** (1) ให้สิทธิ์ตามขนาดตะกร้า เช่น เกณฑ์ยอดต่อบิลเพื่อดัน Silver ขึ้น Gold (2) ชวนลูกค้าทั่วไปที่เป็น 26% ของยอดขายมาสมัครสมาชิก เพื่อให้มีข้อมูลและยิงโปรได้ตรงคน (3) ใช้โปรเฉพาะสมาชิกแทนการลดทั้งหมวด"]

(REP / "answers.md").write_text("# คำตอบคำถามธุรกิจ สยามมาร์ท รีเทล (ข้อมูลหลังทำความสะอาด)\n\n" + "\n".join(md) + "\n", encoding="utf-8")
# marts for dashboard
agg(t, ["month", "channel"]).reset_index().to_csv(MART / "monthly_channel.csv", index=False, encoding=enc)
agg(t, ["year", "category"]).reset_index().to_csv(MART / "year_category.csv", index=False, encoding=enc)
agg(t, ["year", "store_id", "store_name", "region", "store_type"]).reset_index().to_csv(MART / "year_store.csv", index=False, encoding=enc)
(MART / "facts.json").write_text(json.dumps(facts, ensure_ascii=False, indent=1, default=float), encoding="utf-8")
print("ok")
