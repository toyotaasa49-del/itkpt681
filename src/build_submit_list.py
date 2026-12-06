"""รายการส่งงานแบบเรียลไทม์ -> SUBMIT_NOW.html (เปิดในเบราว์เซอร์ระหว่างแข่ง)
- ตอนรัน: ตรวจไฟล์ส่งงาน, GitHub push แล้วหรือยัง, zip ใหม่กว่า commit ล่าสุดไหม, รหัสผ่านหลุดใน zip ไหม
- ในหน้าเว็บ: นับถอยหลังถึงเวลาส่ง, ตรวจเว็บจริงสด (กดตรวจซ้ำได้), ติ๊กงานที่ทำเองได้ (จำค่าในเบราว์เซอร์)
ใช้: python src/build_submit_list.py   (รันซ้ำทุกครั้งที่แก้งาน)
"""
import html, json, subprocess, time, urllib.request, zipfile
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
URL = 'https://toyotaasa49-del.github.io/itkpt681/'; REPO = 'https://github.com/toyotaasa49-del/itkpt681'
ZIP = ROOT / 'dist/itkpt681_submission.zip'
git = lambda *a: subprocess.run(['git', '-c', 'core.quotepath=false', '-C', str(ROOT), *a], capture_output=True, text=True, encoding='utf-8').stdout.strip()
checks = []  # (group, label, ok, detail, link)

def add(group, label, ok, detail='', link=''): checks.append((group, label, ok, detail, link))

# 1) ไฟล์ส่งงาน
files = [('สไลด์ PDF', 'docs/slides.pdf'), ('สไลด์ PPTX', 'docs/slides.pptx'), ('สคริปต์พูด + Q&A', 'docs/qa_prep.pdf'),
         ('Quick Guide 1 หน้า', 'docs/quick_guide.pdf'), ('Infographic PDF', 'docs/infographic.pdf'), ('Infographic PNG', 'docs/infographic.png'),
         ('Notebook (รันแล้ว)', 'notebooks/01_data_prep_eda.ipynb'), ('Notebook HTML', 'notebooks/01_data_prep_eda.html'),
         ('Data Dictionary Excel', 'docs/data_dictionary.xlsx'), ('Data Dictionary CSV', 'docs/data_dictionary.csv'),
         ('Cleaning log ก่อน-หลัง', 'outputs/cleaning_log.csv'), ('คำตอบ 5 ข้อ', 'outputs/answers.md'),
         ('Power BI (PBIP)', 'powerbi/itkpt681.pbip'), ('README วิธีรัน', 'README.md'), ('requirements.txt', 'requirements.txt')]
for label, rel in files:
    p = ROOT / rel
    add('ไฟล์ส่งงาน', label, p.exists() and p.stat().st_size > 0,
        f'{p.stat().st_size/1024:,.0f} KB · แก้ล่าสุด {datetime.fromtimestamp(p.stat().st_mtime):%d/%m %H:%M}' if p.exists() else 'ไม่พบไฟล์', p.as_uri() if p.exists() else '')
pdfpages = {}
try:
    import pymupdf
    for n in ('slides', 'quick_guide', 'infographic'): pdfpages[n] = pymupdf.open(ROOT / f'docs/{n}.pdf').page_count
    add('ไฟล์ส่งงาน', 'Quick Guide และ Infographic ยาว 1 หน้า', pdfpages['quick_guide'] == 1 and pdfpages['infographic'] == 1,
        f"Quick Guide {pdfpages['quick_guide']} หน้า · Infographic {pdfpages['infographic']} หน้า · สไลด์ {pdfpages['slides']} หน้า")
except Exception as e:
    add('ไฟล์ส่งงาน', 'นับหน้า PDF', False, f'ตรวจไม่ได้: {e}')

# 2) GitHub
dirty = git('status', '--porcelain')
add('GitHub / Source code', 'ไม่มีงานค้างที่ยังไม่ commit', not dirty, 'สะอาด' if not dirty else f'{len(dirty.splitlines())} ไฟล์ยังไม่ commit — รัน git add/commit')
head = git('rev-parse', 'HEAD'); remote = git('ls-remote', 'origin', 'refs/heads/main').split('\t')[0]
add('GitHub / Source code', 'push ขึ้น GitHub แล้ว (main ตรงกับเครื่อง)', bool(remote) and remote == head,
    f'เครื่อง {head[:7]} · GitHub {remote[:7] or "เชื่อมต่อไม่ได้"}', REPO)
