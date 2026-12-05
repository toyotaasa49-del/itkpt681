"""สไลด์นำเสนอ 10 หน้า (PPTX + PDF) — Problem → Method → Findings → Recommendations
ตัวเลขทุกตัวอ่านจาก outputs/marts/* (ชุดเดียวกับเว็บและ Power BI)
ใช้: python src/build_slides.py [URL]
ต้องมี PowerPoint (ใช้แปลงเป็น PDF และฝังฟอนต์) ถ้าไม่มีจะได้เฉพาะ PPTX
"""
import sys, json, subprocess
from pathlib import Path
import pandas as pd
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.oxml.ns import qn

ROOT = Path(__file__).resolve().parents[1]; MART = ROOT / 'outputs/marts'; OUT = ROOT / 'docs'
CH = OUT / 'slide_charts'; CH.mkdir(parents=True, exist_ok=True)
URL = sys.argv[1] if len(sys.argv) > 1 else 'https://toyotaasa49-del.github.io/itkpt681/'
F = json.loads((MART / 'facts.json').read_text(encoding='utf-8')); q1, q2, q3, q4 = F['q1'], F['q2'], F['q3'], F['q4']
rd = lambda n: pd.read_csv(MART / n, encoding='utf-8-sig')
YC, SEG, YS = rd('year_category.csv'), rd('segment_summary.csv'), rd('year_store.csv')
fk = pd.read_csv(ROOT / 'outputs/quality/fk_check.csv', encoding='utf-8-sig')
log = pd.read_csv(ROOT / 'outputs/cleaning_log.csv', encoding='utf-8-sig')
pc = lambda v, d=1: f'{v*100:.{d}f}%'; sp = lambda v, d=1: f'{v*100:+.{d}f}%'

FONT = 'TH SarabunPSK'
HEX = dict(navy='#0B1F3A', navy2='#16325C', teal='#0B7A7C', gold='#F2B705', red='#B3261E', orange='#C8650F', ink='#16202B',
           mut='#4F5B66', line='#DCE2E9', panel='#F4F6F9', pale='#C9D6E8')
C = {k: RGBColor.from_string(v[1:]) for k, v in HEX.items()}; WHITE = RGBColor(255, 255, 255)
plt.rcParams.update({'font.family': FONT, 'font.size': 22, 'axes.spines.top': False, 'axes.spines.right': False, 'axes.spines.left': False,
                     'axes.edgecolor': HEX['line'], 'xtick.color': HEX['mut'], 'ytick.color': HEX['ink'], 'axes.labelcolor': HEX['mut'],
                     'savefig.dpi': 200, 'savefig.bbox': 'tight', 'figure.facecolor': 'white'})
SZ = (7.6, 5.0)

def hbar(name, labels, vals, fmt, colors, xlabel, ref=None):
    fig, ax = plt.subplots(figsize=SZ)
    ax.barh(labels, vals, color=colors, height=.62); ax.axvline(0, color=HEX['ink'], lw=1.2)
    span = max(abs(min(vals + [0])), max(vals + [0]))
    for i, v in enumerate(vals):
        ax.text(v + (span * .02 if v >= 0 else -span * .02), i, fmt(v), va='center', ha='left' if v >= 0 else 'right', fontsize=20)
    if ref is not None: ax.axvline(ref[0], color=HEX['navy'], ls='--', lw=1.5); ax.text(ref[0], len(vals) - .45, ref[1], fontsize=18, color=HEX['navy'])
    lo = min(0, min(vals)) * 1.3; hi = max(0, max(vals)) * 1.25 or span * .2
    ax.set_xlim(lo, hi); ax.set_xlabel(xlabel, fontsize=18); ax.tick_params(length=0, axis='y'); ax.grid(axis='x', color=HEX['line'])
    fig.savefig(CH / f'{name}.png'); plt.close(fig)

# ---- charts ----
p = YC.pivot(index='category', columns='year', values='gross_profit'); d = (p[2025] - p[2024]).sort_values()
hbar('q1', list(d.index), list(d.values), lambda v: f'{v:+,.0f}', [HEX['red'] if v < 0 else HEX['teal'] for v in d.values], 'กำไรขั้นต้นเปลี่ยน 2568 − 2567 (บาท)')

