"""สร้าง notebooks/01_data_prep_eda.ipynb (รันทั้ง pipeline + แสดงหลักฐาน) แล้ว execute และ export HTML
รัน: python src/make_notebook.py
"""
from pathlib import Path
import nbformat as nbf
from nbclient import NotebookClient
from nbconvert import HTMLExporter

ROOT = Path(__file__).resolve().parents[1]
NB = ROOT / "notebooks/01_data_prep_eda.ipynb"
md, code = nbf.v4.new_markdown_cell, nbf.v4.new_code_cell
cells = [
md("""# สยามมาร์ท รีเทล — เตรียมข้อมูล ทำความสะอาด และสำรวจข้อมูล (itkpt681)
**ขอบเขต:** ข้อมูลสุ่มใบเสร็จ 1 ม.ค. 2567 – 31 ธ.ค. 2568 · 24 สาขา · 4 ไฟล์ใน `data_raw/` (ไม่แก้ไขต้นฉบับ)

| ขั้น | สคริปต์ | ผลลัพธ์ |
|---|---|---|
| 1 | `src/01_clean.py` | `outputs/clean/*.csv` (star schema), `outputs/cleaning_log.csv`, `outputs/quality_report.txt` |
| 2 | `src/02_analysis.py` | `outputs/answers.md`, `outputs/marts/*` |
| 3 | `src/03_eda.py` | `outputs/quality/*`, `outputs/eda/*`, `outputs/figures/*.png`, `docs/data_dictionary.*`, `outputs/sample/*` |
| 4 | `src/04_web_data.py` | `data/*.json` สำหรับเว็บแดชบอร์ด |

รันทั้งหมด: `python -m pip install -r requirements.txt` แล้ว Run All notebook นี้ (หรือรันสคริปต์ตามลำดับ)"""),
code("""import sys, platform, pandas as pd, numpy as np, matplotlib
from pathlib import Path
from IPython.display import display, Markdown, Image
ROOT = Path.cwd().parent if Path.cwd().name == 'notebooks' else Path.cwd()
pd.set_option('display.max_columns', 30); pd.set_option('display.width', 200)
print('Python', platform.python_version(), '| pandas', pd.__version__, '| numpy', np.__version__, '| matplotlib', matplotlib.__version__)
import runpy
def run(script):
    runpy.run_path(str(ROOT / 'src' / script), run_name='__main__')
csv = lambda p: pd.read_csv(ROOT / p, encoding='utf-8-sig')
fig = lambda n: display(Image(filename=str(ROOT / 'outputs/figures' / n)))"""),
md("## 1. ทำความสะอาดข้อมูล (01_clean.py)\nทุกการแก้ไขบันทึกเหตุผลและตัวอย่างก่อน-หลังใน `cleaning_log.csv`"),
code("run('01_clean.py')\ndisplay(csv('outputs/cleaning_log.csv'))"),
md("## 2. ความครบถ้วน (Completeness)\n### 2.1 Shape และชนิดข้อมูล ก่อน-หลัง"),
code("display(csv('outputs/quality/shape.csv'))\nprof = csv('outputs/quality/profile_missing_before_after.csv')\ndisplay(prof[prof.stage.str.startswith('หลัง')])"),
md("### 2.2 % ค่าว่างต่อคอลัมน์ (ก่อน) และคีย์สำคัญหลังทำความสะอาด\nเกณฑ์: คีย์ ≤ 1%, ฟีเจอร์สำคัญ ≤ 5% · customer_id ว่างเป็น **ความหมายทางธุรกิจ** (ไม่ใช้บัตร) ไม่ใช่ข้อมูลขาด"),
code("run('02_analysis.py'); run('03_eda.py')\ndisplay(prof[(prof.stage.str.startswith('ก่อน')) & (prof.missing_pct > 0)])\ndisplay(csv('outputs/quality/key_missing.csv'))\nfig('01_missing_by_column_before.png'); fig('02_missing_pattern.png')\ndisplay(csv('outputs/quality/missing_cooccurrence.csv'))"),
md("### 2.3 ข้อมูลซ้ำ และความสัมพันธ์ข้ามตาราง (FK ≥ 99%)"),
code("display(csv('outputs/quality/duplicates_before_after.csv'))\ndisplay(csv('outputs/quality/fk_check.csv'))"),
md("## 3. Outliers และความสอดคล้องเชิงตัวเลข\nใช้ IQR 1.5 ตรวจหา แล้วใช้กฎธุรกิจตัดสิน: ค่าที่ผิดรูปแบบ (×100, %, 888/999/1000) แก้หรือตัด; ค่าที่สูงจริง (สินค้าราคาสูง) เก็บไว้"),
code("display(csv('outputs/quality/outliers_before_after.csv'))\nfig('03_outliers_before_after.png')\ndisplay(csv('outputs/quality/reconciliation.csv'))\ndisplay(csv('outputs/quality/control_totals_by_year.csv'))"),
md("## 4. สำรวจข้อมูล (EDA)\n### 4.1 ภาพรวมและสถิติสรุป"),
code("display(csv('outputs/eda/dataset_overview.csv'))\ndisplay(csv('outputs/eda/summary_stats.csv'))\nfig('04_hist_order_value_items.png'); fig('05_box_order_value_by_group.png')"),
md("### 4.2 สัดส่วนหมวด (class balance)"),
code("display(csv('outputs/eda/category_balance.csv'))\nfig('06_class_balance.png')"),
md("### 4.3 แนวโน้มเวลา ความสัมพันธ์ และการเปรียบเทียบข้ามกลุ่ม"),
code("fig('07_trend_monthly_rolling.png'); fig('08_corr_heatmap.png'); display(csv('outputs/eda/relationships.csv'))\nfig('09_scatter_discount_gm_area.png'); fig('10_compare_region_channel.png')"),
md("### 4.4 แบ่งชั้น เพศ × ช่วงอายุ"),
code("display(csv('outputs/eda/facet_gender_age_sales_per_customer.csv')); fig('11_facet_gender_age.png')"),
md("## 5. คำตอบคำถามธุรกิจ 5 ข้อ"),
code("fig('12_gp_change_by_category.png'); fig('13_store_rolling_yoy_heatmap.png'); fig('14_segment_basket.png')\ndisplay(Markdown((ROOT / 'outputs/answers.md').read_text(encoding='utf-8')))"),
md("""## 6. สรุป Insight (What → So what → Now what)
1. **ยอดขายทรงตัว (−0.3%) แต่กำไรขั้นต้นลด 12.7%** (GM 28.0% → 24.5%) เพราะโปรหมวดของใช้ส่วนตัวลด ~20% ทุกรายการ → **หยุดลดทั้งหมวด** ภายใน Q1/2569 (ฝ่ายการตลาด)
2. **Online +61% / LINE +58%** แต่ GM ต่ำกว่าหน้าร้าน ~5.5 จุด จากส่วนลด 13% vs 7% → ลงทุน Online พร้อมเพดานส่วนลด (ฝ่ายอีคอมเมิร์ซ)
3. **S013 ขอนแก่น 1 (−38% ครึ่งปีหลัง), S017 ขอนแก่น 5 (−23%), S022 ภูเก็ต 2 (−16%)** ยังต่ำอยู่ ณ ธ.ค. → ผู้จัดการภาคลงพื้นที่ภายใน ม.ค. 2569
4. **ส่วนลด +1 จุด → GM −0.79 จุด ภายในหมวด** โปรของใช้ส่วนตัวเพิ่มชิ้นได้แค่ ~395 ชิ้น แลกส่วนลด 326,664 บาท → ใช้โปรเฉพาะสินค้า/สมาชิก
5. **Platinum ซื้อ 863 บาท/บิล vs Silver 464** ความถี่เท่ากัน → สิทธิ์ตามขนาดตะกร้า, ชวนลูกค้าทั่วไป (26.5% ของยอด) สมัครสมาชิก

**ข้อจำกัด:** ข้อมูลเป็นตัวอย่างสุ่มใบเสร็จ ยอดเงินต่ำกว่ายอดจริง ใช้ดูแนวโน้ม/สัดส่วนได้; ไม่มีค่าขนส่ง/ค่าแพลตฟอร์มออนไลน์; รายเดือนระดับสาขาแกว่งมาก จึงใช้ค่าเลื่อน 3 เดือน"""),
code("run('04_web_data.py')"),
]
nb = nbf.v4.new_notebook(cells=cells, metadata={"kernelspec": {"name": "python3", "display_name": "Python 3", "language": "python"},
                                                 "language_info": {"name": "python"}})
NotebookClient(nb, timeout=900, kernel_name="python3", resources={"metadata": {"path": str(ROOT / "notebooks")}}).execute()
nbf.write(nb, NB)
body, _ = HTMLExporter().from_notebook_node(nb)
(ROOT / "notebooks/01_data_prep_eda.html").write_text(body, encoding="utf-8")
print("notebook executed ->", NB)
