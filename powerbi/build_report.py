"""
build_report.py — สร้างหน้ารายงาน Power BI (PBIR) 5 หน้า ตอบคำถามธุรกิจ 5 ข้อ
ใช้กับโมเดลที่สร้างผ่าน Power BI MCP (ตาราง fact_sales, dim_*, Date, _Measures)

ขั้นตอน:
  1. Power BI Desktop: Save as  C:\\itkpt681\\powerbi\\itkpt681.pbip  แล้ว "ปิด" Power BI Desktop
  2. python powerbi/build_report.py
  3. เปิด itkpt681.pbip ใหม่

สคริปต์เขียนทับเฉพาะโฟลเดอร์หน้า q1..q5 และ pages.json; หน้าที่ว่าง (ไม่มี visual) จะถูกลบ
ข้อความสรุปอ่านจาก outputs/marts/facts.json (สร้างโดย src/02_analysis.py)
"""
import json, shutil, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPORT = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "powerbi/itkpt681.Report"
PAGES = REPORT / "definition/pages"
if not PAGES.parent.exists():
    sys.exit(f"ไม่พบ {PAGES.parent} — ต้อง Save as PBIP ใน Power BI Desktop ก่อน")

F = json.loads((ROOT / "outputs/marts/facts.json").read_text(encoding="utf-8"))
SCH = "https://developer.microsoft.com/json-schemas/fabric/item/report/definition"
INK, MUTED, ACCENT, BAD = "#101418", "#4F5B66", "#1F6FB2", "#C0392B"

# ---------------------------------------------------------------- helpers
lit = lambda v: {"expr": {"Literal": {"Value": v}}}
def hide(*keys): return {k: [{"properties": {"show": lit("false")}}] for k in keys}
def title(text): return {"title": [{"properties": {"show": lit("true"), "text": lit(f"'{text}'"), "fontSize": lit("11D")}}]}

def M(name, label=None):
    p = {"field": {"Measure": {"Expression": {"SourceRef": {"Entity": "_Measures"}}, "Property": name}},
         "queryRef": f"_Measures.{name}", "nativeQueryRef": name}
    if label: p["displayName"] = label
    return p

def C(table, col, label=None):
    p = {"field": {"Column": {"Expression": {"SourceRef": {"Entity": table}}, "Property": col}},
         "queryRef": f"{table}.{col}", "nativeQueryRef": col, "active": True}
    if label: p["displayName"] = label
    return p