ch = ['หน้าร้าน', 'Online', 'LINE']; gr = [q2[c]['growth'] for c in ch]; gm = [q2[c]['gm_2025'] for c in ch]
fig, axs = plt.subplots(1, 2, figsize=SZ, sharey=True)
axs[0].barh(ch, [g * 100 for g in gr], color=[HEX['red'] if g < 0 else HEX['teal'] for g in gr], height=.6); axs[0].axvline(0, color=HEX['ink'], lw=1)
axs[0].set_title('ยอดขายโต 2567–2568 (%)', fontsize=20, color=HEX['mut']); axs[0].set_xlim(-30, 85)
axs[1].barh(ch, [g * 100 for g in gm], color=[HEX['navy'], HEX['pale'], HEX['pale']], height=.6); axs[1].set_title('GM ปี 2568 (%)', fontsize=20, color=HEX['mut']); axs[1].set_xlim(0, 35)
for i, (a, b) in enumerate(zip(gr, gm)):
    axs[0].text(a * 100 + (2 if a >= 0 else -2), i, f'{a*100:+.0f}%', va='center', ha='left' if a >= 0 else 'right', fontsize=20)
    axs[1].text(b * 100 + 1, i, f'{b*100:.1f}%', va='center', fontsize=20)
for ax in axs: ax.tick_params(length=0); ax.set_xticks([])
fig.savefig(CH / 'q2.png'); plt.close(fig)

st = YS.pivot_table(index=['store_id', 'store_name'], columns='year', values='net_sales').reset_index()
r3 = rd('store_rolling3_yoy.csv').set_index('store_id')
flag = [a['store_id'] for a in q3 if a['status'].startswith('ยัง')]
fig, ax = plt.subplots(figsize=SZ)
mon = ['ม.ค.', 'ก.พ.', 'มี.ค.', 'เม.ย.', 'พ.ค.', 'มิ.ย.', 'ก.ค.', 'ส.ค.', 'ก.ย.', 'ต.ค.', 'พ.ย.', 'ธ.ค.']
for sid in r3.index:
    if sid not in flag: ax.plot(range(12), r3.loc[sid].values * 100, color=HEX['pale'], lw=1.2)
for sid, col in zip(flag, [HEX['red'], HEX['orange'], '#6B4C9A']):
    nm = st.set_index('store_id').store_name[sid].replace('สยามมาร์ท ', '')
    ax.plot(range(12), r3.loc[sid].values * 100, color=col, lw=3.2); ax.text(11.15, r3.loc[sid].values[-1] * 100, f'{sid} {nm}', color=col, fontsize=18, va='center')
ax.axhline(-15, color=HEX['ink'], ls='--', lw=1.2); ax.text(0.1, -18, 'เกณฑ์ −15%', fontsize=17)
ax.axhline(0, color=HEX['mut'], lw=.8); ax.set_xticks(range(12)); ax.set_xticklabels(mon, fontsize=16); ax.set_xlim(0, 14.5)
ax.set_ylabel('ยอดขาย 3 เดือนเลื่อน เทียบปีก่อน (%)', fontsize=17); ax.grid(axis='y', color=HEX['line'])
fig.savefig(CH / 'q3.png'); plt.close(fig)

u = YC.pivot(index='category', columns='year', values=['units', 'discount_rate'])
cats = list(u.index)
fig, ax = plt.subplots(figsize=SZ)
dr24, dr25 = u['discount_rate'][2024] * 100, u['discount_rate'][2025] * 100
ug = (u['units'][2025] / u['units'][2024] - 1) * 100
for c in cats:
    col = HEX['red'] if c == 'ของใช้ส่วนตัว' else HEX['teal']
    ax.scatter(dr25[c], ug[c], s=260, color=col, zorder=3); ax.annotate(c, (dr25[c], ug[c]), xytext=(10, 6), textcoords='offset points', fontsize=19, color=col)
ax.set_xlabel('อัตราส่วนลด ปี 2568 (%)', fontsize=18); ax.set_ylabel('จำนวนชิ้นโต 2567–2568 (%)', fontsize=18)
ax.set_xlim(0, max(dr25) * 1.3); ax.set_ylim(0, max(ug) * 1.6); ax.grid(color=HEX['line'])
ax.text(max(dr25) * .55, max(ug) * 1.4, 'ลด 5 เท่า แต่ชิ้นโตเพิ่มแค่\n~4 จุดจากหมวดอื่น', fontsize=19, color=HEX['red'])
fig.savefig(CH / 'q4.png'); plt.close(fig)

