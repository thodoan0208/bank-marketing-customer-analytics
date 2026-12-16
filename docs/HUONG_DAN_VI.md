# Hướng dẫn từng bước – Bank Marketing Customer Analytics V2

## 1. Giữ nguyên project cũ
Repository hiện tại là bank-marketing-customer-analytics. Phiên bản BankMarketing năm 2024 được giữ trong legacy/, cùng nhánh backup-before-v2-layout-20261216. V2 nằm ở root với các thư mục riêng. Dữ liệu public của ngân hàng Bồ Đào Nha từ UCI, không phải dữ liệu nội bộ Sacombank/THACO.

## 2. Chạy Colab
Download ZIP, mở https://colab.research.google.com/ và New notebook. Tên Bank_Marketing_V2.ipynb. Upload ZIP bằng Files > Upload (chưa giải nén trên máy).
Cell 1:
```python
!unzip -o /content/Bank_Marketing_Customer_Analytics_V2.zip -d /content
%cd /content/bank_marketing_v2
!ls
!pip install -r requirements.txt
```
Nếu cần restart runtime, chạy lại %cd. Các phiên bản đã chạy local Python 3.12; Colab có thể khác, chưa kiểm tra trực tiếp. 
Cell 2:
```python
!python -m src.pipeline
```
Cell 3:
```python
!python -m src.model
```
Cell 4:
```python
!python -m src.analyze
!python -m unittest discover -v
!python -m src.build_notebooks
```
Cell 5:
```python
import pandas as pd
from IPython.display import display, Image
display(pd.read_csv('reports/business_kpis.csv'))
display(pd.read_csv('reports/test_metrics.csv'))
display(Image(filename='assets/dashboard_preview.png'))
```
Kiểm tra kết quả test (24/24 chạy local), số dòng 45,211 và 5,289 subscriptions. Mô hình có kết quả phụ thuộc phiên bản thư viện, không sửa score để làm đẹp.

## 3. Hiểu 3 notebooks
01: dữ liệu 16 input + y, key record_id không phải customer ID; đọc SQL và đối chiếu đếm.
02: KPI, phân nhóm age/balance, contact frequency, chi-square (không quan hệ nhân quả).
03: train 60% đầu, validation 20% kế, test 20% cuối theo thứ tự dữ liệu; không split random nhằm hạn chế trộn các giai đoạn; chọn mô hình bằng AP trên validation. Không dùng duration và các thông tin liên hệ hiện tại. Test rate tăng mạnh, probability chưa calibrated. 
Muốn chạy từng notebook trên Colab, upload ZIP và chạy setup pipeline/model/analyze trong cùng phiên; sau đó Run all notebook tương ứng. Chỉ lưu output bạn thực sự đã chạy.

## 4. Lưu kết quả và đưa GitHub
Trong Colab tạo cell:
```python
%cd /content
!zip -r Bank_Marketing_Executed.zip bank_marketing_v2 -x "*/__pycache__/*"
from google.colab import files
files.download("Bank_Marketing_Executed.zip")
```
Giải nén. Repository hiện tại đã được tổ chức tại https://github.com/thodoan0208/bank-marketing-customer-analytics. Không cần tạo repo mới hay upload lại toàn bộ. Nếu cập nhật kết quả Colab, chỉ cập nhật các file cần đổi vào đúng thư mục. Không upload ZIP hoặc dồn file vào root. Nếu muốn khởi tạo một bản sao độc lập khác, dùng Git CLI (repository mới phải tồn tại):
```bash
git init
git add .
git commit -m "Add banking analytics V2"
git branch -M main
git remote add origin https://github.com/thodoan0208/bank-marketing-customer-analytics-v2.git
git push -u origin main
```
Notebook Colab của bạn (có output) có thể lưu riêng bằng File > Download > Download .ipynb và upload vào notebooks/04_colab_execution.ipynb. Không ghi đè dự án gốc.
 
## 5. Power BI
Import data/processed/record_metrics.csv, test_predictions.csv và các report CSV cần thiết. Đọc powerbi/DASHBOARD_SPEC.md, nhập từng measure DAX, xây 4 trang và so sánh kết quả. DAX là blueprint chưa chạy Desktop, không có PBIX. PNG là preview Python. Chỉ ghi Power BI dashboard completed sau khi bạn tự dựng và validate.

## 6. LinkedIn & website
Project: **Bank Marketing Customer Analytics V2 — Independent Portfolio**
Description: An independent public-data case study using the UCI Bank Marketing dataset to explore campaign response, customer segments, SQL analytical marts and leakage-aware classification. Compared three models using source-order validation and evaluated ranking and classification on a held-out test set. Includes data quality checks, subgroup diagnostics and a dashboard design specification. No actual bank implementation or marketing uplift is claimed.
Skills: SQL, Python, Machine Learning, Statistical Analysis, Banking Analytics.
Gắn URL repo mới sau khi upload. Đính kèm ảnh preview hoặc Power BI đã tự thực hiện. Giữ bài BankMarketing cũ riêng.

## 7. Trả lời phỏng vấn
Q: Vì sao không dùng duration? A: Chỉ biết sau cuộc gọi, gây leakage nếu dự đoán trước liên hệ.
Q: Vì sao AP thay vì accuracy? A: target lệch lớp, AP phản ánh precision/recall khi rank nhóm positive; so với prevalence baseline.
Q: Vì sao test prevalence cao hơn train? A: Dữ liệu theo thứ tự nguồn có shift; không chứng minh nguyên nhân, cần timestamp đầy đủ và prospective validation.
Q: Lift 1.40x có phải tăng doanh thu? A: Không. Top decile có response 44.31% vs 31.58% toàn test; đây là retrospective ranking, không causal uplift.
Q: Lên production thế nào? A: Cần xác minh feature thời điểm scoring, consent, privacy, fairness, calibration, cost-benefit, drift monitoring, thử nghiệm có kiểm soát. Không triển khai model này trên khách hàng thật.