leaked = [f for f in git('ls-files').splitlines() if f.endswith('.local.txt') or (f.startswith('data_raw/') and not f.endswith('.gitkeep'))]
add('GitHub / Source code', 'ไม่มีรหัสผ่าน/ไฟล์ต้นฉบับใน repo', not leaked, 'ผ่าน' if not leaked else ', '.join(leaked))

# 3) zip รวม
pw = next((l.split(':', 1)[1].strip() for l in (ROOT / 'JUDGE_ACCOUNT.local.txt').read_text(encoding='utf-8').splitlines() if l.lower().startswith('password')), None) \
    if (ROOT / 'JUDGE_ACCOUNT.local.txt').exists() else None
if ZIP.exists():
    commit_t = int(git('log', '-1', '--format=%ct') or 0)
    newer = [f for _, f in files if (ROOT / f).exists() and (ROOT / f).stat().st_mtime > ZIP.stat().st_mtime + 1]
    add('โฟลเดอร์ส่งงาน (ตามโจทย์ 6 ข้อ)', 'สร้างหลัง commit/แก้ไฟล์ล่าสุด', ZIP.stat().st_mtime >= commit_t and not newer,
        f'{ZIP.stat().st_size/1e6:.1f} MB · {datetime.fromtimestamp(ZIP.stat().st_mtime):%d/%m %H:%M}' + (f' · ไฟล์ใหม่กว่า zip: {", ".join(newer)} → รัน SUBMIT.bat' if newer else ''), ZIP.as_uri())
    with zipfile.ZipFile(ZIP) as z:
        names = z.namelist(); bad = z.testzip()
        # รหัสผ่านอนุญาตเฉพาะในไฟล์ข้อ 1-2 (เมื่อรันด้วย --with-password) ที่อื่นห้ามมี
        pw_where = [n for n in names if pw and not n.endswith('.zip') and pw.encode() in z.read(n)]
        inner = next((n for n in names if n.endswith('4_project_files.zip')), None)
        if inner and pw:
            import io
            with zipfile.ZipFile(io.BytesIO(z.read(inner))) as s4: pw_where += [inner + ':' + n for n in s4.namelist() if pw.encode() in s4.read(n)]
            with zipfile.ZipFile(io.BytesIO(z.read(inner))) as s4: n4 = s4.namelist()
        else: n4 = []
    add('โฟลเดอร์ส่งงาน (ตามโจทย์ 6 ข้อ)', 'zip เปิดได้ไม่เสีย', bad is None, f'{len(names)} ไฟล์')
    items = [('1-2_link_and_account.txt', 'ข้อ 1–2 ลิงก์เว็บ + บัญชีทดสอบ'), ('3_quick_guide.pdf', 'ข้อ 3 Quick guide'), ('4_project_files.zip', 'ข้อ 4 ไฟล์งานทั้งหมด'),
             ('5_infographic.pdf', 'ข้อ 5 อินโฟกราฟิก'), ('6_slides.pdf', 'ข้อ 6 สไลด์ PDF'), ('6_slides.pptx', 'ข้อ 6 สไลด์ PPTX')]
    for fn, lab in items:
        ok = any(n.endswith('/' + fn) for n in names)
        add('โฟลเดอร์ส่งงาน (ตามโจทย์ 6 ข้อ)', lab, ok, fn if ok else f'ไม่มี {fn} → รัน SUBMIT.bat', (ROOT / 'dist/itkpt681_submission' / fn).as_uri())
    want4 = ['src/01_clean.py', 'outputs/cleaning_log.csv', 'outputs/clean/fact_sales.csv', 'outputs/figures/07_trend_monthly_rolling.png', 'README.md', 'requirements.txt']
    miss4 = [w for w in want4 if 'itkpt681/' + w not in n4]
    add('โฟลเดอร์ส่งงาน (ตามโจทย์ 6 ข้อ)', 'ข้อ 4 มีโค้ด + ข้อมูลที่ทำความสะอาดแล้ว + กราฟ', not miss4, f'{len(n4)} ไฟล์' if not miss4 else 'ขาด ' + ', '.join(miss4))
    only12 = all(w.endswith('1-2_link_and_account.txt') for w in pw_where)
    add('โฟลเดอร์ส่งงาน (ตามโจทย์ 6 ข้อ)', 'รหัสผ่านไม่หลุดไปไฟล์อื่น', only12,
        ('ใส่ไว้ในไฟล์ 1-2 ตามที่เลือก' if pw_where else 'ไม่มีรหัสผ่านในโฟลเดอร์ (แจ้งแยก)') if only12 else 'พบใน: ' + ', '.join(w for w in pw_where if not w.endswith('1-2_link_and_account.txt')))