class Page:
    def __init__(self, name, display):
        self.name, self.display, self.visuals, self.z = name, display, [], 0
    def add(self, vid, x, y, w, h, visual, container=None):
        self.z += 100
        self.visuals.append({"$schema": f"{SCH}/visualContainer/2.4.0/schema.json", "name": vid,
            "position": {"x": x, "y": y, "z": self.z, "width": w, "height": h, "tabOrder": self.z},
            "visual": {**visual, "visualContainerObjects": container or {}}})
    def text(self, vid, x, y, w, h, lines, size=11, color=INK, bold=False):
        paras = [{"textRuns": [{"value": ln, "textStyle": {"fontSize": f"{size}pt", "color": color,
                  **({"fontWeight": "bold"} if bold else {})}}]} for ln in lines]
        self.add(vid, x, y, w, h, {"visualType": "textbox", "objects": {"general": [{"properties": {"paragraphs": paras}}]}},
                 hide("background", "border", "dropShadow", "title"))
    def card(self, vid, x, y, measure, label):
        self.add(vid, x, y, 190, 90, {"visualType": "card", "query": {"queryState": {"Values": {"projections": [M(measure, label)]}}},
                 "objects": {"labels": [{"properties": {"fontSize": lit("20D"), "color": {"solid": {"color": lit(f"'{INK}'")}}}}],
                             "categoryLabels": [{"properties": {"show": lit("true"), "fontSize": lit("9D")}}]}},
                 {"border": [{"properties": {"show": lit("true"), "color": {"solid": {"color": lit("'#E1E5EA'")}}, "radius": lit("6D")}}]})
    def slicer(self, vid, x, y, w, h, table, col, label):
        self.add(vid, x, y, w, h, {"visualType": "slicer", "query": {"queryState": {"Values": {"projections": [C(table, col, label)]}}},
                 "objects": {"data": [{"properties": {"mode": lit("'Basic'")}}],
                             "general": [{"properties": {"orientation": lit("1D")}}],
                             "header": [{"properties": {"show": lit("true"), "text": lit(f"'{label}'")}}]}})
    def chart(self, vid, x, y, w, h, vtype, cat, ys, ttl, series=None, sort_measure=None):
        qs = {"Category": {"projections": [cat]}, "Y": {"projections": ys}}
        if series: qs["Series"] = {"projections": [series]}
        q = {"queryState": qs}
        if sort_measure:
            q["sortDefinition"] = {"sort": [{"field": sort_measure["field"], "direction": "Descending"}], "isDefaultSort": True}
        self.add(vid, x, y, w, h, {"visualType": vtype, "query": q,
                 "objects": {"labels": [{"properties": {"show": lit("true" if vtype != "lineChart" else "false")}}],
                             "legend": [{"properties": {"show": lit("true" if (series or len(ys) > 1) else "false"), "position": lit("'Top'")}}]}},
                 title(ttl))
    def table(self, vid, x, y, w, h, cols, ttl, vtype="tableEx", rows=None, columns=None):
        if vtype == "pivotTable":
            qs = {"Rows": {"projections": rows}, "Columns": {"projections": columns}, "Values": {"projections": cols}}
        else:
            qs = {"Values": {"projections": cols}}
        self.add(vid, x, y, w, h, {"visualType": vtype, "query": {"queryState": qs},
                 "objects": {"grid": [{"properties": {"textSize": lit("10D")}}]}}, title(ttl))
    def nav(self):
        self.add("navigator", 900, 8, 364, 36, {"visualType": "pageNavigator", "objects": {}},
                 hide("background", "border", "dropShadow", "title"))

pct = lambda v: f"{v*100:+.1f}%"
money = lambda v: f"{v:,.0f}"
q1, q2, q4 = F["q1"], F["q2"], F["q4"]
note = "ข้อมูลสุ่มตัวอย่างใบเสร็จ ใช้ดูแนวโน้มและสัดส่วน ไม่ใช่ยอดขายจริงทั้งบริษัท"

# ---------------------------------------------------------------- Q1 overview
p1 = Page("q1overview", "1 ภาพรวมยอดขาย-กำไร")
p1.text("t_title", 16, 8, 860, 40, ["สยามมาร์ท รีเทล: ยอดขายทรงตัว แต่กำไรขั้นต้นลดลง"], 18, bold=True)
p1.text("t_sub", 16, 44, 860, 24, [note], 9, MUTED)
p1.nav()
p1.slicer("s_year", 16, 76, 300, 60, "Date", "Year", "ปี")
for i, (m, lab) in enumerate([("Net Sales", "ยอดขายสุทธิ (บาท)"), ("Net Sales YoY %", "ยอดขาย YoY"), ("Gross Profit", "กำไรขั้นต้น (บาท)"),
                               ("Gross Profit YoY %", "กำไร YoY"), ("GM %", "อัตรากำไรขั้นต้น"), ("Discount Rate", "อัตราส่วนลด")]):
    p1.card(f"c{i}", 16 + i * 208, 146, m, lab)
p1.chart("ch_trend", 16, 250, 620, 300, "lineChart", C("Date", "YearMonth", "เดือน"),
         [M("Net Sales", "ยอดขายสุทธิ"), M("Gross Profit", "กำไรขั้นต้น")], "ยอดขายสุทธิและกำไรขั้นต้นรายเดือน")
p1.chart("ch_cat", 652, 250, 612, 300, "clusteredBarChart", C("dim_product", "category", "หมวด"),
         [M("Gross Profit", "กำไรขั้นต้น")], "กำไรขั้นต้นตามหมวด เทียบปี", series=C("Date", "Year", "ปี"))
