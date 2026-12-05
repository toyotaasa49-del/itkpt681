"""รวมงานส่งทั้งหมดเป็นไฟล์เดียว dist/itkpt681.zip (โครงสร้างเดียวกับชุดตัวอย่าง ProjectKit)
ใช้: python src/build_package.py   (รันหลัง commit เพื่อให้ source code ตรงกับ GitHub)
ไม่ใส่: ไฟล์ต้นฉบับ data_raw/ และรหัสผ่านกรรมการ (แจ้งแยก)
"""
import json, shutil, subprocess, zipfile
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]; DIST = ROOT / 'dist'; PKG = DIST / 'itkpt681'
URL = 'https://toyotaasa49-del.github.io/itkpt681/'; REPO = 'https://github.com/toyotaasa49-del/itkpt681'
if PKG.exists(): shutil.rmtree(PKG)
PKG.mkdir(parents=True)

def put(dst, *srcs):
    d = PKG / dst; d.mkdir(parents=True, exist_ok=True)
    for s in srcs:
        s = ROOT / s
        (shutil.copytree(s, d / s.name, dirs_exist_ok=True) if s.is_dir() else shutil.copy2(s, d / s.name))

put('01_สไลด์นำเสนอ', 'docs/slides.pdf', 'docs/slides.pptx', 'docs/qa_prep.pdf')
put('02_QuickGuide_Infographic', 'docs/quick_guide.pdf', 'docs/infographic.pdf', 'docs/infographic.png')
put('03_เว็บแดชบอร์ด', 'docs/assets/web_overview.jpg', 'docs/assets/web_mobile.jpg')
put('04_Notebook', 'notebooks/01_data_prep_eda.ipynb', 'notebooks/01_data_prep_eda.html')
put('05_PowerBI', 'powerbi/itkpt681.pbip', 'powerbi/itkpt681.SemanticModel', 'powerbi/itkpt681.Report',
    'powerbi/DAX_measures.txt', 'powerbi/relationships.txt', 'powerbi/power_query_sources.m')
for junk in (PKG / '05_PowerBI').rglob('.pbi'): shutil.rmtree(junk, ignore_errors=True)
put('06_ผลลัพธ์_CSV_PNG', 'outputs/answers.md', 'outputs/quality_report.txt', 'outputs/cleaning_log.csv',
    'outputs/clean', 'outputs/quality', 'outputs/eda', 'outputs/marts', 'outputs/figures', 'outputs/sample')
put('07_DataDictionary', 'docs/data_dictionary.csv', 'docs/data_dictionary.xlsx')
(PKG / '08_SourceCode').mkdir()
subprocess.run(['git', '-C', str(ROOT), 'archive', '--format=zip', '--prefix=itkpt681/', '-o', str(PKG / '08_SourceCode/itkpt681_source.zip'), 'HEAD'], check=True)
commit = subprocess.run(['git', '-C', str(ROOT), 'rev-parse', '--short', 'HEAD'], capture_output=True, text=True).stdout.strip()
shutil.copy2(next(ROOT.glob('CHECKLIST_*.md')), PKG / '09_Checklist_ส่งงาน.md')

F = json.loads((ROOT / 'outputs/marts/facts.json').read_text(encoding='utf-8'))['q1']
(PKG / '00_อ่านก่อน.md').write_text(f"""# itkpt681 — สยามมาร์ท รีเทล: วิเคราะห์ยอดขาย 2567–2568

**เว็บแดชบอร์ด:** {URL}
**บัญชีกรรมการ:** ชื่อผู้ใช้ `judge` · รหัสผ่านแจ้งแยก · สิทธิ์ดูและส่งออก แก้ไขข้อมูลไม่ได้
**Source code:** {REPO} (commit `{commit}`) · สำเนาใน `08_SourceCode/`
**ข้อมูลถึง:** 31 ธ.ค. 2568 · แพ็กเกจสร้าง {datetime.now():%Y-%m-%d %H:%M}

## ข้อสรุปเดียว
ยอดขายทรงตัว ({F['net_chg']*100:+.1f}%) แต่กำไรขั้นต้นหายไป {F['gp_chg']*100:+.1f}% (GM {F['gm_2024']*100:.1f}% → {F['gm_2025']*100:.1f}%)
เพราะส่วนลดทั้งหมวดของใช้ส่วนตัวที่ไม่คุ้ม · ข้อเสนอ 4 ข้อพร้อมเจ้าของ/เวลา อยู่ในสไลด์หน้า 10

## ในแพ็กเกจนี้
| โฟลเดอร์ | เนื้อหา |
|---|---|
| `01_สไลด์นำเสนอ` | สไลด์ 10 หน้า PDF + PPTX (มีโน้ตผู้พูด ~8–9 นาที) · `qa_prep.pdf` สคริปต์พูด + คำถาม-คำตอบ 13 ข้อ |
| `02_QuickGuide_Infographic` | Quick Guide 1 หน้า (PDF) · Infographic (PDF + PNG) |
| `03_เว็บแดชบอร์ด` | ภาพหน้าจอเว็บ (คอม + มือถือ) — ใช้งานจริงที่ลิงก์ด้านบน |
| `04_Notebook` | `01_data_prep_eda.ipynb` (รันแล้ว) + HTML เปิดอ่านได้ทันที |
| `05_PowerBI` | `itkpt681.pbip` (โมเดล + รายงาน 5 หน้า) · DAX 20 measures · ความสัมพันธ์ · Power Query |
| `06_ผลลัพธ์_CSV_PNG` | คำตอบ 5 ข้อ, cleaning log (ก่อน-หลัง), รายงานคุณภาพ, ข้อมูลสะอาด, EDA, กราฟ 14 ภาพ |
| `07_DataDictionary` | พจนานุกรมข้อมูล 48 ฟิลด์ (CSV + Excel) |
| `08_SourceCode` | zip ของ repo (สคริปต์ทั้งหมด, `requirements.txt`, `README.md` วิธีรัน) |
| `09_Checklist_ส่งงาน.md` | รายการส่งงาน + ตารางเทียบเกณฑ์ให้คะแนนกับหลักฐาน |

## เปิด Power BI
1. แตก zip → เปิด `05_PowerBI/itkpt681.pbip` ด้วย Power BI Desktop
2. Home › Transform data › Edit parameters → ตั้ง `ProjectRoot` เป็นโฟลเดอร์ที่มี `outputs/clean/` (เช่นโฟลเดอร์ที่แตก `08_SourceCode` แล้วรัน `python src/01_clean.py`)
3. กด Refresh · ตรวจ: ยอดขายสุทธิ 2567 = 7,146,457.10 · 2568 = 7,123,225.50 บาท

## ตัวเลขควบคุม (ตรงกันทุกช่องทาง: Notebook / เว็บ / Power BI / สไลด์)
| | 2567 | 2568 |
|---|---:|---:|
| ยอดขายสุทธิ | 7,146,457.10 | 7,123,225.50 |
| กำไรขั้นต้น | 1,998,855.51 | 1,744,934.16 |
""", encoding='utf-8')

out = DIST / 'itkpt681.zip'
if out.exists(): out.unlink()
with zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED) as z:
    for f in sorted(PKG.rglob('*')):
        if f.is_file(): z.write(f, f.relative_to(DIST))
files = [f for f in PKG.rglob('*') if f.is_file()]
print(f'{out} · {out.stat().st_size/1e6:.1f} MB · {len(files)} ไฟล์ · commit {commit}')
