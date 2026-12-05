"""Quick Guide (1 หน้า PDF) + Infographic (PDF + PNG) จากตัวเลขชุดเดียวกับเว็บ/สไลด์
ใช้: python src/build_docs.py [URL]   (ต้องมี Chrome หรือ Edge)
"""
import sys, json, subprocess, html as H
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]; OUT = ROOT / 'docs'
URL = H.escape(sys.argv[1] if len(sys.argv) > 1 else 'https://toyotaasa49-del.github.io/itkpt681/')
F = json.loads((ROOT / 'outputs/marts/facts.json').read_text(encoding='utf-8')); q1, q2, q3, q4 = F['q1'], F['q2'], F['q3'], F['q4']
SEG = pd.read_csv(ROOT / 'outputs/marts/segment_summary.csv', encoding='utf-8-sig').set_index('customer_segment')
pc = lambda v, d=1: f'{v*100:.{d}f}%'; sp = lambda v, d=1: f'{v*100:+.{d}f}%'
BROWSERS = [r'C:\Program Files\Google\Chrome\Application\chrome.exe', r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe']
BR = next(b for b in BROWSERS if Path(b).exists())
CSS = """*{box-sizing:border-box}body{margin:0;font-family:'Leelawadee UI','Sarabun',Tahoma,sans-serif;color:#16202B}
.navy{color:#0B1F3A}.teal{color:#0B7A7C}.red{color:#B3261E}.mut{color:#4F5B66}h1,h2,h3{margin:0}"""

guide = f"""<!DOCTYPE html><html lang="th"><head><meta charset="utf-8"><title>Quick Guide</title><style>{CSS}
@page{{size:A4;margin:0}}body{{width:210mm;height:297mm;padding:10mm 12mm;font-size:10pt;line-height:1.4;overflow:hidden}}
.top{{background:#0B1F3A;color:#fff;border-radius:10px;padding:12px 16px;display:flex;justify-content:space-between;align-items:center}}
.top h1{{font-size:17pt}}.top small{{color:#C9D6E8}}.acc{{background:#F2B705;color:#0B1F3A;border-radius:8px;padding:8px 12px;font-weight:700;font-size:11pt}}
.steps{{display:grid;grid-template-columns:repeat(3,1fr);gap:9px;margin:11px 0}}.st{{background:#F4F6F9;border-radius:9px;padding:10px 12px;border-top:4px solid #0B7A7C}}
.st b{{font-size:22pt;color:#0B7A7C;display:block;line-height:1}}.st h3{{font-size:12.5pt;margin:4px 0}}
img{{width:100%;height:62mm;object-fit:cover;object-position:top;border:1px solid #DCE2E9;border-radius:8px}}
table{{width:100%;border-collapse:collapse;font-size:9.5pt;margin-top:4px}}td,th{{border-bottom:1px solid #DCE2E9;padding:4px 6px;text-align:left;vertical-align:top}}th{{background:#EEF2F6}}
.two{{display:grid;grid-template-columns:1fr 1fr;gap:12px}}h2{{font-size:13.5pt;margin:10px 0 3px;color:#0B1F3A}}ul{{margin:3px 0;padding-left:18px}}
.foot{{font-size:9.5pt;color:#4F5B66;border-top:1px solid #DCE2E9;margin-top:8px;padding-top:5px}}</style></head><body>
<div class="top"><div><h1>Quick Guide · แดชบอร์ดสยามมาร์ท</h1><small>วิเคราะห์ยอดขาย 2567–2568 · ใช้ได้ทั้งคอมและมือถือ · ไม่ต้องติดตั้งโปรแกรม</small></div>
<div class="acc">เปิด: {URL}<br>ชื่อผู้ใช้: judge · รหัสผ่าน: ตามที่แจ้งแยก</div></div>
<div class="steps">
<div class="st"><b>1</b><h3>เข้าสู่ระบบ → ภาพรวม</h3>KPI 6 ตัวของปี 2568 เทียบ 2567 (แดง = แย่ลง) และการ์ดสัญญาณ 6 ใบ</div>
<div class="st"><b>2</b><h3>คลิกการ์ด / แท็บ 1–5</h3>แต่ละหน้าตอบ 1 คำถาม มีกราฟ, What · So what · Now what และตาราง</div>
<div class="st"><b>3</b><h3>กรอง · ส่งออก</h3>ปี ภาค สาขา ช่องทาง หมวด กลุ่มลูกค้า → ทุกกราฟเปลี่ยนตาม · ส่งออก CSV / PDF</div></div>
<img src="assets/web_overview.jpg" alt="หน้าภาพรวม">
<div class="two"><div><h2>หาคำตอบให้เร็ว (≤ 3 คลิก)</h2><table><tr><th>อยากรู้</th><th>ไปที่</th></tr>
<tr><td>กำไรหายเพราะอะไร</td><td>การ์ดแดง → หน้า 1</td></tr><tr><td>สาขาในภาคฉันมีปัญหาไหม</td><td>หน้า 3 → เลือก "ภาค"</td></tr>
<tr><td>โปรของหมวดไหนไม่คุ้ม</td><td>หน้า 4 → ตาราง เรียง "กำไรเปลี่ยน"</td></tr><tr><td>ข้อมูลเชื่อได้แค่ไหน</td><td>แท็บ "คุณภาพข้อมูล"</td></tr>
<tr><td>ฟิลด์นี้คืออะไร</td><td>แท็บ "พจนานุกรมข้อมูล" → ค้นหา</td></tr></table></div>
<div><h2>เคล็ดลับ</h2><ul><li>คลิกหัวคอลัมน์เพื่อเรียง, พิมพ์ในช่องค้นหาเพื่อกรองแถว</li><li>ไฟล์ CSV เปิดด้วย Excel ได้ภาษาไทยถูกต้อง ระบุตัวกรองและเวอร์ชันข้อมูลไว้หัวไฟล์</li>
<li>ปุ่ม "ส่งออก PDF" → เลือก "บันทึกเป็น PDF"</li><li>ชี้เมาส์บนจุด/แท่งเพื่อดูตัวเลข · "หน้าแรก" ในแถบนำทางเพื่อกลับ</li>
<li>กรองแล้วไม่มีข้อมูล → ระบบแจ้ง และมีลิงก์ "ล้างตัวกรอง"</li></ul></div></div>
<h2>นิยามตัวชี้วัด</h2><table><tr><td><b>ยอดขายสุทธิ</b></td><td>จำนวน × ราคา × (1 − ส่วนลด) หักรายการรับคืนแล้ว</td><td><b>GM%</b></td><td>กำไรขั้นต้น ÷ ยอดขายสุทธิ</td></tr>
<tr><td><b>กำไรขั้นต้น</b></td><td>ยอดขายสุทธิ − จำนวน × ต้นทุน</td><td><b>อัตราส่วนลด</b></td><td>ส่วนลด ÷ ยอดขายก่อนลด</td></tr>
<tr><td><b>ลูกค้าทั่วไป</b></td><td>ไม่ใช้บัตรสมาชิก (customer_id ว่าง)</td><td><b>สาขาติดธง</b></td><td>ยอด 3 เดือนเลื่อน ≤ −15% เทียบปีก่อน ติดกัน ≥ 3 เดือน</td></tr></table>
<h2>ถ้าเจอปัญหา</h2><ul><li><b>เข้าไม่ได้:</b> ตรวจตัวพิมพ์เล็ก-ใหญ่ของรหัสผ่าน · <b>"โหลดข้อมูลไม่สำเร็จ":</b> ตรวจอินเทอร์เน็ตแล้วกด "ลองใหม่"</li>
<li><b>ตัวเลขควบคุม:</b> ยอดขายสุทธิ 2567 = 7,146,457.10 · 2568 = 7,123,225.50 บาท (ตรงกันทั้งเว็บ, Power BI, Notebook)</li></ul>
<div class="foot">ข้อมูลถึง 31 ธ.ค. 2568 · ที่มา: ชุดซ้อมสยามมาร์ท (ใบเสร็จสุ่ม หลังทำความสะอาด) · ข้อมูลตัวอย่าง ใช้ดูแนวโน้มและสัดส่วน · สิทธิ์ judge: ดูและส่งออกได้ แก้ไขไม่ได้</div>
</body></html>"""

plat, silv, gen = SEG.loc['Platinum'], SEG.loc['Silver'], SEG.loc['ลูกค้าทั่วไป']
flag = [a for a in q3 if a['status'].startswith('ยัง')]
bars = ''.join(f'<div class="br"><span>{a["store_id"]} {a["store_name"].replace("สยามมาร์ท ","")}</span><i style="width:{-a["h2_yoy"]*250:.0f}px"></i><b>{a["h2_yoy"]*100:.0f}%</b></div>' for a in flag)
info = f"""<!DOCTYPE html><html lang="th"><head><meta charset="utf-8"><title>Infographic</title><style>{CSS}
@page{{size:1080px 1700px;margin:0}}body{{width:1080px;height:1700px;background:#F4F6F9;font-size:20px;line-height:1.4}}
.hd{{background:#0B1F3A;color:#fff;padding:46px 56px 40px}}.hd small{{color:#F2B705;font-weight:700;font-size:20px;letter-spacing:.5px}}
.hd h1{{font-size:54px;line-height:1.15;margin-top:8px}}.hd p{{color:#C9D6E8;margin:10px 0 0;font-size:22px}}
.kp{{display:grid;grid-template-columns:repeat(4,1fr);gap:14px;margin:-26px 56px 0}}.k{{background:#fff;border-radius:14px;padding:16px 18px;box-shadow:0 4px 14px #0b1f3a18}}
.k b{{font-size:38px;display:block;line-height:1.1}}.k span{{font-size:17px;color:#4F5B66}}
.sec{{margin:22px 56px 0;background:#fff;border-radius:16px;padding:22px 26px;display:grid;grid-template-columns:70px 1fr;gap:6px 18px}}
.n{{grid-row:span 2;width:62px;height:62px;border-radius:50%;color:#fff;font-size:32px;font-weight:700;display:flex;align-items:center;justify-content:center}}
.sec h2{{font-size:28px;color:#0B1F3A}}.act{{display:inline-block;margin-top:8px;background:#FDECEA;color:#B3261E;border-radius:8px;padding:4px 12px;font-weight:700;font-size:18px}}
.br{{display:flex;align-items:center;gap:10px;margin:5px 0;font-size:19px}}.br span{{width:210px}}.br i{{height:20px;background:#B3261E;border-radius:3px}}
.cmp{{display:flex;gap:26px;align-items:flex-end;margin-top:8px}}.cmp div{{text-align:center}}.cmp i{{display:block;width:120px;border-radius:6px 6px 0 0;margin:0 auto 4px}}
.ft{{margin:22px 56px 0;font-size:16px;color:#4F5B66}}</style></head><body>
<div class="hd"><small>สยามมาร์ท รีเทล · 2567 → 2568 · 24 สาขา</small><h1>ยอดขายทรงตัว<br>แต่กำไรขั้นต้นหายไป {abs(q1['gp_chg'])*100:.1f}%</h1>
<p>ต้นเหตุหลักคือส่วนลดทั้งหมวดที่ไม่คุ้ม — แก้ได้ภายในไตรมาสแรกปี 2569</p></div>
<div class="kp"><div class="k"><b class="navy">{q1['net_2025']/1e6:.2f} ล.</b><span>ยอดขายสุทธิ 2568 ({sp(q1['net_chg'])})</span></div>
<div class="k"><b class="red">{sp(q1['gp_chg'])}</b><span>กำไรขั้นต้น เทียบ 2567</span></div>
<div class="k"><b class="red">{pc(q1['gm_2024'])}→{pc(q1['gm_2025'])}</b><span>อัตรากำไรขั้นต้น</span></div>
<div class="k"><b class="navy">{pc(q1['disc_2024'])}→{pc(q1['disc_2025'])}</b><span>อัตราส่วนลด</span></div></div>
<div class="sec"><div class="n" style="background:#B3261E">1</div><h2>กำไรหายจากหมวดเดียว</h2><div>ของใช้ส่วนตัว <b class="red">{q1['gp_delta_pc']:,.0f} บาท</b> จากที่หายรวม {q1['gp_delta_total']:,.0f} — หมวดอื่นรวมกัน {q1['gp_delta_others']:+,.0f} บาท</div></div>
<div class="sec"><div class="n" style="background:#C8650F">2</div><h2>โปรลดทั้งหมวด "ไม่คุ้ม"</h2><div>จ่ายส่วนลดเพิ่ม <b>{q4['extra_discount']:,.0f} บาท</b> ได้ชิ้นเพิ่มจริงแค่ ~{q4['extra_units']:,.0f} ชิ้น (โต {sp(q4['units_growth_pc'])} vs หมวดอื่น {sp(q4['units_growth_base'])})<br><span class="act">เลิกลดทั้งหมวด → โปรเฉพาะสินค้า/สมาชิก · ฝ่ายการตลาด · ม.ค. 69</span></div></div>
<div class="sec"><div class="n" style="background:#0B7A7C">3</div><h2>Online {sp(q2['Online']['growth'],0)} · LINE {sp(q2['LINE']['growth'],0)} · หน้าร้าน {sp(q2['หน้าร้าน']['growth'],0)}</h2><div>แต่ GM Online {pc(q2['Online']['gm_2025'])} ต่ำกว่าหน้าร้าน {pc(q2['หน้าร้าน']['gm_2025'])} เพราะส่วนลดหนักกว่า<br><span class="act">ลงทุน Online + เพดานส่วนลด ≤10% · ฝ่ายอีคอมเมิร์ซ · Q1/69</span></div></div>
<div class="sec"><div class="n" style="background:#0B1F3A">4</div><h2>3 สาขายอดตกต่อเนื่อง (ครึ่งปีหลัง เทียบปีก่อน)</h2><div>{bars}<span class="act">ผจก.ภาคอีสาน/ใต้ลงพื้นที่ · ม.ค. 69</span></div></div>
<div class="sec"><div class="n" style="background:#6B4C9A">5</div><h2>Platinum ซื้อต่อบิล {plat.aov/silv.aov:.1f} เท่าของ Silver</h2><div>
<div class="cmp"><div><i style="height:{plat.aov/5:.0f}px;background:#0B1F3A"></i><b>{plat.aov:,.0f} ฿</b><br>Platinum</div><div><i style="height:{SEG.loc['Gold'].aov/5:.0f}px;background:#0B7A7C"></i><b>{SEG.loc['Gold'].aov:,.0f} ฿</b><br>Gold</div>
<div><i style="height:{silv.aov/5:.0f}px;background:#C9D6E8"></i><b>{silv.aov:,.0f} ฿</b><br>Silver</div><div style="text-align:left;max-width:400px">ความถี่พอกัน (~6 บิล/คน) · ลูกค้าทั่วไป {pc(gen.share_sales)} ของยอดขายยังไม่เป็นสมาชิก<br><span class="act">สิทธิ์ตามยอดบิล + ชวนสมัคร · ฝ่ายสมาชิก · Q2/69</span></div></div></div></div>
<div class="ft">ข้อมูล: ใบเสร็จสุ่ม 71,885 รายการ ม.ค. 2567 – ธ.ค. 2568 หลังทำความสะอาด 24 ประเด็น (FK ≥ 99.6%) · ข้อมูลตัวอย่าง ใช้ดูแนวโน้ม/สัดส่วน · ไม่มีค่าขนส่ง/ค่าแพลตฟอร์ม<br>แดชบอร์ด: {URL}</div>
</body></html>"""

for name, page in (('quick_guide', guide), ('infographic', info)):
    h = OUT / f'{name}.html'; h.write_text(page, encoding='utf-8')
    subprocess.run([BR, '--headless=new', '--disable-gpu', '--no-pdf-header-footer', f'--print-to-pdf={OUT / (name + ".pdf")}', h.as_uri()], check=True, timeout=120)
subprocess.run([BR, '--headless=new', '--disable-gpu', '--hide-scrollbars', '--window-size=1080,1700', f'--screenshot={OUT / "infographic.png"}', (OUT / 'infographic.html').as_uri()], check=True, timeout=120)
print('saved quick_guide.pdf, infographic.pdf, infographic.png in', OUT)
