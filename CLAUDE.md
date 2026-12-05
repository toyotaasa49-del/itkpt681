# itkpt681 — สยามมาร์ท รีเทล (ชุดซ้อม)

แบบอย่างงานครบชุด: `D:\ProjectKit\02_ตัวอย่าง_RetailSales\` (เริ่มที่ `00_อ่านก่อน.md`)
โจทย์: https://claude.ai/artifact/4vEWrzB8WsYwoiLMKgNiWW  — ห้ามเปิดไฟล์เฉลยก่อน 16:30

## Pipeline (ทำซ้ำได้)
1. `python src/01_clean.py`   data_raw/ → outputs/clean/ (star schema) + outputs/cleaning_log.csv + quality_report.txt
2. `python src/02_analysis.py` → outputs/answers.md + outputs/marts/
ห้ามแก้ไฟล์ใน data_raw/ ทุกการแก้ข้อมูลต้องลงใน cleaning_log พร้อมเหตุผลและก่อน-หลัง

## Power BI ผ่าน MCP (`powerbi-modeling`, @microsoft/powerbi-modeling-mcp)
- ครั้งแรกต้องให้ผู้ใช้ยอมรับ EULA เอง (เครื่องมือ `accept_eula`) — อย่ายอมรับแทน
- เปิด Power BI Desktop ก่อน แล้วเชื่อม: "Connect to '<ชื่อไฟล์>' in Power BI Desktop"
- ไฟล์งาน: `powerbi/itkpt681.pbip` (บันทึกเป็น PBIP ให้ git ติดตามได้ เหมือนตัวอย่าง)
- สเปก: `powerbi/power_query_sources.m` (โหลด CSV, พารามิเตอร์ ProjectRoot), `powerbi/relationships.txt`, `powerbi/DAX_measures.txt`
- ปิด Auto date/time ใช้ตาราง Date ของเราเอง และ mark as date table
- หน้ารายงาน: MCP แก้ได้เฉพาะ semantic model; หน้ารายงานสร้างด้วย `python powerbi/build_report.py` (PBIR) ต้อง Save as PBIP และปิด Desktop ก่อนรัน แล้วเปิดใหม่
- Date[YearMonth] สร้างจาก YEAR/MONTH ห้ามใช้ FORMAT "yyyy-mm" (locale th-TH ได้ปี พ.ศ.)
- ตรวจผลด้วย DAX query เทียบตัวเลขใน `outputs/quality_report.txt` (2024 Net 7,146,457.10 / GP 1,998,855.51; 2025 Net 7,123,225.50 / GP 1,744,934.16)

## กติกาข้อมูลที่ต้องจำ
- quantity ติดลบ = รับคืน → เก็บไว้; customer_id ว่าง = ลูกค้าทั่วไป → เก็บไว้
- ทุก measure ต้องกรอง `fact_sales[in_scope] = TRUE`
- บัญชีกรรมการเก็บใน `JUDGE_ACCOUNT.local.txt` (ไม่ขึ้น GitHub) ห้ามใส่รหัสผ่านในไฟล์ที่ commit