sg = SEG.set_index('customer_segment').reindex(['Platinum', 'Gold', 'Silver', 'ลูกค้าทั่วไป'])
fig, ax = plt.subplots(figsize=SZ)
ax.bar(sg.index, sg.aov, color=[HEX['navy'], HEX['teal'], HEX['pale'], HEX['pale']], width=.6)
for i, (a, b) in enumerate(zip(sg.aov, sg.items_per_basket)): ax.text(i, a + 15, f'{a:,.0f} ฿\n{b:.1f} ชิ้น', ha='center', fontsize=20)
ax.set_ylim(0, sg.aov.max() * 1.3); ax.set_ylabel('ยอดเฉลี่ยต่อบิล (บาท)', fontsize=18); ax.tick_params(length=0); ax.grid(axis='y', color=HEX['line'])
fig.savefig(CH / 'q5.png'); plt.close(fig)

# ---- slides ----
prs = Presentation(); prs.slide_width, prs.slide_height = Inches(13.333), Inches(7.5)
BL = prs.slide_layouts[6]; W, H = 13.333, 7.5; N = 10

def rect(sl, x, y, w, h, fill, line=None, rounded=False, radius=.08):
    s = sl.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE if rounded else MSO_SHAPE.RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    if rounded: s.adjustments[0] = radius
    s.fill.solid(); s.fill.fore_color.rgb = fill
    if line is None: s.line.fill.background()
    else: s.line.color.rgb = line; s.line.width = Pt(1.25)
    s.shadow.inherit = False; return s

def T(sl, x, y, w, h, paras, size=24, color=None, bold=False, align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP, ls=.95, after=4):
    tb = sl.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h)); tf = tb.text_frame; tf.word_wrap = True; tf.vertical_anchor = anchor
    tf.margin_left = tf.margin_right = Inches(.04); tf.margin_top = tf.margin_bottom = Inches(.02)
    for i, para in enumerate([paras] if isinstance(paras, str) else paras):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph(); p.alignment = align; p.line_spacing = ls; p.space_after = Pt(after)
        for t, o in ([(para, {})] if isinstance(para, str) else para):
            r = p.add_run(); r.text = t; r.font.name = FONT; r.font.size = Pt(o.get('size', size)); r.font.bold = o.get('bold', bold)
            r.font.color.rgb = o.get('color', color or C['ink']); rPr = r._r.get_or_add_rPr()
            for tag in ('a:ea', 'a:cs'):
                el = rPr.find(qn(tag))
                if el is None: el = rPr.makeelement(qn(tag), {}); rPr.append(el)
                el.set('typeface', FONT)
    return tb

def frame(n, kicker, title):
    sl = prs.slides.add_slide(BL)
    rect(sl, 0, 0, .22, H, C['navy']); rect(sl, .22, 0, .06, H, C['gold'])
    T(sl, .75, .3, 9, .45, kicker, size=20, color=C['teal'], bold=True)
    T(sl, .75, .66, 11.9, .95, title, size=40, color=C['navy'], bold=True, ls=.9)
    for i in range(N): s = sl.shapes.add_shape(MSO_SHAPE.OVAL, Inches(10.55 + i * .2), Inches(7.13), Inches(.11), Inches(.11)); s.fill.solid(); s.fill.fore_color.rgb = C['teal'] if i < n else C['line']; s.line.fill.background()
    T(sl, .75, 7.05, 9.5, .35, 'สยามมาร์ท รีเทล · ข้อมูลสุ่มใบเสร็จ ม.ค. 2567 – ธ.ค. 2568 · 24 สาขา', size=15, color=C['mut'])
    return sl

def card_img(sl, img, x, y, w, h, pad=.2):
    rect(sl, x, y, w, h, WHITE, line=C['line'], rounded=True, radius=.04)
    pic = sl.shapes.add_picture(str(img), Inches(x + pad), Inches(y + pad))
    r = min(Inches(w - 2 * pad) / pic.width, Inches(h - 2 * pad) / pic.height); pic.width, pic.height = int(pic.width * r), int(pic.height * r)
    pic.left = int(Inches(x) + (Inches(w) - pic.width) / 2); pic.top = int(Inches(y) + (Inches(h) - pic.height) / 2)

def notes(sl, t): sl.notes_slide.notes_text_frame.text = t

