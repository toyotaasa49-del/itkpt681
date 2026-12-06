# Checklist ส่งงาน — itkpt681

## ปุ่มเดียวทำทุกอย่าง (แนะนำ)
ดับเบิลคลิก **`BUILD_ALL.bat`** (~1 นาที) → สร้างข้อมูล/notebook/สไลด์/เอกสารใหม่ทั้งหมด → commit + push → โฟลเดอร์ส่งงาน → คัดลอกไป **`D:\itkpt681_submission\`** + **`D:\itkpt681_submission.zip`** (ตรวจ SHA-256 ทุกไฟล์) → เปิดโฟลเดอร์และ `SUBMIT_NOW.html`
ตัวเลือก: `--with-password` (ใส่รหัสผ่านในข้อ 2) · `--no-push` (ไม่มีเน็ต) · `--dest E:\` (USB ไดรฟ์อื่น)

## ส่งงานคลิกเดียว (ไม่สร้างใหม่ ใช้ commit ล่าสุด)
1. `git add -A` → `git commit -m "..."` → `git push` (ไฟล์ข้อ 4 สร้างจาก commit ล่าสุด)
2. ดับเบิลคลิก **`SUBMIT.bat`** → ได้ `dist/itkpt681_submission/` + `dist/itkpt681_submission.zip` และเปิด `SUBMIT_NOW.html` (ตรวจอัตโนมัติ + นับถอยหลัง)
   ต้องการใส่รหัสผ่านในข้อ 2 ด้วย: `SUBMIT.bat --with-password`
3. ส่งโฟลเดอร์ (USB) หรือ zip (Google Form/อีเมล) · ข้อ 1–2 คัดลอกข้อความจาก `1-2_link_and_account.txt`

## สิ่งที่ส่งตามโจทย์ 6 ข้อ
| ข้อ | สิ่งที่ส่ง | ไฟล์ในโฟลเดอร์ส่งงาน | ต้นทาง |
|---|---|---|---|
| 1 | ลิงก์เว็บ | `1-2_link_and_account.txt` | https://toyotaasa49-del.github.io/itkpt681/ |
| 2 | บัญชีทดสอบ | `1-2_link_and_account.txt` | user `judge` · รหัสใน `JUDGE_ACCOUNT.local.txt` (ไม่ขึ้น GitHub) |
| 3 | Quick guide PDF 1 หน้า | `3_quick_guide.pdf` | `python src/build_docs.py` |
| 4 | ไฟล์งานทั้งหมด (โค้ด + ข้อมูลสะอาด + กราฟ) | `4_project_files.zip` | `git archive` ของ commit ล่าสุด (รวม notebook, Power BI, data dictionary) |
| 5 | อินโฟกราฟิก 1 หน้า | `5_infographic.pdf` + `.png` | `python src/build_docs.py` |
| 6 | สไลด์ | `6_slides.pdf` + `.pptx` | `python src/build_slides.py` |

ไม่ใส่ในโฟลเดอร์ส่งงาน: ไฟล์ต้นฉบับ `data_raw/`, `qa_prep.pdf` (โน้ตเตรียมตอบคำถามของทีม)

## เทียบเกณฑ์ให้คะแนน
| เกณฑ์ | หลักฐาน |
|---|---|
| 3.5.1 ความครบถ้วน | `outputs/quality/profile_missing_before_after.csv`, `shape.csv`, `key_missing.csv`, `duplicates_before_after.csv`, `fk_check.csv`, กราฟ 01–02 |
| 3.5.1 ทำความสะอาด/outlier | `outputs/cleaning_log.csv` (24 ขั้น ก่อน-หลัง+เหตุผล), `outliers_before_after.csv`, `reconciliation.csv`, กราฟ 03 |
| 3.5.1 พจนานุกรม/pipeline | `docs/data_dictionary.*`, `src/make_notebook.py`, `requirements.txt` (pin เวอร์ชัน), `outputs/sample/` |
| 3.5.2 EDA | `outputs/eda/summary_stats.csv`, กราฟ 04–14, `relationships.csv`, `facet_gender_age_*.csv`, notebook ส่วน 4–6 |
| 3.5.3 สื่อสาร | เว็บ: What/So what/Now what ทุกหน้า, ภาพรวม → รายละเอียด, ตัวกรอง/ค้นหา/เรียง/CSV/PDF, สถานะโหลด/ว่าง/ผิดพลาด, data-as-of + เวอร์ชันท้ายหน้า |
| 3.5.4 ใช้งานง่าย | ≤ 1–3 คลิกถึงคำตอบ, breadcrumb, แท็บ “วิธีใช้”, focus ring คีย์บอร์ด, aria-label, คอนทราสต์ AA, รองรับมือถือ |
| 3.5.6 ประสิทธิภาพ | ท้ายเว็บแสดงเวลาโหลด/อัปเดต (วัดจริงบน GitHub Pages: โหลด 867 ms, อัปเดต ≤ 35 ms · local: โหลด 24 ms) · cube รวมยอดล่วงหน้า 19,285 แถวแทน 71,885 |
| 3.5.7 สไลด์ | Problem (2) → Method (3) → Findings 1–5 (4–8) → ระบบ (9) → Recommendations เจ้าของ/เวลา/เป้า (10) |
