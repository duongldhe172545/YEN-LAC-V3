# OK Computer - D2Com Pilot Yên Lạc GD1
# Quick Start Guide: Streamlit Demo V5.0.2

**Version:** V5.0.2  
**Date:** 2025-12-25  
**Document Type:** Quick Start (1 page)  
**Target Audience:** New Users, Demo Presenters

---

## ⚡ 11 DÒNG LỆNH: TỪ 0 → STREAMLIT

### Linux
```bash
# 1-2. Vào thư mục repo
cd d2com-pilot-yen-lac-work/d2com-pilot-yen-lac

# 3. Tạo venv
python -m venv .venv --copies

# 4. Kích hoạt
source .venv/bin/activate

# 5. Cài dependencies
pip install -r requirements.txt

# 6. Set PYTHONPATH
export PYTHONPATH="$(pwd)/code"

# 7. Validate registry
python code/scripts/validate_registry.py --repo_root .

# 8. Reset demo data (out-of-box clean state)
python code/scripts/reset_demo_data.py --repo_root .

# 9. Preflight demo (KHÔNG có --source_batch_id)
python code/scripts/preflight_templates.py --repo_root . --template_code A7_events_evt_star --input_csv demo_inputs/events/events_demo.csv

# 10. Ingest events (CÓ --source_batch_id)
python code/scripts/ingest_events.py --repo_root . --input_csv demo_inputs/events/events_demo.csv --source_batch_id DEMO_OUTOFBOX_001

# 11. KPI Pulse
python code/scripts/demo_kpi_pulse.py --repo_root .

# 12. Chạy Streamlit
streamlit run code/ok_computer/app.py
```

### Windows (PowerShell)
```powershell
# 1-2. Vào thư mục repo
cd d2com-pilot-yen-lac-work\d2com-pilot-yen-lac

# 3. Tạo venv
python -m venv .venv

# 4. Kích hoạt
.\.venv\Scripts\Activate.ps1

# 5. Cài dependencies
pip install -r requirements.txt

# 6. Set PYTHONPATH
$env:PYTHONPATH="$(Get-Location)\code"

# 7. Validate registry
python code\scripts\validate_registry.py --repo_root .

# 8. Reset demo data (out-of-box clean state)
python code\scripts\reset_demo_data.py --repo_root .

# 9. Preflight demo (KHÔNG có --source_batch_id)
python code\scripts\preflight_templates.py --repo_root . --template_code A7_events_evt_star --input_csv demo_inputs\events\events_demo.csv

# 10. Ingest events (CÓ --source_batch_id)
python code\scripts\ingest_events.py --repo_root . --input_csv demo_inputs\events\events_demo.csv --source_batch_id DEMO_OUTOFBOX_001

# 11. KPI Pulse
python code\scripts\demo_kpi_pulse.py --repo_root .

# 12. Chạy Streamlit
streamlit run code\ok_computer\app.py
```

---

## 📊 Expected Output

### Reset Demo Data
```
📦 Backup directory: data/_backup/20251225_xxxxxx
📁 Backing up event_store...
📁 Backing up quarantine...
📁 Backing up audit...
📁 Backing up kpi_pulse...
📁 Backing up scenario...
🧹 Creating clean data directories...
✅ Demo data reset completed!
```

### Preflight Demo
```
Validating template A7_events_evt_star...
Processing demo_inputs/events/events_demo.csv...
✅ Preflight check completed
   Valid records: 4
   Invalid records: 2
   Total records: 6
```

### Ingest Events
```
accepted=4 duplicated=1 quarantined=1
```

### KPI Pulse
```
{
  "accepted_events": 4,
  "unique_house_count": 2,
  "events_by_code": {
    "EVT_DISC_DRONE_SCAN_CREATED": 2,
    "EVT_VER_HOUSE_QUALIFIED": 1,
    "EVT_VER_CONSENT_OTP_VERIFIED": 1
  },
  "house_state_counts": {
    "SHADOW": 2
  }
}
```

