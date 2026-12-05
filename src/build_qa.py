"""เตรียมนำเสนอ: สคริปต์พูด 1 หน้า + คำถาม-คำตอบที่กรรมการน่าจะถาม (PDF)
ใช้: python src/build_qa.py   (ต้องมี Chrome หรือ Edge)
"""
import json, subprocess
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]; OUT = ROOT / 'docs'
F = json.loads((ROOT / 'outputs/marts/facts.json').read_text(encoding='utf-8')); q1, q2, q3, q4 = F['q1'], F['q2'], F['q3'], F['q4']
SEG = pd.read_csv(ROOT / 'outputs/marts/segment_summary.csv', encoding='utf-8-sig').set_index('customer_segment')
t = pd.read_csv(ROOT / 'outputs/clean/fact_sales.csv', dtype={'customer_id': str}); s = t[t.in_scope]
ret_rows, ret_net = int(s.is_return.sum()), s[s.is_return].net_sales.sum()
gen_rows = int(s.customer_id.isna().sum())
BR = next(b for b in [r'C:\Program Files\Google\Chrome\Application\chrome.exe', r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe'] if Path(b).exists())
pc = lambda v, d=1: f'{v*100:.1f}%'

script = [
    ('1', 'เปิด', '0:30', f'ยอดขายปี 2568 แทบเท่าเดิม ({q1["net_chg"]*100:+.1f}%) แต่กำไรขั้นต้นหาย {abs(q1["gp_chg"])*100:.1f}% — วันนี้จะบอกว่าหายเพราะอะไร และแก้อย่างไร'),
    ('2', 'โจทย์', '0:40', '5 คำถาม แต่ละข้อมีเจ้าของการตัดสินใจชัดเจน (CFO, การตลาด, ผจก.ภาค, ฝ่ายสมาชิก)'),
    ('3', 'วิธีทำ', '1:00', 'ทุกขั้นเป็นสคริปต์รันซ้ำได้ · แก้ 24 ประเด็นบันทึกก่อน-หลัง · กับดัก: รับคืนและลูกค้าไม่มีรหัส "เก็บไว้" · ยอดตรงกันทั้ง Python/เว็บ/Power BI'),
    ('4', 'ข้อ 1', '1:00', f'กำไรหาย {q1["gp_delta_total"]:,.0f} บาท แต่ของใช้ส่วนตัวหมวดเดียว {q1["gp_delta_pc"]:,.0f} — มากกว่ายอดรวม หมวดอื่นทรงตัว'),
    ('5', 'ข้อ 2', '0:50', f'Online {q2["Online"]["growth"]*100:+.0f}% LINE {q2["LINE"]["growth"]*100:+.0f}% แต่ GM ต่ำกว่าหน้าร้าน ~5.5 จุด → ลงทุนต่อพร้อมเพดานส่วนลด'),
    ('6', 'ข้อ 3', '0:50', 'S013 ขอนแก่น 1 (−38%), S017 ขอนแก่น 5 (−23%), S022 ภูเก็ต 2 (−16%) ยังต่ำ ณ ธ.ค. · ขอนแก่นตกพร้อมกัน = ปัจจัยพื้นที่'),
    ('7', 'ข้อ 4', '0:50', f'ส่วนลดเพิ่ม {q4["extra_discount"]:,.0f} บาท ได้ชิ้นเพิ่มแค่ ~{q4["extra_units"]:,.0f} ชิ้น → โปรไม่คุ้ม'),
    ('8', 'ข้อ 5', '0:40', f'Platinum {SEG.loc["Platinum"].aov:,.0f} vs Silver {SEG.loc["Silver"].aov:,.0f} บาท/บิล ความถี่เท่ากัน → สิทธิ์ตามยอดบิล'),
    ('9', 'สาธิต', '1:30', 'ล็อกอิน judge → การ์ดข้อ 3 → เลือกภาคอีสาน → ส่งออก CSV → หน้าคุณภาพข้อมูล (สำรอง: ภาพหน้าจอในสไลด์ ถ้าเน็ตล่ม)'),
    ('10', 'ปิด', '0:50', 'ข้อเสนอ 4 ข้อ มีเจ้าของ/เป้า/วันเริ่ม · ย้ำข้อเดียว: หยุดลดทั้งหมวด → คืนกำไร ~2.5 แสนบาท/ปี (ในข้อมูลตัวอย่าง)'),
]
qa = [
    ('ข้อมูล', 'ทำไมไม่ลบรายการจำนวนติดลบ?', f'เป็นการรับคืนจริง {ret_rows:,} รายการ มูลค่า {ret_net:,.0f} บาท ถ้าลบ ยอดขายจะเกินจริง เราเก็บไว้และติดธง is_return', 'cleaning_log.csv'),
    ('ข้อมูล', 'customer_id ว่างเป็นข้อมูลเสียหรือไม่?', f'ไม่ใช่ — คือลูกค้าที่ไม่ใช้บัตร {gen_rows:,} รายการ = {SEG.loc["ลูกค้าทั่วไป"].share_sales*100:.1f}% ของยอดขาย ลบทิ้งจะเสียภาพลูกค้ากลุ่มใหญ่', 'key_missing.csv'),
    ('ข้อมูล', 'ตัดข้อมูลออกเท่าไร ทำไม?', 'ซ้ำ 578 แถว (ลบ), จำนวน 888/999/1000 25 แถว (ค่าทดสอบ) และสินค้า P09xx 288 แถวไม่มีในทะเบียน → in_scope = FALSE ไม่ลบ ยังตรวจย้อนได้', 'reconciliation.csv'),
    ('ข้อมูล', 'รู้ได้อย่างไรว่าตัวเลขถูก?', 'กระทบยอดทีละขั้น 4 ขั้น และตรวจข้ามระบบ: Python, เว็บ, Power BI (DAX) ได้ 7,146,457.10 / 7,123,225.50 ตรงกันทุกสตางค์', 'quality_report.txt'),
    ('ข้อมูล', 'FK 99% วัดอย่างไร?', 'สัดส่วนแถวยอดขายที่รหัสหาเจอในตารางหลัก: สินค้า 97.6→99.6%, สาขา 99.97%, ลูกค้า 99.78% (นับเฉพาะที่มีรหัส)', 'fk_check.csv'),
    ('วิธี', 'ทำไมใช้ค่าเลื่อน 3 เดือนตรวจสาขา?', 'ข้อมูลเป็นใบเสร็จสุ่ม รายเดือนต่อสาขาแกว่ง ±40% ถ้าใช้รายเดือนจะติดธงผิดเยอะ ค่าเลื่อน 3 เดือนลดสัญญาณรบกวน แล้วต้องต่ำ ≥15% ติดกัน 3 เดือน', 'store_rolling3_yoy.csv'),
    ('วิธี', 'S003, S008 ก็ลด 15% ทำไมไม่ติดธง?', 'ลดเฉพาะยอดครึ่งปีรวม แต่ไม่ต่ำต่อเนื่องตามเกณฑ์ — เป็นรายการเฝ้าดูลำดับถัดไป (เห็นได้ในตารางหน้า 3)', 'หน้า 3 เว็บ'),
    ('วิธี', 'รู้ได้อย่างไรว่าโปรเป็นสาเหตุ ไม่ใช่อย่างอื่น?', 'ภายในหมวดเดียวกัน ส่วนลด +1 จุด → GM −0.79 จุด (r = −0.998) และหมวดอื่นที่ไม่ลดกำไรทรงตัว — แต่ไม่ใช่การทดลอง จึงเสนอ A/B 2 สาขาก่อนขยาย', 'relationships.csv'),
    ('ผล', 'ส่วนเพิ่มจากโปร ~395 ชิ้น คิดอย่างไร?', f'จำนวนชิ้นหมวดนี้โต {q4["units_growth_pc"]*100:.1f}% เทียบหมวดอื่นที่โตเอง {q4["units_growth_base"]*100:.1f}% ส่วนต่างคือชิ้นที่โปรสร้างจริง', 'facts.json'),
    ('ผล', 'Online GM ต่ำ แล้วทำไมยังแนะนำลงทุน?', f'กำไรเป็นตัวเงินของ Online เพิ่ม +{q2["Online"]["gp_add"]:,.0f} บาท ขณะที่หน้าร้านลด — ปัญหาคือส่วนลด ไม่ใช่ช่องทาง · ข้อจำกัด: ไม่มีค่าขนส่ง', 'monthly_channel.csv'),
    ('ผล', 'ยอดเงินดูน้อยสำหรับ 24 สาขา?', 'ข้อมูลเป็นตัวอย่างสุ่มใบเสร็จ จึงใช้ดูสัดส่วนและแนวโน้ม ไม่ใช่ยอดจริง — ระบุไว้ทุกหน้าในเว็บและสไลด์', 'meta.json'),
    ('ระบบ', 'กรรมการแก้ข้อมูลได้ไหม? ปลอดภัยแค่ไหน?', 'เว็บเป็น static บน GitHub Pages ไม่มีฐานข้อมูลให้แก้ · ล็อกอินเทียบ SHA-256 ไม่มีรหัสผ่านในโค้ด · ไม่มีข้อมูลส่วนบุคคลในชุดข้อมูล', 'index.html'),
    ('ระบบ', 'ถ้าข้อมูลเดือนใหม่มา ต้องทำอะไร?', 'วางไฟล์ใน data_raw/ แล้วรัน python src/make_notebook.py ครั้งเดียว ได้ทั้งข้อมูลสะอาด เว็บ และรายงาน · Power BI กด Refresh', 'README.md'),
]
rows = ''.join(f'<tr><td><b>{n}</b></td><td>{a}</td><td>{tm}</td><td>{b}</td></tr>' for n, a, tm, b in script)
qrows = ''.join(f'<div class="q"><span class="tag">{c}</span><b>{q}</b><p>{a}</p><small>หลักฐาน: {e}</small></div>' for c, q, a, e in qa)
page = f"""<!DOCTYPE html><html lang="th"><head><meta charset="utf-8"><title>เตรียมนำเสนอ itkpt681</title><style>
@page{{size:A4;margin:11mm}}body{{font-family:'Leelawadee UI',Tahoma,sans-serif;color:#16202B;font-size:10.5pt;line-height:1.4;margin:0}}
h1{{font-size:17pt;color:#0B1F3A;margin:0 0 2px}}h2{{font-size:13pt;color:#0B7A7C;margin:12px 0 5px;border-bottom:2px solid #0B7A7C}}
table{{border-collapse:collapse;width:100%}}td,th{{border-bottom:1px solid #DCE2E9;padding:4px 6px;vertical-align:top;text-align:left}}th{{background:#EEF2F6}}
.q{{break-inside:avoid;border-left:4px solid #0B7A7C;background:#F4F6F9;padding:5px 9px;margin:0 0 6px;border-radius:4px}}.q p{{margin:2px 0}}.q small{{color:#4F5B66}}
.tag{{display:inline-block;background:#0B1F3A;color:#fff;border-radius:8px;padding:0 7px;font-size:8.5pt;margin-right:6px}}.mut{{color:#4F5B66}}.pb{{break-before:page}}</style></head><body>
<h1>สคริปต์นำเสนอ · สยามมาร์ท รีเทล</h1><div class="mut">รวม ~8 นาที 40 วินาที · พูดตามช่อง "ประโยคหลัก" ที่เหลืออยู่ในโน้ตผู้พูดของสไลด์ · ซ้อมจับเวลาอย่างน้อย 1 รอบ</div>
<h2>ลำดับและเวลา</h2><table><tr><th>สไลด์</th><th>เรื่อง</th><th>เวลา</th><th>ประโยคหลัก</th></tr>{rows}</table>
<h2>ก่อนขึ้นเวที</h2><ul><li>เปิดเว็บและล็อกอิน judge ไว้ล่วงหน้าในแท็บแยก · เปิด PPTX แบบ Presenter View (เห็นโน้ต)</li>
<li>สำรองถ้าเน็ตล่ม: สไลด์ 9 มีภาพหน้าจอ · มี slides.pdf ในเครื่อง</li><li>เตรียมเปิด Power BI (itkpt681.pbip) ถ้ากรรมการขอดู · ตัวเลขต้องตรง 7,146,457.10 / 7,123,225.50</li>
<li>ตอบคำถาม: ฟังจนจบ → ตอบตัวเลข 1 ตัว → บอกหลักฐานอยู่ที่ไหน → ยอมรับข้อจำกัดตรง ๆ</li></ul>
<h2 class="pb">คำถามที่กรรมการน่าจะถาม (13 ข้อ)</h2>{qrows}
</body></html>"""
h = OUT / 'qa_prep.html'; h.write_text(page, encoding='utf-8')
subprocess.run([BR, '--headless=new', '--disable-gpu', '--no-pdf-header-footer', f'--print-to-pdf={OUT / "qa_prep.pdf"}', h.as_uri()], check=True, timeout=120)
print('saved', OUT / 'qa_prep.pdf')
