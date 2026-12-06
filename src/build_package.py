"""สร้างโฟลเดอร์ส่งงานตามโจทย์ 6 ข้อ -> dist/itkpt681_submission/ และ dist/itkpt681_submission.zip
  1-2  ลิงก์เว็บ + บัญชีทดสอบ (ข้อความ)
  3    Quick guide PDF 1 หน้า
  4    ไฟล์งานทั้งหมด zip (โค้ด + ข้อมูลที่ทำความสะอาดแล้ว + กราฟ) = git commit ล่าสุด
  5    อินโฟกราฟิก PDF + PNG
  6    สไลด์ PDF + PPTX
ใช้: python src/build_package.py                 (รหัสผ่านเขียนว่า "แจ้งแยก")
     python src/build_package.py --with-password (ใส่รหัสผ่านจาก JUDGE_ACCOUNT.local.txt ในไฟล์ 1-2 เท่านั้น)
ชื่อไฟล์เป็นภาษาอังกฤษล้วน เพื่อส่งผ่าน USB / Google Form / อีเมลได้ไม่เพี้ยน
"""
import json, shutil, subprocess, sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]; DIST = ROOT / 'dist'
NAME = 'itkpt681_submission'; OUT = DIST / NAME
URL = 'https://toyotaasa49-del.github.io/itkpt681/'; REPO = 'https://github.com/toyotaasa49-del/itkpt681'
git = lambda *a: subprocess.run(['git', '-c', 'core.quotepath=false', '-C', str(ROOT), *a], capture_output=True, text=True, encoding='utf-8').stdout.strip()

# ไฟล์ข้อ 4 มาจาก commit ล่าสุด → งานที่ยังไม่ commit จะไม่ถูกส่ง
dirty = git('status', '--porcelain')
if dirty:
    print('หยุด: มีไฟล์ที่ยังไม่ commit (จะไม่ถูกใส่ในไฟล์ข้อ 4):\n' + dirty +
          '\nแก้: git add -A แล้ว git commit -m "..." แล้วรันใหม่'); sys.exit(1)
head = git('rev-parse', 'HEAD'); remote = git('ls-remote', 'origin', 'refs/heads/main').split('\t')[0]
if remote != head:
    print(f'คำเตือน: GitHub ยังไม่ตรงกับเครื่อง (เครื่อง {head[:7]} / GitHub {remote[:7] or "?"}) → git push เพื่อให้เว็บเป็นเวอร์ชันล่าสุด')

need = {'docs/quick_guide.pdf': '3_quick_guide.pdf', 'docs/infographic.pdf': '5_infographic.pdf', 'docs/infographic.png': '5_infographic.png',
        'docs/slides.pdf': '6_slides.pdf', 'docs/slides.pptx': '6_slides.pptx'}
missing = [s for s in need if not (ROOT / s).exists()]
if missing: print('หยุด: ไม่พบไฟล์', missing, '→ รัน python src/build_slides.py และ python src/build_docs.py'); sys.exit(1)

def clear(old):  # ลบของเก่า ถ้ามีไฟล์เปิดค้าง (เช่น Excel) บอกให้ปิดก่อน
    try: shutil.rmtree(old) if old.is_dir() else old.unlink(missing_ok=True)
    except PermissionError as e:
        print(f'หยุด: ลบของเก่าไม่ได้เพราะมีโปรแกรมเปิดไฟล์อยู่:\n  {e.filename}\n'
              'แก้: ปิดไฟล์นั้น (Excel / PDF / หน้าต่าง Explorer ที่อยู่ในโฟลเดอร์นั้น) แล้วรันใหม่'); sys.exit(1)
for old in (DIST / 'itkpt681', DIST / 'itkpt681.zip', OUT, DIST / f'{NAME}.zip'): clear(old)  # รวมรูปแบบเดิม 9 โฟลเดอร์
OUT.mkdir(parents=True)
for src, dst in need.items(): shutil.copy2(ROOT / src, OUT / dst)
subprocess.run(['git', '-C', str(ROOT), 'archive', '--format=zip', '--prefix=itkpt681/', '-o', str(OUT / '4_project_files.zip'), 'HEAD'], check=True)

pw = 'แจ้งแยก (ไม่ใส่ในไฟล์)'
if '--with-password' in sys.argv:
    acc = ROOT / 'JUDGE_ACCOUNT.local.txt'
    pw = next(l.split(':', 1)[1].strip() for l in acc.read_text(encoding='utf-8').splitlines() if l.lower().startswith('password'))
