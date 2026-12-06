# itkpt681 — สยามมาร์ท รีเทล: วิเคราะห์ยอดขาย 2567–2568

> ชุดซ้อม · สร้างด้วย ProjectKit · ข้อมูลถึง 31 ธ.ค. 2568 · v1.0

## สรุปผล (ตัวเลขชุดเดียวกันทั้ง Notebook / เว็บ / Power BI / สไลด์)
| | 2567 | 2568 | เปลี่ยน |
|---|---:|---:|---:|
| ยอดขายสุทธิ (บาท) | 7,146,457.10 | 7,123,225.50 | −0.3% |
| กำไรขั้นต้น (บาท) | 1,998,855.51 | 1,744,934.16 | −12.7% |
| GM % · อัตราส่วนลด | 28.0% · 4.2% | 24.5% · 8.8% | |

1. กำไรหายเกือบทั้งหมดจาก **ของใช้ส่วนตัว** (−270,041 บาท) จากการลดราคาทั้งหมวด
2. **Online +61% / LINE +58%** แต่ GM ต่ำกว่าหน้าร้าน ~5.5 จุด
3. **S013 ขอนแก่น 1, S017 ขอนแก่น 5, S022 ภูเก็ต 2** ยอด 3 เดือนเลื่อนต่ำกว่าปีก่อน ≥15% ต่อเนื่อง
4. โปรของใช้ส่วนตัว **ไม่คุ้ม**: ส่วนลดเพิ่ม 326,664 บาท ได้ชิ้นเพิ่ม ~395 ชิ้น
5. **Platinum** ซื้อ 863 บาท/บิล vs Silver 464 (ความถี่เท่ากัน) · ลูกค้าทั่วไป 26.5% ของยอดขาย

รายละเอียด: `outputs/answers.md` · ข้อเสนอแนะพร้อมเจ้าของ/เวลา: `docs/slides.pdf` หน้า 10

## ลิงก์และบัญชี
- **เว็บ:** https://toyotaasa49-del.github.io/itkpt681/ (GitHub Pages, เปิดจากมือถือได้)
- **บัญชีกรรมการ:** `judge` — สิทธิ์ดูและส่งออกเท่านั้น แก้ไขข้อมูลไม่ได้ (เว็บเป็น static) · รหัสผ่านแจ้งแยก ไม่อยู่ใน repo