p1.text("t_insight", 16, 560, 1248, 150, [
    "สรุป",
    f"• ยอดขายสุทธิ 2568 {money(q1['net_2025'])} บาท ({pct(q1['net_chg'])}) แต่กำไรขั้นต้น {money(q1['gp_2025'])} บาท ({pct(q1['gp_chg'])}); อัตรากำไร {q1['gm_2024']:.1%} → {q1['gm_2025']:.1%}",
    f"• สาเหตุหลัก: หมวดของใช้ส่วนตัวกำไรหายไป {money(-q1['gp_delta_pc'])} บาท มากกว่ากำไรที่ลดลงทั้งบริษัท ({money(-q1['gp_delta_total'])}); หมวดอื่นรวมกัน {q1['gp_delta_others']:+,.0f} บาท",
    f"• ส่วนลดเฉลี่ยเพิ่มจาก {q1['disc_2024']:.1%} เป็น {q1['disc_2025']:.1%} ของยอดขายก่อนลด"], 11)

# ---------------------------------------------------------------- Q2 channels
p2 = Page("q2channel", "2 ช่องทางขาย")
p2.text("t_title", 16, 8, 860, 40, ["ช่องทางไหนควรลงทุนเพิ่ม: โตเร็ว vs อัตรากำไร"], 18, bold=True)
p2.nav()
p2.slicer("s_year", 16, 56, 300, 60, "Date", "Year", "ปี")
p2.table("tb_ch", 16, 126, 760, 190, [C("fact_sales", "channel", "ช่องทาง"), M("Net Sales", "ยอดขายสุทธิ"), M("Net Sales YoY %", "โต YoY"),
         M("Gross Profit", "กำไรขั้นต้น"), M("GM %", "GM %"), M("Discount Rate", "ส่วนลด"), M("Share of Sales", "สัดส่วนยอดขาย")], "ผลงานแต่ละช่องทาง")
p2.chart("ch_gm", 792, 126, 472, 190, "clusteredColumnChart", C("fact_sales", "channel", "ช่องทาง"), [M("GM %", "GM %")],
         "อัตรากำไรขั้นต้นตามช่องทาง", series=C("Date", "Year", "ปี"))
p2.chart("ch_trend", 16, 326, 1248, 230, "lineChart", C("Date", "YearMonth", "เดือน"), [M("Net Sales", "ยอดขายสุทธิ")],
         "ยอดขายรายเดือนแยกช่องทาง", series=C("fact_sales", "channel", "ช่องทาง"))
on, ln, st = q2["Online"], q2["LINE"], q2["หน้าร้าน"]
p2.text("t_insight", 16, 566, 1248, 145, [
    "ข้อเสนอ: ลงทุนเพิ่มใน Online พร้อมคุมส่วนลด",
    f"• Online โต {pct(on['growth'])} เพิ่มกำไรขั้นต้น {on['gp_add']:+,.0f} บาท มากที่สุด แต่ GM {on['gm_2025']:.1%} ต่ำกว่าหน้าร้าน ({st['gm_2025']:.1%}) เพราะส่วนลดหนักกว่า",
    f"• LINE โต {pct(ln['growth'])} ฐานเล็ก เหมาะเป็นช่องทางสื่อสารกับสมาชิก; หน้าร้าน {pct(st['growth'])} อาจเป็นการย้ายช่องทาง",
    "• ข้อควรระวัง: ไม่มีค่าขนส่ง/ค่าแพลตฟอร์มในข้อมูล กำไรจริงของออนไลน์จะต่ำกว่าที่เห็น"], 11)

# ---------------------------------------------------------------- Q3 stores
p3 = Page("q3store", "3 สาขาผิดปกติ")
p3.text("t_title", 16, 8, 860, 40, ["สาขาที่ผู้จัดการภาคควรติดตาม"], 18, bold=True)
p3.text("t_rule", 16, 44, 860, 24, ["เกณฑ์: ยอดขาย 3 เดือนล่าสุดต่ำกว่าช่วงเดียวกันปีก่อน ≥15% ติดกัน 3 เดือน (ค่าในตาราง = ณ เดือนสุดท้ายที่เลือก)"], 9, MUTED)
p3.nav()
p3.slicer("s_region", 16, 76, 620, 60, "dim_store", "region", "ภาค")
p3.table("tb_store", 16, 146, 620, 410, [C("dim_store", "store_id", "รหัส"), C("dim_store", "store_name", "สาขา"),
         M("Net Sales", "ยอดขาย"), M("Net Sales YoY %", "YoY"), M("Store 3M YoY %", "3 เดือนล่าสุด YoY")], "สาขาทั้งหมด (ทั้งช่วง: YoY = 2568 เทียบ 2567)")