short, now = head[:7], datetime.now()
F = json.loads((ROOT / 'outputs/marts/facts.json').read_text(encoding='utf-8'))['q1']
txt = lambda name, body: (OUT / name).write_text(body, encoding='utf-8-sig')  # BOM: Notepad แสดงภาษาไทยถูก
txt('1-2_link_and_account.txt', f"""ทีม itkpt681 — สยามมาร์ท รีเทล

1. ลิงก์เว็บ: {URL}
2. บัญชีทดสอบ: user: judge / pass: {pw}
   สิทธิ์: ดูและส่งออกข้อมูลได้ แก้ไขข้อมูลไม่ได้ · รหัสผ่านตัวพิมพ์เล็ก-ใหญ่มีผล

Source code: {REPO}
""")
txt('00_README.txt', f"""ทีม itkpt681 — สยามมาร์ท รีเทล · วิเคราะห์ยอดขาย 2567–2568
สร้างโฟลเดอร์นี้ {now:%d/%m/%Y %H:%M} จาก commit {short} · ข้อมูลถึง 31 ธ.ค. 2568

สิ่งที่ส่ง (ตามโจทย์ 6 ข้อ)
  1-2_link_and_account.txt   ข้อ 1 ลิงก์เว็บ + ข้อ 2 บัญชีทดสอบ
  3_quick_guide.pdf          ข้อ 3 Quick guide 1 หน้า (อ่านก่อนใช้เว็บ)
  4_project_files.zip        ข้อ 4 ไฟล์งานทั้งหมด: โค้ด, ข้อมูลที่ทำความสะอาดแล้ว, กราฟ, notebook, Power BI
  5_infographic.pdf / .png   ข้อ 5 อินโฟกราฟิกคู่มือ 1 หน้า
  6_slides.pdf / .pptx       ข้อ 6 สไลด์นำเสนอ 10 หน้า (~8–9 นาที)

ข้อสรุป: ยอดขายทรงตัว ({F['net_chg']*100:+.1f}%) แต่กำไรขั้นต้นหาย {abs(F['gp_chg'])*100:.1f}% เพราะลดราคาทั้งหมวดของใช้ส่วนตัวที่ไม่คุ้ม

ในไฟล์ข้อ 4 (แตก zip แล้วดู)
  outputs/cleaning_log.csv     ทุกจุดที่แก้ 24 ขั้น พร้อมเหตุผลและตัวอย่างก่อน-หลัง (เช่น ลบแถวซ้ำ 578 แถว)
  outputs/quality_report.txt   สรุปคุณภาพข้อมูลก่อน-หลัง และยอดควบคุม
  outputs/answers.md           คำตอบ 5 ข้อ
  outputs/clean/               ข้อมูลที่ทำความสะอาดแล้ว (CSV)
  outputs/figures/             กราฟ 14 ภาพ
  notebooks/01_data_prep_eda.html  ขั้นตอนทั้งหมดพร้อมผลลัพธ์ เปิดในเบราว์เซอร์ได้ทันที
  docs/data_dictionary.xlsx    พจนานุกรมข้อมูล 48 ฟิลด์
  powerbi/itkpt681.pbip        Power BI (โมเดล + รายงาน 5 หน้า)
  README.md                    วิธีรันซ้ำ: วางไฟล์ต้นฉบับใน data_raw/ แล้ว python src/make_notebook.py

ยอดควบคุม (ตรงกันทุกที่: เว็บ / notebook / Power BI / สไลด์)
  ยอดขายสุทธิ 2567 = 7,146,457.10 บาท · 2568 = 7,123,225.50 บาท
  กำไรขั้นต้น 2567 = 1,998,855.51 บาท · 2568 = 1,744,934.16 บาท
""")

zip_path = shutil.make_archive(str(DIST / NAME), 'zip', DIST, NAME)
files = sorted(p.name for p in OUT.iterdir())
print(f'โฟลเดอร์ส่งงาน: {OUT}')
for f in files: print(f'  {f:28} {(OUT / f).stat().st_size/1024:>9,.0f} KB')
print(f'zip สำหรับอัปโหลด: {zip_path} · {Path(zip_path).stat().st_size/1e6:.1f} MB · commit {short}' + (' · ใส่รหัสผ่านแล้ว' if '--with-password' in sys.argv else ''))