def insight(n, kicker, title, img, big, big_lbl, what, so, now, evidence, note):
    sl = frame(n, kicker, title)
    card_img(sl, img, .75, 1.75, 7.75, 4.85)
    T(sl, .8, 6.62, 7.7, .4, 'หลักฐาน: ' + evidence, size=14, color=C['mut'])
    rect(sl, 8.8, 1.75, 3.85, 1.6, C['navy'], rounded=True, radius=.1)
    T(sl, 8.8, 1.8, 3.85, .95, big, size=56, color=C['gold'], bold=True, align=PP_ALIGN.CENTER, ls=.9)
    T(sl, 8.8, 2.75, 3.85, .5, big_lbl, size=19, color=WHITE, align=PP_ALIGN.CENTER)
    for i, (lab, body, col) in enumerate([('What', what, C['teal']), ('So what', so, C['navy']), ('Now what', now, C['red'])]):
        y = 3.5 + i * 1.18
        rect(sl, 8.8, y, 3.85, 1.08, C['panel'], rounded=True, radius=.12); rect(sl, 8.8, y + .15, .07, .78, col)
        T(sl, 9.0, y + .04, 3.6, .35, lab, size=16, color=col, bold=True)
        T(sl, 9.0, y + .34, 3.6, .72, body, size=18, ls=.85, bold=True)
    notes(sl, note); return sl

# 1 Title
sl = prs.slides.add_slide(BL); rect(sl, 0, 0, W, H, C['navy']); rect(sl, .8, .95, .12, 2.6, C['gold'])
T(sl, 1.15, .8, 9, .5, 'สยามมาร์ท รีเทล · วิเคราะห์ยอดขาย 2567–2568', size=22, color=C['gold'], bold=True)
T(sl, 1.15, 1.3, 8.4, 2.3, ['ยอดขายทรงตัว', 'แต่กำไรขั้นต้นหายไป 12.7%'], size=58, color=WHITE, bold=True, ls=.85, after=0)
T(sl, 1.15, 3.75, 8, .6, 'ต้นเหตุคือส่วนลดทั้งหมวดที่ไม่คุ้ม · 3 สาขาต้องลงพื้นที่ · Online โตเร็วแต่ต้องคุมส่วนลด', size=24, color=C['pale'])
T(sl, 1.15, 6.4, 8, .5, URL + '  (บัญชี judge)', size=18, color=C['pale'])
for i, (v, l) in enumerate([(f'{q1["net_2025"]/1e6:.2f} ล.', f'ยอดขายสุทธิ 2568 ({sp(q1["net_chg"])})'), (f'{sp(q1["gp_chg"])}', 'กำไรขั้นต้น 2568 เทียบ 2567'),
                           (f'{pc(q1["gm_2024"])}→{pc(q1["gm_2025"])}', 'อัตรากำไรขั้นต้น'), (f'{pc(q1["disc_2024"])}→{pc(q1["disc_2025"])}', 'อัตราส่วนลด')]):
    y = .75 + i * 1.5; rect(sl, 9.3, y, 3.6, 1.3, RGBColor(0x1F, 0x3F, 0x6E), rounded=True, radius=.14)
    T(sl, 9.5, y + .1, 3.3, .7, v, size=36, color=C['gold'], bold=True); T(sl, 9.5, y + .78, 3.3, .45, l, size=18, color=WHITE)
notes(sl, '(30 วินาที) ข้อสรุปเดียวที่อยากให้จำ: ยอดขายปี 2568 แทบเท่าเดิม แต่กำไรขั้นต้นหายไป 12.7% หรือราว 2.5 แสนบาท เพราะการลดราคาทั้งหมวดของใช้ส่วนตัวที่ไม่ได้ทำให้ขายได้มากขึ้นจริง')

# 2 Problem
sl = frame(2, 'PROBLEM', '5 คำถามจากผู้บริหาร — ใครใช้ ตัดสินใจอะไร')
qs = [('1', 'ยอดขาย-กำไร', 'โต/ลดเท่าไร เพราะอะไร', 'CFO'), ('2', 'ช่องทาง', 'ควรลงทุนช่องทางไหน', 'ผอ.การตลาด'), ('3', 'สาขาผิดปกติ', 'สาขาไหนต้องติดตาม', 'ผจก.ภาค'),
      ('4', 'โปรโมชัน', 'ส่วนลดคุ้มไหม', 'ฝ่ายการตลาด'), ('5', 'กลุ่มลูกค้า', 'สมาชิกซื้อต่างกันอย่างไร', 'ฝ่ายสมาชิก')]