else:
    add('โฟลเดอร์ส่งงาน (ตามโจทย์ 6 ข้อ)', 'มีโฟลเดอร์ส่งงาน', False, 'ยังไม่สร้าง → ดับเบิลคลิก SUBMIT.bat')

# 4) เว็บ (ตอนสร้างหน้า)
for path, label in [('', 'หน้าเว็บเปิดได้ (https)'), ('data/meta.json', 'ข้อมูลเว็บโหลดได้'), ('outputs/figures/07_trend_monthly_rolling.png', 'รูป EDA โหลดได้')]:
    t0 = time.time()
    try:
        with urllib.request.urlopen(URL + path, timeout=15) as r: ok, det = r.status == 200, f'HTTP {r.status} · {(time.time()-t0)*1000:.0f} ms'
    except Exception as e: ok, det = False, str(e)[:80]
    add('เว็บไซต์ (ตอนรันสคริปต์)', label, ok, det, URL + path)

manual = [('ตรวจเองก่อนส่ง', 'เปิด 6_slides.pdf, 3_quick_guide.pdf, 5_infographic.pdf ในโฟลเดอร์ส่งงาน ไล่ดูทุกหน้า'),
          ('ตรวจเองก่อนส่ง', 'ล็อกอิน judge จากมือถือ (เน็ตมือถือ) เห็น 7.12 ล. / −12.7%'),
          ('ตรวจเองก่อนส่ง', 'ลองส่งออก CSV จากเว็บ เปิดใน Excel ภาษาไทยไม่เพี้ยน'),
          ('ส่งงาน (ภายใน 16:30)', 'ส่งข้อ 1–2: ลิงก์เว็บ + user judge (คัดลอกจาก 1-2_link_and_account.txt)'),
          ('ส่งงาน (ภายใน 16:30)', 'ส่งรหัสผ่าน (ถ้าไม่ได้ใส่ในไฟล์ 1-2)'),
          ('ส่งงาน (ภายใน 16:30)', 'ส่งไฟล์ข้อ 3–6: โฟลเดอร์ itkpt681_submission (USB) หรือ itkpt681_submission.zip (Google Form/อีเมล)'),
          ('ส่งงาน (ภายใน 16:30)', 'ได้หลักฐานการส่ง (ภาพหน้าจอ/อีเมลยืนยัน)'),
          ('ซ้อม: ให้คนนอกทีมตรวจ', 'คนนอกทีมเปิดเว็บจากเครื่องของเขาเองได้'),
          ('ซ้อม: ให้คนนอกทีมตรวจ', 'เขาให้คะแนนตาม rubric แล้ว'),
          ('นำเสนอ', 'ซ้อมพูดจับเวลา 1 รอบ (5–10 นาที) · อ่าน qa_prep.pdf'),
          ('หลัง 16:30', 'เปิดไฟล์เฉลย: หาปัญหาเจอครบไหม ตัวเลขตรงไหม จดสิ่งที่พลาด')]

auto_ok = sum(c[2] for c in checks)
gen = datetime.now()
groups = {}
for g, l, ok, d, link in checks: groups.setdefault(g, []).append((l, ok, d, link))
auto_html = ''.join(f'<section class="card"><h3>{html.escape(g)}</h3>' + ''.join(
    f'<div class="row {"ok" if ok else "bad"}"><span class="ic">{"✓" if ok else "✗"}</span><div><b>{html.escape(l)}</b><small>{html.escape(d)}'
    + (f' · <a href="{html.escape(link)}" target="_blank">เปิด</a>' if link else '') + '</small></div></div>' for l, ok, d, link in items) + '</section>'
    for g, items in groups.items())