## ส่งงาน
ดับเบิลคลิก `BUILD_ALL.bat` = สร้างใหม่ทั้งหมด + commit/push + โฟลเดอร์ส่งงาน คัดลอกไป `D:\itkpt681_submission\` · หรือ commit + push แล้วดับเบิลคลิก `SUBMIT.bat` → ส่ง `dist/itkpt681_submission/` (หรือ `.zip`) · รายละเอียดใน `CHECKLIST_ส่งงาน.md`

## โครงสร้าง
| ที่อยู่ | เนื้อหา |
|---|---|
| `data_raw/` | ไฟล์ต้นฉบับ 4 ไฟล์ (ไม่แก้ไข, ไม่ commit) |
| `src/01_clean.py` | ทำความสะอาด → `outputs/clean/` (star schema), `outputs/cleaning_log.csv` (24 ขั้น ก่อน-หลัง), `outputs/quality_report.txt` |
| `src/02_analysis.py` | คำตอบ 5 ข้อ → `outputs/answers.md`, `outputs/marts/` |
| `src/03_eda.py` | หลักฐานคุณภาพ `outputs/quality/`, EDA `outputs/eda/`, กราฟ 14 ภาพ `outputs/figures/`, `docs/data_dictionary.csv/.xlsx`, ตัวอย่าง `outputs/sample/` |
| `src/04_web_data.py` | JSON สำหรับเว็บ → `data/` (cube รวมยอดล่วงหน้า 863 KB) |
| `src/make_notebook.py` | สร้าง+รัน `notebooks/01_data_prep_eda.ipynb` และ `.html` (รันทุกขั้นตามลำดับ) |
| `src/build_slides.py` | `docs/slides.pptx` + `.pdf` (10 หน้า มีโน้ตผู้พูด) |
| `src/build_docs.py` | `docs/quick_guide.pdf`, `docs/infographic.pdf/.png` |
| `src/build_qa.py` | `docs/qa_prep.pdf` สคริปต์พูดพร้อมเวลา + คำถาม-คำตอบ 13 ข้อ |
| `src/build_submit_list.py` | `SUBMIT_NOW.html` รายการส่งงานแบบสด (นับถอยหลัง, ตรวจเว็บ/ไฟล์/GitHub/zip อัตโนมัติ) |
| `src/build_package.py` | โฟลเดอร์ส่งงานตามโจทย์ 6 ข้อ `dist/itkpt681_submission/` + `.zip` |
| `BUILD_ALL.bat` / `src/build_all.py` | ปุ่มเดียวทำทุกอย่าง: pipeline → notebook → สไลด์/เอกสาร → commit/push → โฟลเดอร์ส่งงาน → คัดลอกไป D:\ (ตรวจ SHA-256) |
| `SUBMIT.bat` | ดับเบิลคลิกเดียว: สร้างโฟลเดอร์ส่งงาน + ตรวจทุกอย่าง (`SUBMIT_NOW.html`) |
| `index.html` | เว็บแดชบอร์ด (ไฟล์เดียว ไม่มีไลบรารีภายนอก) |
| `powerbi/` | โมเดล Power BI: Power Query, ความสัมพันธ์, DAX 20 measures, `build_report.py` (หน้า PBIR 5 หน้า) |

## วิธีรัน (ทำซ้ำได้ทั้งหมด)
```powershell
python -m pip install -r requirements.txt
python src/make_notebook.py          # = 01_clean → 02_analysis → 03_eda → 04_web_data + notebook/HTML
python src/build_slides.py "https://toyotaasa49-del.github.io/itkpt681/"
python src/build_docs.py   "https://toyotaasa49-del.github.io/itkpt681/"
python -m http.server 8000           # เปิด http://localhost:8000
```
หรือรันสคริปต์ทีละตัว: `python src/01_clean.py` → `02_analysis.py` → `03_eda.py` → `04_web_data.py`

## กติกาข้อมูล
- quantity ติดลบ = รับคืน → เก็บ (หักยอด) · customer_id ว่าง = ลูกค้าทั่วไป → เก็บ
- `in_scope = FALSE`: จำนวน 888/999/1000 (25 แถว) และสินค้า P09xx ที่ไม่มีในทะเบียน (288 แถว) — ไม่นับในทุกตัวเลข
- FK หลังทำความสะอาด: สินค้า 99.6% · สาขา 99.97% · ลูกค้า 99.78% (เกณฑ์ ≥ 99%)
- ข้อจำกัด: ใบเสร็จสุ่ม (ใช้ดูแนวโน้ม/สัดส่วน) · ไม่มีค่าขนส่ง/ค่าแพลตฟอร์ม · ประเมินโปรด้วยหมวดอื่นเป็นกลุ่มเทียบ

## เว็บแดชบอร์ด
- ภาพรวม → การ์ดสัญญาณ → หน้าคำถาม 1–5 (1 คลิก), breadcrumb "หน้าแรก", ตัวกรอง 6 ตัว + ล้างตัวกรอง
- ตาราง: เรียง/ค้นหา/ส่งออก CSV (UTF-8 BOM, หัวไฟล์ระบุตัวกรองและเวอร์ชัน) · ส่งออก PDF ผ่านการพิมพ์
- สถานะ: กำลังโหลด / ไม่พบข้อมูล (มีลิงก์ล้างตัวกรอง) / โหลดล้มเหลว (ปุ่มลองใหม่)
- ประสิทธิภาพ (วัดด้วย `performance.now()` แสดงท้ายหน้า): โหลดข้อมูล 867 ms บน GitHub Pages (24 ms local) · เปลี่ยนหน้า/ตัวกรอง 2–34 ms

## Power BI
`powerbi/itkpt681.pbip` — semantic model (TMDL ส่งออกจาก Power BI Modeling MCP) + รายงาน 5 หน้า (PBIR สร้างด้วย `powerbi/build_report.py`)
เปิดแล้ว: ตั้งพารามิเตอร์ `ProjectRoot` เป็นโฟลเดอร์ repo (ค่าเริ่มต้น `C:\itkpt681`) → Refresh · ตรวจตัวเลขเทียบ `outputs/quality_report.txt`