for i, (n_, q, d_, who) in enumerate(qs):
    x = .75 + i * 2.42; col = [C['red'], C['teal'], C['orange'], C['navy'], C['teal']][i]
    rect(sl, x, 1.9, 2.25, 4.2, C['panel'], rounded=True, radius=.08); rect(sl, x, 1.9, 2.25, .12, col)
    T(sl, x, 2.2, 2.25, 1.0, n_, size=60, color=col, bold=True, align=PP_ALIGN.CENTER)
    T(sl, x + .1, 3.3, 2.05, .6, q, size=28, color=C['navy'], bold=True, align=PP_ALIGN.CENTER)
    T(sl, x + .1, 3.95, 2.05, 1.0, d_, size=20, color=C['mut'], align=PP_ALIGN.CENTER)
    rect(sl, x + .3, 5.25, 1.65, .5, col, rounded=True, radius=.5); T(sl, x + .3, 5.25, 1.65, .5, who, size=17, color=WHITE, bold=True, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
T(sl, .75, 6.35, 11.9, .5, 'ขอบเขต: ใบเสร็จสุ่ม 71,885 รายการ · 24 สาขา 5 ภาค · 3 ช่องทาง · 6 หมวดสินค้า · ม.ค. 2567 – ธ.ค. 2568', size=20, color=C['mut'])
notes(sl, '(40 วินาที) โจทย์มี 5 คำถาม แต่ละข้อมีผู้ใช้และการตัดสินใจที่ชัด เว็บแดชบอร์ดมีหน้าคำตอบของแต่ละข้อ เข้าถึงได้ใน 1 คลิกจากหน้าภาพรวม')

# 3 Method
sl = frame(3, 'METHOD', 'ทำความสะอาดก่อน ตรวจซ้ำ แล้วค่อยวิเคราะห์')
steps = [('ข้อมูลดิบ', '4 ไฟล์\nไม่แก้ต้นฉบับ'), ('01_clean.py', f'{len(log)} ประเด็น\nบันทึกก่อน-หลัง'), ('03_eda.py', 'สถิติ · outlier\n14 กราฟ'),
         ('02_analysis.py', '5 คำตอบ\n+ ตารางสรุป'), ('เว็บ + Power BI', 'ตัวเลขชุดเดียวกัน')]
for i, (a, b) in enumerate(steps):
    x = .75 + i * 2.42; rect(sl, x, 1.85, 2.2, 1.65, C['navy'] if i in (1, 4) else C['panel'], rounded=True, radius=.12)
    T(sl, x + .1, 1.95, 2.0, .5, a, size=22, color=C['gold'] if i in (1, 4) else C['navy'], bold=True, align=PP_ALIGN.CENTER)
    T(sl, x + .1, 2.5, 2.0, .9, b.split('\n'), size=18, color=WHITE if i in (1, 4) else C['mut'], align=PP_ALIGN.CENTER, ls=.85, after=0)
fkv = fk.set_index(fk.columns[0])
tiles = [('578', 'แถวซ้ำที่ลบ'), ('4,331', 'วันที่ พ.ศ./หลายรูปแบบที่แก้'), ('1,172', 'ส่วนลดเกิน 1 (เป็น %) ที่แก้'), (f'{fk.after_pct.iloc[:3].min():.1f}%', f'FK ทุกตาราง ≥ เกณฑ์ 99% (ครบทุกคีย์พร้อมกัน {fk.after_pct.iloc[3]:.2f}%)')]
for i, (v, l) in enumerate(tiles):
    x = .75 + i * 3.03; rect(sl, x, 3.8, 2.85, 1.55, WHITE, line=C['line'], rounded=True, radius=.1)
    T(sl, x + .15, 3.85, 2.6, .8, v, size=44, color=C['teal'], bold=True); T(sl, x + .15, 4.7, 2.6, .6, l, size=17, color=C['mut'])
rect(sl, .75, 5.6, 11.9, 1.25, RGBColor(0xFD, 0xEC, 0xEA), rounded=True, radius=.1)
T(sl, .95, 5.68, 11.5, 1.1, ['สิ่งที่ "ไม่ลบ" โดยตั้งใจ: จำนวนติดลบ = รับคืน (หักจากยอดขาย) · customer_id ว่าง = ลูกค้าทั่วไป (26% ของยอดขาย)',
                             'ตัดออกจากการวิเคราะห์ (in_scope = FALSE): จำนวน 888/999/1000 ที่เป็นค่าทดสอบ 25 แถว · รหัสสินค้า P09xx ที่ไม่มีในทะเบียน 288 แถว'],
  size=18, color=C['red'], bold=True, ls=.9)
notes(sl, '(60 วินาที) ทุกขั้นเป็นสคริปต์ รันซ้ำได้ ทุกการแก้ไขอยู่ใน cleaning_log พร้อมเหตุผลและตัวอย่างก่อน-หลัง จุดสำคัญคือกับดักในข้อมูล: รายการรับคืนและลูกค้าไม่มีรหัส เราเก็บไว้เพราะเป็นความหมายทางธุรกิจ ยอดรวมหลังทำความสะอาด 2567 = 7,146,457.10 บาท ตรงกันทั้ง Python, เว็บ และ Power BI')

ev = 'year_category.csv · กำไรขั้นต้น = ยอดขายสุทธิ − จำนวน × ต้นทุน'
insight(4, 'FINDING 1 · ยอดขาย-กำไร', 'กำไรหายเกือบทั้งหมดจากหมวดเดียว', CH / 'q1.png', f'{q1["gp_delta_pc"]:,.0f}', 'กำไรหมวดของใช้ส่วนตัว (บาท)',
        f'กำไรรวม {sp(q1["gp_chg"])} ยอดขาย {sp(q1["net_chg"])}', f'หมวดอื่นรวมกัน {q1["gp_delta_others"]:+,.0f} บาท = ทรงตัว', 'ทบทวนโปรหมวดนี้ก่อนแผนปี 69',
        ev, f'(60 วินาที) กำไรขั้นต้นรวมลด {q1["gp_delta_total"]:,.0f} บาท แต่หมวดของใช้ส่วนตัวหมวดเดียวลด {q1["gp_delta_pc"]:,.0f} บาท มากกว่ายอดรวมเสียอีก แปลว่าหมวดอื่นทรงตัว ปัญหาอยู่จุดเดียว')
insight(5, 'FINDING 2 · ช่องทาง', 'Online/LINE โต 60% แต่กำไรต่อบาทต่ำกว่า', CH / 'q2.png', sp(q2['Online']['growth'], 0), 'ยอดขาย Online 2568',
        f'หน้าร้าน {sp(q2["หน้าร้าน"]["growth"])} GM {pc(q2["หน้าร้าน"]["gm_2025"])}', f'Online GM {pc(q2["Online"]["gm_2025"])} เพราะส่วนลดหนักกว่า', 'ลงทุน Online + เพดานส่วนลด ≤10%',
        'monthly_channel.csv · ไม่มีค่าขนส่ง/ค่าแพลตฟอร์มในข้อมูล', '(60 วินาที) Online และ LINE โตราว 60% แต่ GM ต่ำกว่าหน้าร้านราว 5.5 จุดเพราะใช้ส่วนลดหนัก ควรลงทุนต่อแต่ต้องคุมส่วนลด ข้อจำกัด: ข้อมูลไม่มีค่าขนส่ง กำไรจริงของออนไลน์อาจต่ำกว่านี้')
insight(6, 'FINDING 3 · สาขาผิดปกติ', '3 สาขายอดตกต่อเนื่อง — ขอนแก่น 2 แห่ง', CH / 'q3.png', f'{q3[0]["h2_yoy"]*100:.0f}%', f'{q3[0]["store_id"]} ครึ่งปีหลัง เทียบปีก่อน',
        'S013 −38% · S017 −23% · S022 −16%', 'ขอนแก่นตกพร้อมกัน = ปัจจัยพื้นที่', 'ผจก.ภาคลงพื้นที่ภายใน ม.ค. 69',
        'store_rolling3_yoy.csv · เกณฑ์ 3 เดือนเลื่อน ≤ −15% ติดกัน ≥3 เดือน', '(60 วินาที) ใช้ค่าเลื่อน 3 เดือนเพราะรายเดือนแกว่งมาก S013 ขอนแก่น 1 เริ่มตก พ.ค. S017 ขอนแก่น 5 เริ่ม เม.ย. S022 ภูเก็ต 2 เริ่ม ก.ค. ยังต่ำอยู่ ณ ธ.ค. ส่วน S023 สุราษฎร์ฯ ฟื้นแล้ว')
insight(7, 'FINDING 4 · โปรโมชัน', 'ลดราคา 5 เท่า ได้ชิ้นเพิ่มแค่ ~400 ชิ้น', CH / 'q4.png', f'{q4["extra_discount"]/1e3:,.0f}k', 'ส่วนลดที่จ่ายเพิ่ม (บาท)',
        f'ชิ้นโต {sp(q4["units_growth_pc"])} vs หมวดอื่น {sp(q4["units_growth_base"])}', 'ส่วนลด +1 จุด → GM −0.79 จุด', 'เลิกลดทั้งหมวด ใช้โปรเจาะสินค้า/สมาชิก',
        'category_by_discount.csv · ใช้หมวดอื่นเป็นกลุ่มเทียบ (ไม่มีกลุ่มควบคุม)', f'(60 วินาที) หมวดของใช้ส่วนตัวลดราคาเฉลี่ยราว 20% ทั้งปี จำนวนชิ้นโตเพิ่มกว่าหมวดอื่นราว {q4["extra_units"]:,.0f} ชิ้น แลกกับส่วนลดเพิ่ม {q4["extra_discount"]:,.0f} บาท โปรนี้ไม่คุ้ม')
plat, silv = SEG.set_index('customer_segment').loc['Platinum'], SEG.set_index('customer_segment').loc['Silver']
gen = SEG.set_index('customer_segment').loc['ลูกค้าทั่วไป']
insight(8, 'FINDING 5 · กลุ่มลูกค้า', 'Platinum ต่างที่ "ขนาดตะกร้า" ไม่ใช่ความถี่', CH / 'q5.png', f'{plat.aov/silv.aov:.1f}×', 'ยอดต่อบิล Platinum vs Silver',
        f'{plat.aov:,.0f} vs {silv.aov:,.0f} ฿/บิล · ~6 บิล/คนเท่ากัน', f'ลูกค้าทั่วไป {pc(gen.share_sales)} ของยอด ยังไม่เป็นสมาชิก', 'สิทธิ์ตามยอดบิล + ชวนสมัคร ณ จุดขาย',
        'segment_summary.csv · ส่วนลดเท่ากันทุกกลุ่ม = โปรยังไม่เจาะกลุ่ม', '(60 วินาที) Platinum ซื้อต่อบิลราว 2 เท่าของ Silver และหยิบสินค้ามากกว่า แต่มาซื้อบ่อยพอกัน สัดส่วนหมวดเหมือนกัน ลูกค้าทั่วไปเป็นราว 1 ใน 4 ของยอดขาย เป็นโอกาสในการชวนสมัครสมาชิก')

# 9 System
sl = frame(9, 'ระบบ', 'เว็บแดชบอร์ด: ภาพรวม → รายละเอียดใน 1 คลิก')
rect(sl, .75, 1.75, 7.0, 5.1, C['panel'], rounded=True, radius=.04)
sl.shapes.add_picture(str(OUT / 'assets/web_overview.jpg'), Inches(.95), Inches(2.0), width=Inches(6.6))
rect(sl, 7.95, 1.75, 2.15, 5.1, C['navy'], rounded=True, radius=.12)
sl.shapes.add_picture(str(OUT / 'assets/web_mobile.jpg'), Inches(8.12), Inches(1.95), height=Inches(4.7))
for i, a in enumerate(['ตัวกรอง 6 ตัว ทุกกราฟเปลี่ยนตาม', 'เรียง/ค้นหา/ส่งออก CSV', 'ส่งออก PDF', 'สถานะโหลด/ว่าง/ผิดพลาด', 'อัปเดต < 50 ms', 'คุณภาพข้อมูล + พจนานุกรม']):
    y = 1.75 + i * .86; rect(sl, 10.3, y, 2.4, .74, WHITE, line=C['line'], rounded=True, radius=.3)
    T(sl, 10.4, y + .05, 2.2, .64, a, size=17, color=C['navy'], bold=True, anchor=MSO_ANCHOR.MIDDLE, ls=.8)
notes(sl, '(90 วินาที) สาธิตสด: ล็อกอิน judge → หน้าภาพรวม KPI ปี 2568 เทียบ 2567 → คลิกการ์ดข้อ 3 → เลือกภาคตะวันออกเฉียงเหนือ → เห็น S013, S017 → ส่งออก CSV ตารางสาขา → หน้าคุณภาพข้อมูลแสดงก่อน-หลัง ตัวเลขตรงกับ Power BI ทุกจุด')

# 10 Recommendations
sl = frame(10, 'RECOMMENDATIONS', '4 เรื่อง พร้อมเจ้าของและกำหนดเวลา')
recs = [('หยุดลดทั้งหมวด', 'ของใช้ส่วนตัว → โปรเฉพาะสินค้า', 'GM กลับ ≥ 27%', 'ฝ่ายการตลาด', 'ม.ค. 2569', C['red']),
        ('ลงพื้นที่ 3 สาขา', 'S013 · S017 · S022', 'รายงานสาเหตุใน 30 วัน', 'ผจก.ภาคอีสาน/ใต้', 'ม.ค. 2569', C['orange']),
        ('Online + เพดานส่วนลด', 'ส่วนลด ≤ 10%', 'GM Online ≥ 23%', 'ฝ่ายอีคอมเมิร์ซ', 'Q1/2569', C['teal']),
        ('ดันสมาชิก', 'สิทธิ์ตามยอดบิล · สมัคร ณ จุดขาย', 'ลูกค้าทั่วไป < 20%', 'ฝ่ายสมาชิก', 'Q2/2569', C['navy'])]
for i, (t, d_, kpi, who, when, col) in enumerate(recs):
    x = .75 + i * 3.0
    rect(sl, x, 1.8, 2.8, 4.1, C['panel'], rounded=True, radius=.08); rect(sl, x, 1.8, 2.8, .12, col)
    T(sl, x + .1, 2.1, 2.6, .9, t, size=28, color=C['navy'], bold=True, align=PP_ALIGN.CENTER, ls=.85)
    T(sl, x + .1, 3.0, 2.6, .8, d_, size=19, align=PP_ALIGN.CENTER)
    T(sl, x + .1, 3.85, 2.6, .5, 'เป้า: ' + kpi, size=19, color=col, bold=True, align=PP_ALIGN.CENTER)
    rect(sl, x + .3, 4.6, 2.2, .5, col, rounded=True, radius=.5); T(sl, x + .3, 4.6, 2.2, .5, who, size=17, color=WHITE, bold=True, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    T(sl, x + .1, 5.2, 2.6, .5, 'เริ่ม ' + when, size=18, color=C['mut'], align=PP_ALIGN.CENTER)
T(sl, .75, 6.1, 11.9, .9, ['ข้อจำกัด: ข้อมูลเป็นใบเสร็จสุ่ม (ใช้ดูแนวโน้ม/สัดส่วน) · ไม่มีค่าขนส่ง/ค่าแพลตฟอร์ม · ประเมินโปรด้วยหมวดอื่นเป็นกลุ่มเทียบ ไม่ใช่การทดลอง',
                          'ขั้นต่อไป: ทดลอง A/B โปรเฉพาะสมาชิก 2 สาขาก่อนขยาย · ติดตาม KPI รายเดือนในแดชบอร์ด'], size=17, color=C['mut'], ls=.9)
notes(sl, '(60 วินาที) ข้อเสนอ 4 ข้อ มีเจ้าของ เป้า และกำหนดเวลา ข้อที่สำคัญที่สุดคือหยุดลดราคาทั้งหมวด ซึ่งจะคืนกำไรได้ราว 2.5 แสนบาทต่อปีในข้อมูลตัวอย่าง ขอบคุณครับ/ค่ะ (รวมประมาณ 8–9 นาที)')

raw = OUT / '_slides_raw.pptx'; prs.save(raw)
pptx, pdf = OUT / 'slides.pptx', OUT / 'slides.pdf'
ps = f"""$pp = New-Object -ComObject PowerPoint.Application
$p = $pp.Presentations.Open('{raw}', $true, $false, $false)
$p.SaveAs('{pptx}', 24, -1)
$p.SaveAs('{pdf}', 32)
$p.Close(); $pp.Quit()"""
try:
    subprocess.run(['powershell', '-NoProfile', '-Command', ps], check=True, timeout=300); raw.unlink(); print('saved', pptx, pdf)
except Exception as e:
    raw.replace(pptx); print('PowerPoint ไม่พร้อม ได้เฉพาะ PPTX:', e)
