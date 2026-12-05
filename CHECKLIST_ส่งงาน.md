# Checklist ส่งงาน — itkpt681

| # | รายการ | ไฟล์ / ลิงก์ | สถานะ |
|---|---|---|---|
| 1 | URL ระบบ https เปิดจากเครือข่ายอื่น/มือถือได้ | https://toyotaasa49-del.github.io/itkpt681/ | ☑ ออนไลน์แล้ว ทดสอบล็อกอิน/ตัวเลข/รูปครบ (โหลดข้อมูลจริง ~0.9 วินาที) |
| 2 | บัญชีทดสอบกรรมการ ดู + ส่งออก แก้ไขไม่ได้ | `judge` / รหัสใน `JUDGE_ACCOUNT.local.txt` (ไม่ขึ้น GitHub) | ☑ ทดสอบล็อกอินถูก/ผิดแล้ว |
| 3 | Source code zip + GitHub (notebook, แอป, requirements.txt, README) | `src/`, `notebooks/01_data_prep_eda.ipynb/.html`, `index.html`, `requirements.txt`, `README.md` · zip: `git archive -o ../itkpt681.zip HEAD` | ☑ https://github.com/toyotaasa49-del/itkpt681 |
| 4 | ผลลัพธ์ CSV + PNG | `outputs/clean`, `outputs/quality`, `outputs/eda`, `outputs/marts`, `outputs/figures` (14 ภาพ) | ☑ |
| 5 | Data Dictionary CSV/Excel + หน้าในเว็บ | `docs/data_dictionary.csv/.xlsx` (48 ฟิลด์) · แท็บ “พจนานุกรมข้อมูล” | ☑ |
| 6 | Quick Guide 1 หน้า (PDF) | `docs/quick_guide.pdf` | ☑ (สร้างใหม่ด้วย URL จริง) |
| 7 | Infographic 1 หน้า (PDF/PNG) | `docs/infographic.pdf`, `docs/infographic.png` | ☑ (สร้างใหม่ด้วย URL จริง) |
| 8 | สไลด์ PDF + PPTX | `docs/slides.pdf`, `docs/slides.pptx` (10 หน้า + โน้ตผู้พูด ~8–9 นาที) | ☑ (สร้างใหม่ด้วย URL จริง) |
| 9 | Power BI | `powerbi/itkpt681.pbip`: โมเดล (6 ตาราง, 20 measures, 4 ความสัมพันธ์, ปิด auto date/time) + รายงาน 5 หน้า 42 visuals · ตรวจด้วย DAX ตรงยอดควบคุม | ☑ |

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

## ไฟล์ส่งงานรวม
`dist/itkpt681.zip` สร้างด้วย `python src/build_package.py` (ไม่มี data_raw และรหัสผ่านกรรมการ)

## ก่อนส่ง
1. สร้าง repo `itkpt681` บน GitHub → push → Settings › Pages › main / root
2. รัน `python src/build_slides.py "<URL จริง>"` และ `python src/build_docs.py "<URL จริง>"` แล้วแก้ URL ใน README/Checklist
3. เปิด URL จากมือถือ ล็อกอิน `judge` ตรวจหน้าภาพรวมขึ้นตัวเลข 7.12 ล. / −12.7%