mgroups = {}
for i, (g, l) in enumerate(manual): mgroups.setdefault(g, []).append((i, l))
man_html = ''.join(f'<section class="card"><h3>{html.escape(g)}</h3>' + ''.join(
    f'<label class="row man"><input type="checkbox" data-k="m{i}"><div><b>{html.escape(l)}</b></div></label>' for i, l in items) + '</section>'
    for g, items in mgroups.items())

page = f"""<!DOCTYPE html><html lang="th"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>ส่งงาน itkpt681 — สถานะสด</title><style>
:root{{--navy:#0B1F3A;--teal:#0B7A7C;--red:#B3261E;--green:#1E7B3A;--mut:#4F5B66;--line:#DCE2E9}}
body{{margin:0;font-family:'Leelawadee UI',Tahoma,sans-serif;background:#F4F6F9;color:#16202B;font-size:15px}}
header{{background:var(--navy);color:#fff;padding:16px 22px;display:flex;flex-wrap:wrap;gap:12px 28px;align-items:center;position:sticky;top:0;z-index:2}}
header h1{{font-size:20px;margin:0;flex:1;min-width:260px}}.big{{font-size:30px;font-weight:700;color:#F2B705;font-variant-numeric:tabular-nums}}
.small{{font-size:12.5px;color:#C9D6E8}}header input{{font:inherit;width:92px;padding:3px 6px;border-radius:5px;border:0}}
.bar{{height:10px;background:#ffffff30;border-radius:5px;overflow:hidden;width:220px}}.bar i{{display:block;height:100%;background:#F2B705}}
main{{max-width:1100px;margin:auto;padding:16px 20px 40px;display:grid;grid-template-columns:repeat(auto-fit,minmax(min(480px,100%),1fr));gap:14px}}
.card{{background:#fff;border:1px solid var(--line);border-radius:10px;padding:12px 16px}}h3{{margin:0 0 6px;font-size:16px;color:var(--navy)}}
.row{{display:flex;gap:10px;padding:6px 0;border-bottom:1px solid #EEF2F6;align-items:flex-start}}.row:last-child{{border:0}}
.row small{{display:block;color:var(--mut);font-size:12.5px}}.ic{{width:22px;height:22px;border-radius:50%;color:#fff;display:flex;align-items:center;justify-content:center;flex:none;font-size:13px}}
.ok .ic{{background:var(--green)}}.bad .ic{{background:var(--red)}}.bad b{{color:var(--red)}}.pend .ic{{background:#8C97A3}}
.man{{cursor:pointer}}.man input{{width:20px;height:20px;margin:1px 2px 0;accent-color:var(--green)}}.man input:checked+div b{{text-decoration:line-through;color:var(--mut)}}
.full{{grid-column:1/-1}}button{{font:inherit;background:var(--teal);color:#fff;border:0;border-radius:6px;padding:6px 12px;cursor:pointer}}
a{{color:var(--teal)}}.late{{color:#FF8A80!important}}</style></head><body>
<header><h1>ส่งงาน itkpt681 · สถานะสด</h1>
<div><div class="small">เหลือเวลาถึงกำหนดส่ง <input id="dl" type="time" value="16:30" aria-label="เวลาส่ง"></div><div class="big" id="cd">--:--:--</div></div>
<div><div class="small">ความคืบหน้ารวม <span id="pct"></span></div><div class="bar"><i id="pb"></i></div><div class="small" id="cnt"></div></div></header>
<main>
<section class="card full"><h3>เว็บไซต์ตอนนี้ (ตรวจสดจากเบราว์เซอร์นี้) <button id="re">ตรวจอีกครั้ง</button></h3><div id="live"></div>
<small class="small" style="color:#4F5B66">ตรวจอัตโนมัติทุก 60 วินาที · <a href="{URL}" target="_blank">{URL}</a> · <a href="{REPO}" target="_blank">GitHub</a></small></section>
{man_html}
{auto_html}
<section class="card full"><small style="color:#4F5B66">ผลตรวจไฟล์/GitHub/zip ณ {gen:%d/%m/%Y %H:%M:%S} ({auto_ok}/{len(checks)} ผ่าน) — แก้งานแล้วให้รัน
commit แล้วดับเบิลคลิก <code>SUBMIT.bat</code> อีกครั้ง (สร้างโฟลเดอร์ + หน้านี้ใหม่)</small></section>
</main>
<script>
const AUTO_OK={auto_ok}, AUTO_N={len(checks)}, URL='{URL}';
const $=s=>document.querySelector(s);let liveOk=0,liveN=3;
const boxes=[...document.querySelectorAll('input[data-k]')];
boxes.forEach(b=>{{b.checked=localStorage.getItem('itk_'+b.dataset.k)==='1';b.onchange=()=>{{localStorage.setItem('itk_'+b.dataset.k,b.checked?'1':'0');prog()}}}});
$('#dl').value=localStorage.getItem('itk_dl')||'16:30';$('#dl').onchange=e=>localStorage.setItem('itk_dl',e.target.value);
function prog(){{const m=boxes.filter(b=>b.checked).length,t=AUTO_N+liveN+boxes.length,d=AUTO_OK+liveOk+m;
  $('#pct').textContent=Math.round(d/t*100)+'%';$('#pb').style.width=(d/t*100)+'%';$('#cnt').textContent=`ตรวจอัตโนมัติ ${{AUTO_OK+liveOk}}/${{AUTO_N+liveN}} · ติ๊กเอง ${{m}}/${{boxes.length}}`}}
function tick(){{const[h,mi]=$('#dl').value.split(':').map(Number),d=new Date();d.setHours(h,mi,0,0);let s=Math.round((d-new Date())/1000);
  const late=s<0;s=Math.abs(s);const f=n=>String(n).padStart(2,'0');$('#cd').textContent=(late?'เลยมา ':'')+f(Math.floor(s/3600))+':'+f(Math.floor(s%3600/60))+':'+f(s%60);$('#cd').classList.toggle('late',late||s<1800)}}
async function live(){{const items=[['','หน้าเว็บเปิดได้'],['data/meta.json','ข้อมูลเว็บ (meta.json)'],['data/cube.json','ข้อมูลกราฟ (cube.json)']];liveOk=0;
  $('#live').innerHTML=items.map(([p,l])=>`<div class="row pend" id="lv${{btoa(p||'x').replace(/=/g,'')}}"><span class="ic">…</span><div><b>${{l}}</b><small>กำลังตรวจ…</small></div></div>`).join('');
  for(const[p,l]of items){{const el=document.getElementById('lv'+btoa(p||'x').replace(/=/g,''));const t0=performance.now();
    try{{const r=await fetch(URL+p+'?t='+Date.now(),{{cache:'no-store'}});let extra='';if(p==='data/meta.json'){{const j=await r.json();extra=' · '+j.version+' · '+j.data_as_of}}
      const ok=r.ok;if(ok)liveOk++;el.className='row '+(ok?'ok':'bad');el.innerHTML=`<span class="ic">${{ok?'✓':'✗'}}</span><div><b>${{l}}</b><small>HTTP ${{r.status}} · ${{Math.round(performance.now()-t0)}} ms${{extra}} · ตรวจ ${{new Date().toLocaleTimeString('th-TH')}}</small></div>`}}
    catch(e){{el.className='row bad';el.innerHTML=`<span class="ic">✗</span><div><b>${{l}}</b><small>เชื่อมต่อไม่ได้: ${{e.message}} (ตรวจอินเทอร์เน็ต)</small></div>`}}}}prog()}}
$('#re').onclick=live;tick();setInterval(tick,1000);prog();live();setInterval(live,60000);
</script></body></html>"""
out = ROOT / 'SUBMIT_NOW.html'; out.write_text(page, encoding='utf-8')
print(f'{out} · ตรวจอัตโนมัติผ่าน {auto_ok}/{len(checks)}')
for g, l, ok, d, _ in checks:
    if not ok: print('  ✗', g, '|', l, '|', d)