p3.table("pv_store", 652, 76, 612, 480, [M("Store 3M YoY %", "3M YoY")], "3 เดือนเลื่อน YoY รายเดือน ปี 2568", vtype="pivotTable",
         rows=[C("dim_store", "store_name", "สาขา")], columns=[C("Date", "YearMonth", "เดือน")])
alerts = F["q3"]
th = {1: "ม.ค.", 2: "ก.พ.", 3: "มี.ค.", 4: "เม.ย.", 5: "พ.ค.", 6: "มิ.ย.", 7: "ก.ค.", 8: "ส.ค.", 9: "ก.ย.", 10: "ต.ค.", 11: "พ.ย.", 12: "ธ.ค."}
p3.text("t_insight", 16, 566, 1248, 145, ["สาขาที่ต้องติดตาม"] + [
    f"• {a['store_id']} {a['store_name']}: เริ่ม {th[int(a['since_month'][-2:])]} 2568, ครึ่งปีหลัง {pct(a['h2_yoy'])}, แย่สุด {pct(a['worst_r3_yoy'])} ({a['status']})"
    for a in alerts] + ["• ขอนแก่น 2 สาขาตกพร้อมกันกลางปี: ตรวจปัจจัยในพื้นที่ เช่น คู่แข่งเปิดใหม่"], 11)

# ---------------------------------------------------------------- Q4 promotions
p4 = Page("q4promo", "4 ส่วนลดและโปรโมชัน")
p4.text("t_title", 16, 8, 860, 40, ["ส่วนลดคุ้มค่าหรือไม่ แยกตามหมวดสินค้า"], 18, bold=True)
p4.nav()
p4.slicer("s_year", 16, 56, 300, 60, "Date", "Year", "ปี")
p4.chart("ch_disc", 16, 126, 620, 240, "clusteredBarChart", C("dim_product", "category", "หมวด"), [M("Discount Rate", "อัตราส่วนลด")],
         "อัตราส่วนลดตามหมวด เทียบปี", series=C("Date", "Year", "ปี"))
p4.table("tb_cat", 652, 126, 612, 240, [C("dim_product", "category", "หมวด"), M("Discount Rate", "ส่วนลด"), M("GM %", "GM %"),
         M("Units", "ชิ้น"), M("Gross Profit", "กำไร"), M("Gross Profit YoY %", "กำไร YoY")], "ผลต่อหมวดสินค้า")
p4.table("pv_disc", 16, 376, 1248, 180, [M("GM %", "GM %")], "GM % ตามระดับส่วนลด (คอลัมน์ = discount_pct)", vtype="pivotTable",
         rows=[C("dim_product", "category", "หมวด")], columns=[C("fact_sales", "discount_pct", "ส่วนลด")])
p4.text("t_insight", 16, 566, 1248, 145, [
    "ผล: โปรหมวดของใช้ส่วนตัวไม่คุ้ม",
    f"• ปี 2568 ลดราคาทุกรายการ (~20%) แต่จำนวนชิ้นโตเพียง {pct(q4['units_growth_pc'])} เทียบหมวดอื่นที่โตเอง {pct(q4['units_growth_base'])} (ส่วนเพิ่มราว {q4['extra_units']:,.0f} ชิ้น)",
    f"• จ่ายส่วนลดเพิ่ม {money(q4['extra_discount'])} บาท กำไรหมวดนี้หายสุทธิ {money(-q4['gp_loss'])} บาท",
    "• ข้อเสนอ: เลิกลดทั้งหมวด ใช้โปรเฉพาะสินค้า/เฉพาะสมาชิก และจำกัดส่วนลด ≤10% ในหมวด GM ต่ำ (อาหารสด เครื่องดื่ม)"], 11)