**Kết quả:** App chạy tại http://localhost:8501

---

## 🎮 5 NÚT BẤM TRONG UI

### 1. Home → Audit Diff
- **Click:** Xem bảng "Audit Diff"
- **Kết quả:** Thấy 7 checks với status PASS/FAIL
- **Ý nghĩa:** Nếu tất cả PASS → hệ thống sẵn sàng

### 2. Preflight Runner → Upload
- **Click:** "Browse files" chọn CSV
- **Kết quả:** Thấy preview data
- **Click:** "Run Preflight Check"
- **Kết quả:** PASS/FAIL report
- **Ý nghĩa:** Data đã sẵn sàng để ingest

### 3. Model Lab → Adjust Parameters
- **Click:** Thay đổi sliders (households, lead_rate, close_rate)
- **Kết quả:** Xem Revenue/Profit thay đổi real-time
- **Click:** "Save This Run"
- **Kết quả:** Run được append vào data/scenario/
- **Ý nghĩa:** What-if simulation hoạt động

### 4. Gate Monitor → Evidence Check
- **Click:** Xem bảng "Gate Decisions"
- **Kết quả:** Thấy PAY/HOLD/NO_PAY decisions
- **Ý nghĩa:** Evidence quality được monitor

### 5. Scenario Panel → Compare
- **Click:** Xem table "Historical Scenarios"
- **Kết quả:** So sánh các runs
- **Ý nghĩa:** Track performance theo thởi gian

---

## 📂 3 ĐƯỜNG DẪN OUTPUT QUAN TRỌNG

### 1. Event Store
**Path:** `data/event_store/event_log.jsonl`  
**Chứa:** Events đã validated (EVT_LEAD_CREATED, EVT_CLAIM_SUBMITTED...)  
**Format:** JSON Lines (1 event = 1 dòng)  
**Tính chất:** Append-only

### 2. Quarantine
**Path:** `data/quarantine/quarantine_events.jsonl`  
**Chứa:** Events bị reject (INVALID_SCHEMA, MISSING_REQUIRED_FIELD...)  
**Format:** JSON Lines  
**Tính chất:** Có thể retry sau khi sửa lỗi

### 3. Scenario
**Path:** `data/scenario/whatif_runs.jsonl`  
**Chứa:** Model Lab runs (parameters + results)  
**Format:** JSON Lines  
**Tính chất:** Append-only

---

## ✅ VERIFY THÀNH CÔNG

### Sau khi chạy lệnh 1-10:
1. Truy cập http://localhost:8501
2. Thấy trang Home với Audit Diff table
3. Nếu tất cả 7 checks = PASS → ✅ Demo hoạt động

### Sau khi click các nút:
1. Preflight → PASS report
2. Model Lab → Revenue/Profit thay đổi khi adjust sliders
3. Gate Monitor → Evidence pass rate hiển thị

---

## 🚀 NEXT STEPS

1. **Explore UI:** Click từng trang trong sidebar
2. **Test Model Lab:** Thay đổi parameters xem kết quả
3. **Review Logs:** Mở file JSONL trong data/ để xem append-only
4. **Read Full Guide:** docs/USER_GUIDE_STREAMLIT_GD1_V5_0_2.md

---

## 📞 TROUBLESHOOTING (Nếu gặp lỗi)

| Lỗi | Nguyên nhân | Sửa |
|-----|-------------|-----|
| `ModuleNotFoundError` | Thiếu dependency | pip install -r requirements.txt |
| `validate_registry FAIL` | events.yaml sai format | Kiểm tra YAML syntax |
| `streamlit lỗi` | set_page_config nhiều lần | Chỉ để 1 lần trong app.py |
| `evidence_pass_rate N/A` | Thiếu evidence_qa.jsonl | Bình thường nếu chưa có evidence |

---

**Document End**

*Quick Guide by OK Computer AI Agent*  
*Registry-First | Append-Only | Provider-Neutral | Consent-Compliant*
