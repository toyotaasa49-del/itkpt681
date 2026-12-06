"""ปุ่มเดียวทำทุกอย่าง: สร้างใหม่ทั้งหมด → commit + push → โฟลเดอร์ส่งงาน → คัดลอกไปไดรฟ์ D
  1. pipeline + notebook (01_clean → 02_analysis → 03_eda → 04_web_data)
  2. สไลด์, Quick guide, อินโฟกราฟิก, Q&A
  3. commit + push งานที่เปลี่ยน (ให้เว็บและไฟล์ข้อ 4 เป็นเวอร์ชันล่าสุด)
  4. build_package.py → dist/itkpt681_submission/ + .zip
  5. build_submit_list.py → SUBMIT_NOW.html (ตรวจอัตโนมัติ)
  6. คัดลอกโฟลเดอร์ + zip ไป D:\\ แล้วตรวจว่าทุกไฟล์ตรงกัน (SHA-256)
ใช้: python src/build_all.py [--with-password] [--no-push] [--dest D:\\]
"""
import hashlib, os, shutil, subprocess, sys, time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
NAME = 'itkpt681_submission'
args = sys.argv[1:]
DEST = Path(args[args.index('--dest') + 1]) if '--dest' in args else Path('D:/')
PY = sys.executable


def step(n, title):
    print(f'\n=== {n}/6 {title} ===', flush=True)


def run(*cmd, quiet=False):
    t = time.time()
    r = subprocess.run(cmd, cwd=ROOT, capture_output=quiet, text=True, encoding='utf-8')
    if r.returncode:
        if quiet: print((r.stdout or '')[-2000:], (r.stderr or '')[-2000:])
        print(f'หยุด: {" ".join(map(str, cmd))} ล้มเหลว'); sys.exit(1)
    print(f'  ✓ {" ".join(Path(str(c)).name if i < 2 else str(c) for i, c in enumerate(cmd))}  ({time.time() - t:.0f} วิ)', flush=True)
    return r


git = lambda *a: subprocess.run(['git', '-c', 'core.quotepath=false', '-C', str(ROOT), *a],
                                capture_output=True, text=True, encoding='utf-8')

if not (ROOT / 'data_raw/sales_transactions.csv').exists():
    print('หยุด: ไม่พบไฟล์ต้นฉบับใน data_raw/ (ต้องมี 4 ไฟล์)'); sys.exit(1)
if not DEST.exists():
    print(f'หยุด: ไม่พบไดรฟ์ปลายทาง {DEST} (เสียบ USB หรือใช้ --dest <ที่อื่น>)'); sys.exit(1)

step(1, 'ข้อมูล + วิเคราะห์ + notebook')
run(PY, 'src/make_notebook.py', quiet=True)

step(2, 'สไลด์ / Quick guide / อินโฟกราฟิก / Q&A')
for s in ('build_slides.py', 'build_docs.py', 'build_qa.py'):
    run(PY, f'src/{s}', quiet=True)

step(3, 'commit + push')
changed = git('status', '--porcelain').stdout.strip()
if changed:
    print(changed)
    git('add', '-A')
    c = git('commit', '-m', 'BUILD_ALL: สร้างผลลัพธ์ใหม่ทั้งหมด')
    if c.returncode: print('หยุด: commit ไม่สำเร็จ\n' + c.stdout + c.stderr); sys.exit(1)
    print('  ✓ commit', git('rev-parse', '--short', 'HEAD').stdout.strip())
else:
    print('  ✓ ไม่มีอะไรเปลี่ยน')
if '--no-push' in args:
    print('  - ข้าม push (--no-push)')
else:
    p = git('push', 'origin', 'HEAD:main')
    print('  ✓ push ขึ้น GitHub แล้ว (เว็บอัปเดตภายใน ~1 นาที)' if p.returncode == 0 else
          '  ! push ไม่สำเร็จ (ไม่มีเน็ต?) — โฟลเดอร์ส่งงานยังสร้างได้ แต่เว็บอาจยังเป็นเวอร์ชันเก่า\n' + p.stderr)

step(4, 'โฟลเดอร์ส่งงานตามโจทย์ 6 ข้อ')
run(PY, 'src/build_package.py', *[a for a in args if a == '--with-password'])

step(5, 'ตรวจอัตโนมัติ (SUBMIT_NOW.html)')
run(PY, 'src/build_submit_list.py')

step(6, f'คัดลอกไป {DEST}')
src_dir, src_zip = ROOT / 'dist' / NAME, ROOT / 'dist' / f'{NAME}.zip'
dst_dir, dst_zip = DEST / NAME, DEST / f'{NAME}.zip'
try: shutil.rmtree(dst_dir, ignore_errors=False) if dst_dir.exists() else None; dst_zip.unlink(missing_ok=True)
except PermissionError as e:
    print(f'หยุด: ลบของเก่าใน {DEST} ไม่ได้ เพราะมีโปรแกรมเปิดไฟล์อยู่:\n  {e.filename}\nแก้: ปิดไฟล์นั้นแล้วรันใหม่'); sys.exit(1)
shutil.copytree(src_dir, dst_dir); shutil.copy2(src_zip, dst_zip)
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
pairs = [(f, dst_dir / f.name) for f in src_dir.iterdir()] + [(src_zip, dst_zip)]
bad = [d.name for s, d in pairs if not d.exists() or sha(s) != sha(d)]
if bad: print('หยุด: คัดลอกแล้วไฟล์ไม่ตรงกัน', bad); sys.exit(1)
print(f'  ✓ {len(pairs)} ไฟล์ตรงกับต้นทางทุกไบต์')
print(f'\nพร้อมส่ง: {dst_dir}\n          {dst_zip} ({dst_zip.stat().st_size / 1e6:.1f} MB)')
if os.name == 'nt': os.startfile(dst_dir); os.startfile(ROOT / 'SUBMIT_NOW.html')