# ---------------------------------------------------------------- Q5 customers
p5 = Page("q5customer", "5 กลุ่มลูกค้า")
p5.text("t_title", 16, 8, 860, 40, ["ลูกค้าแต่ละกลุ่มซื้อต่างกันอย่างไร"], 18, bold=True)
p5.nav()
p5.slicer("s_year", 16, 56, 300, 60, "Date", "Year", "ปี")
p5.slicer("s_channel", 332, 56, 400, 60, "fact_sales", "channel", "ช่องทาง")
p5.table("tb_seg", 16, 126, 760, 220, [C("fact_sales", "customer_segment", "กลุ่มลูกค้า"), M("Share of Sales", "สัดส่วนยอดขาย"),
         M("Avg Order Value", "ยอดต่อบิล"), M("Items per Basket", "ชิ้นต่อบิล"), M("Orders", "บิล"), M("GM %", "GM %"),
         M("Discount Rate", "ส่วนลด"), M("Net Sales YoY %", "โต YoY")], "เปรียบเทียบกลุ่มลูกค้า")
p5.chart("ch_aov", 792, 126, 472, 220, "clusteredColumnChart", C("fact_sales", "customer_segment", "กลุ่ม"), [M("Avg Order Value", "ยอดต่อบิล")],
         "ยอดต่อบิลตามกลุ่ม", sort_measure=M("Avg Order Value"))
p5.table("pv_cat", 16, 356, 1248, 200, [M("Share of Sales", "สัดส่วน")], "สัดส่วนหมวดสินค้าในแต่ละกลุ่ม", vtype="pivotTable",
         rows=[C("fact_sales", "customer_segment", "กลุ่ม")], columns=[C("dim_product", "category", "หมวด")])
p5.text("t_insight", 16, 566, 1248, 145, [
    "ข้อค้นพบและการใช้งาน",
    "• ความต่างหลักคือขนาดตะกร้า: Platinum ~10.5 ชิ้น/บิล (863 บาท) vs Silver ~5.5 ชิ้น (464 บาท) แต่ความถี่ ช่องทาง หมวดสินค้า แทบเท่ากัน",
    "• ส่วนลดเท่ากันทุกกลุ่ม = โปรไม่ได้เจาะกลุ่ม; Platinum/Gold ยอดลดลงในปี 2568",
    "• ใช้: ให้สิทธิ์ตามยอดต่อบิลเพื่อดัน Silver → Gold, ชวนลูกค้าทั่วไป (26% ของยอดขาย) สมัครสมาชิก, ใช้โปรเฉพาะสมาชิกแทนลดทั้งหมวด"], 11)

# ---------------------------------------------------------------- write
pages = [p1, p2, p3, p4, p5]
dump = lambda path, obj: (path.parent.mkdir(parents=True, exist_ok=True),
                          path.write_text(json.dumps(obj, ensure_ascii=False, indent=2), encoding="utf-8"))
# ลบหน้าว่างเริ่มต้นของ Desktop (ไม่มี visual)
for d in PAGES.iterdir() if PAGES.exists() else []:
    if d.is_dir() and d.name not in {p.name for p in pages} and not (d / "visuals").exists():
        shutil.rmtree(d); print("ลบหน้าว่าง", d.name)
for p in pages:
    d = PAGES / p.name
    if d.exists(): shutil.rmtree(d)
    dump(d / "page.json", {"$schema": f"{SCH}/page/2.0.0/schema.json", "name": p.name, "displayName": p.display,
                           "displayOption": "FitToPage", "height": 720, "width": 1280})
    for v in p.visuals:
        dump(d / "visuals" / v["name"] / "visual.json", v)
others = [d.name for d in PAGES.iterdir() if d.is_dir() and d.name not in {p.name for p in pages}]
dump(PAGES / "pages.json", {"$schema": f"{SCH}/pagesMetadata/1.0.0/schema.json",
                            "pageOrder": [p.name for p in pages] + others, "activePageName": pages[0].name})
print(f"เขียน {len(pages)} หน้า, {sum(len(p.visuals) for p in pages)} visuals -> {PAGES}")
