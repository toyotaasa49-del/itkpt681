// Power Query: โหลด CSV สะอาดจาก outputs/clean (UTF-8 = 65001)
// ใช้พารามิเตอร์ ProjectRoot = "C:\itkpt681" เพื่อย้ายเครื่องได้
let Source = Csv.Document(File.Contents(ProjectRoot & "\outputs\clean\fact_sales.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Promoted = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    Typed = Table.TransformColumnTypes(Promoted, {
      {"order_id", type text}, {"line_no", Int64.Type}, {"order_date", type date}, {"store_id", type text},
      {"customer_id", type text}, {"channel", type text}, {"payment_method", type text}, {"product_id", type text},
      {"quantity", Int64.Type}, {"unit_price", type number}, {"discount_pct", type number}, {"in_scope", type logical},
      {"is_return", type logical}, {"unit_cost", type number}, {"category", type text}, {"sub_category", type text},
      {"brand", type text}, {"gross_sales", type number}, {"discount_amt", type number}, {"net_sales", type number},
      {"cogs", type number}, {"gross_profit", type number}, {"year", Int64.Type}, {"month", type date}, {"customer_segment", type text}})
in Typed
// dim_product / dim_store / dim_customer: รูปแบบเดียวกัน เปลี่ยนชื่อไฟล์ ให้ Power BI ตรวจชนิดอัตโนมัติ
