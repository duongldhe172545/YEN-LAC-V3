# OK Computer - D2Com Pilot Yên Lạc GD1
# User Guide: Streamlit Demo V5.0.2

**Version:** V5.0.2  
**Date:** 2025-12-25  
**Document Type:** User Guide  
**Target Audience:** Technical Users, Demo Presenters, System Operators

---

## G1) TỔNG QUAN

### Mục Tiêu Demo

Demo này mô phỏng toàn bộ luồng dữ liệu của D2Com Pilot Yên Lạc từ khâu **tiền kiểm (Preflight)** đến **nạp dữ liệu (Ingest)** và cuối cùng là **phân tích KPI và kịch bản (KPI/Scenario)**.

**Luồng dữ liệu:**
```
CSV/Excel Input → Preflight Validation → Ingestion → Event Store/Quarantine 
→ Gate Check → KPI Analysis → Scenario Simulation
```

### Nguyên Tắc LOCKED

**LOCKED** là tập hợp các quy tắc bất biến (immutable rules) mà hệ thống phải tuân thủ:

#### **Append-Only** = Chỉ thêm không sửa
- Dữ liệu chỉ được append vào file, không bao giờ được sửa hoặc xóa
- Sửa sai bằng cách tạo **CORRECTION_EVENT** mới thay vì sửa event cũ
- Lịch sử luôn được bảo toàn để đảm bảo tính audit

#### **Registry-First** = Registry là chân lý duy nhất
- Mọi cấu hình đều đọc từ thư mục `registry/` (YAML/CSV)
- Code không hardcode giá trị, luôn đọc từ registry
- Thay đổi cấu hình = sửa registry file

#### **Consent/PII** = Không lưu PII khi chưa consent
- **PII (Personally Identifiable Information)** = Thông tin định danh cá nhân
- Mọi PII phải có `consent_flag=true`
- **Unconsented_PII_Risk** (đếm số trường hợp PII tồn tại khi chưa consent) – ngưỡng 0 tuyệt đối; >0 là kích hoạt kill-switch

#### **Provider-Neutral** = Trung tính nhà cung cấp
- Dùng `canonical.*` field names (không vendor prefix)
- Raw data để ở `provider_raw.*`
- Ví dụ: `canonical.customer_id` thay vì `vendor_xyz.customer_id`

#### **Idempotency** = Khóa chống ghi trùng
- Mỗi event phải có **idempotency_key** duy nhất
- Cùng một sự kiện chạy lại không tạo bản ghi mới
- Format: `{event_code}|{entity_id}|{date}`

#### **Gate Rule** = "No Evidence + Bad Evidence No Pay"
- **Evidence** = Bằng chứng (ảnh, GPS, timestamp)
- **evidence_pass_rate** = Tỷ lệ bằng chứng đạt chuẩn
- Nếu không có evidence hoặc evidence sai → không trả tiền

---

## G2) CÀI ĐẶT MÔI TRƯỜNG

### Linux (Ubuntu/Debian)

```bash
# 1. Clone hoặc extract repo
cd d2com-pilot-yen-lac-work/d2com-pilot-yen-lac

# 2. Tạo virtual environment (ưu tiên --copies để tránh lỗi symlink)
python -m venv .venv --copies

# 3. Kích hoạt venv
source .venv/bin/activate

# 4. Cài dependencies
pip install -r requirements.txt

# 5. Set PYTHONPATH (để import modules trong code/)
export PYTHONPATH="$(pwd)/code"

# 6. Verify cài đặt
python -c "import streamlit, pandas, yaml; print('✅ All dependencies installed')"
```

### Windows (PowerShell)

```powershell
# 1. Vào thư mục repo
cd d2com-pilot-yen-lac-work\d2com-pilot-yen-lac

# 2. Tạo virtual environment
python -m venv .venv

# 3. Kích hoạt venv
.\.venv\Scripts\Activate.ps1

# 4. Cài dependencies
pip install -r requirements.txt

# 5. Set PYTHONPATH
$env:PYTHONPATH="$(Get-Location)\code"

# 6. Verify
python -c "import streamlit, pandas, yaml; print('✅ All dependencies installed')"
```

---

## G3) CHẠY DEMO END-TO-END (CLI)

### 1) Validate Registry

**Lệnh:**
```bash
python code/scripts/validate_registry.py --repo_root .
```

**Output mong đợi:**
```
✅ Registry validation PASSED
- events.yaml: 7 events defined
- glossary.csv: 22 terms defined
- thresholds.yaml: 15 thresholds defined
```

**File output:** Không có (chỉ validate)

### 2) Reset Demo Data (Out-of-Box Clean State)

**Lệnh:**
```bash
python code/scripts/reset_demo_data.py --repo_root .
```

**Output mong đợi:**
```
📦 Backup directory: data/_backup/20251225_103000/
📁 Backing up event_store...
📁 Backing up quarantine...
📁 Backing up audit...
📁 Backing up kpi_pulse...
📁 Backing up scenario...
🧹 Creating clean data directories...
✅ Demo data reset completed!
📂 Backup location: data/_backup/20251225_103000/
🚀 Ready for out-of-box demo!
```

**File output:**
- Backup các thư mục data vào `data/_backup/<timestamp>/`
- Tạo data store sạch (rỗng)

### 3) Preflight Templates

**Lệnh:**
```bash
python code/scripts/preflight_templates.py --repo_root . --template_code A7_events_evt_star --input_csv demo_inputs/events/events_demo.csv
```

**Output mong đợi:**
```
Validating template A7_events_evt_star...
Processing demo_inputs/events/events_demo.csv...
✅ Preflight check completed
   Valid records: 4
   Invalid records: 2
   Total records: 6
```

**File output append-only:**
- `data/quarantine/quarantine_events.jsonl` - Records bị reject

### 4) Ingest Events

**Lệnh:**
```bash
python code/scripts/ingest_events.py --repo_root . --input_csv demo_inputs/events/events_demo.csv --source_batch_id DEMO_OUTOFBOX_001
```

**Output mong đợi:**
```
📥 Ingestion Report
- Processed: 6 records
- Ingested to event_store: 4
- Quarantined: 2
- Success rate: 67%
✅ Ingestion completed
```

**File output append-only:**
- `data/event_store/event_log.jsonl` - Events hợp lệ
- `data/quarantine/quarantine_events.jsonl` - Events bị cách ly
- `data/audit/ingest_runs.jsonl` - Log ingestion run

### 5) KPI Pulse

**Lệnh:**
```bash
python code/scripts/demo_kpi_pulse.py --repo_root .
```

**Output mong đợi:**
```
📊 KPI Pulse Report
- accepted_events: 4
- unique_house_count: 2
- events_by_code: {'EVT_DISC_DRONE_SCAN_CREATED': 2, 'EVT_VER_HOUSE_QUALIFIED': 1, 'EVT_VER_CONSENT_OTP_VERIFIED': 1}
- house_state_counts: {'SHADOW': 2}
✅ KPI pulse completed
```

**File output:**
- `data/kpi_pulse/kpi_pulse_[timestamp].json` - KPI pulse report

### 6) Scenario Demo

**Lệnh:**
```bash
python code/scripts/demo_scenario.py --repo_root . --input_json demo_inputs/scenario/scenarios_demo.json
```

**Output mong đợi:**
```
🧪 Scenario Simulation
- Base case: Revenue 15.6B VND, Profit 3.2B VND
- Optimistic: Revenue 18.9B VND, Profit 4.1B VND
- Pessimistic: Revenue 12.3B VND, Profit 2.1B VND
✅ Scenario completed
```

**File output:**
- `data/scenario/scenario_results_[timestamp].json` - Kết quả scenario

---

## G4) CHẠY STREAMLIT UI

### Lệnh Chạy

```bash
streamlit run code/ok_computer/app.py
```

**Output:**
```
  You can now view your Streamlit app in your browser.

  Local URL: http://localhost:8501
  Network URL: http://10.92.154.77:8501
  External URL: http://47.237.162.242:8501
```

### Mô Tả Từng Trang UI

#### 1. 🏠 **Home & Audit**
**Chức năng:**
- **Audit Diff Table**: Hiển thị 7 kiểm tra LOCKED (PASS/FAIL/UNKNOWN)
- **Demo Status**: 🟢 READY / 🟡 WARNING / 🔴 BROKEN
- **Quick Actions**: Nút bấm mở nhanh các trang khác

**Cách dùng:**
- Xem bảng Audit Diff để kiểm tra tính tuân thủ LOCKED
- Nếu tất cả PASS → hệ thống sẵn sàng
- Nếu có FAIL → xem Details để biết nguyên nhân

#### 2. 📖 **Glossary & Definitions**
**Chức năng:**
- Tìm kiếm thuật ngữ (search box)
- Hiển thị EN = VI | Definition | Unit | Example
- Phân biệt nguồn: registry vs PROVISIONAL

**Cách dùng:**
- Nhập từ khóa vào search box
- Click vào từng term để xem chi tiết
- Xem source để biết term từ đâu

#### 3. 🔍 **Registry Viewer**
**Chức năng:**
- Xem file YAML/CSV trong registry/
- Đọc thresholds, events, glossary
- Read-only (không chỉnh sửa)

**Cách dùng:**
- Chọn file từ dropdown
- Xem nội dung parsed hoặc raw
- Dùng cho debug configuration

#### 4. ✅ **Preflight Runner**
**Chức năng:**
- Upload file CSV/Excel
- Validation real-time
- PASS/FAIL report
- Append log vào data/audit/

**Cách dùng:**
- Click "Browse files" chọn CSV/Excel
- Xem preview data
- Click "Run Preflight Check"
- Review validation results
- Nếu FAIL → sửa data và upload lại

#### 5. 📥 **Ingest Console**
**Chức năng:**
- Monitor quá trình ingest
- Thống kê: Events, Quarantined, Success Rate
- Xem log từng batch

**Cách dùng:**
- Xem metrics ở top cards
- Click "Start Ingestion Process" để chạy
- Review statistics

#### 6. ⚖️ **Gate Monitor**
**Chức năng:**
- Theo dõi evidence_pass_rate
- Xem gate decisions (PAY/HOLD/NO_PAY/REJECT)
- Phân tích No Pay reasons

**Cách dùng:**
- Xem evidence pass rate
- Review gate decisions table
- Xem chart No Pay reasons

#### 7. 🚫 **Kill-switch Panel**
**Chức năng:**
- Monitor emergency thresholds
- System health status
- Auto-shutdown triggers

**Cách dùng:**
- Xem tất cả kill-switches
- Kiểm tra Current vs Threshold
- Nếu Status = FAIL → hệ thống tự dừng

#### 8. 🧮 **Model Lab (QUAN TRỌNG NHẤT)**
**Chức năng:**
- What-if simulation cho Revenue/Profit
- 5 nhóm parameters:
  - Market & Conversion
  - Pricing & Revenue
  - Costs
  - Operations & Capacity
  - Cash & Risk
- Waterfall chart: Revenue → Costs → Profit
- Sensitivity analysis: ±10% close_rate và AOV
- Append-only: mỗi run lưu vào data/scenario/

**Cách dùng:**
- Điều chỉnh parameters bằng sliders/inputs
- Xem kết quả real-time
- Review charts
- Click "Save This Run" để append log
- Download JSON nếu cần

#### 9. 📊 **Scenario Panel**
**Chức năng:**
- Xem lịch sử Model Lab runs
- So sánh scenarios
- Track parameter changes

**Cách dùng:**
- Xem table historical runs
- Click chọn run để xem chi tiết
- So sánh 2 runs gần nhất

---

## G5) GIẢI THÍCH DỮ LIỆU & THƯ MỤC

### Cấu Trúc Thư Mục `data/`

#### `data/event_store/`
**event_log.jsonl** - Events đã validated
- Format: JSON Lines (1 event = 1 dòng)
- Gồm: EVT_LEAD_CREATED, EVT_CLAIM_SUBMITTED, EVT_FINANCIAL_CLOSE
- **Append-only**: events chỉ thêm, không sửa

**idempotency_keys.txt** - Danh sách keys (optional)
- Dùng để check duplicate

#### `data/quarantine/`
**quarantine_events.jsonl** - Events bị reject
- Lý do: INVALID_SCHEMA, MISSING_REQUIRED_FIELD, PII_WITHOUT_CONSENT
- **Có thể retry** sau khi sửa lỗi

#### `data/audit/`
**preflight_runs.jsonl** - Log các lần chạy preflight
- Ghi: timestamp, file, validation_results

**ingest_runs.jsonl** - Log các lần ingest
- Ghi: timestamp, batch_id, success_count, quarantine_count

**gate_decision_log.jsonl** - Log gate decisions
- Ghi: event_id, decision (PAY/HOLD/NO_PAY), reason

#### `data/scenario/`
**whatif_runs.jsonl** - Log Model Lab runs
- Ghi: run_id, timestamp, parameters, results

**scenario_results_*.json** - Kết quả chi tiết

### Append-Only Nghĩa Là Gì?

**Append-only** = Chỉ thêm vào cuối file, không sửa/xóa dòng cũ.

**Ví dụ:**
```bash
# Đúng: Append thêm dòng
 echo '{"event":"new"}' >> data/event_store/event_log.jsonl

# Sai: Sửa dòng cũ (KHÔNG ĐƯỢC)
# sed -i 's/old/new/g' data/event_store/event_log.jsonl
```

### Cách Sửa Sai Bằng CORRECTION_EVENT

**Không sửa event cũ**, thay vào đó:

1. Tạo event mới với `event_code: EVT_CORRECTION_RECORDED`
2. Reference tới `original_event_id`
3. Ghi correction payload
4. Append vào event_log.jsonl

**Ví dụ:**
```json
{
  "event_id": "uuid-new",
  "event_code": "EVT_CORRECTION_RECORDED",
  "original_event_id": "uuid-old",
  "correction_payload": {"phone": "+8435xxxxxxx"},
  "reason": "Fix wrong phone number",
  "timestamp": "2025-12-25T10:00:00Z"
}
```

---

## G6) LUỒNG DỮ LIỆU VÀ QUY TẮC CHẤT LƯỢNG

### EVT_* Regex + Idempotency_key

**Event code format:** `^EVT_[A-Z0-9_]+$`
- Bắt đầu với EVT_
- Chỉ gồm chữ HOA, số, dấu gạch dưới

**Ví dụ đúng:** EVT_LEAD_CREATED, EVT_CLAIM_SUBMITTED  
**Ví dụ sai:** lead_created, EVT-CLAIM, evt_claim

**Idempotency key format:** `{event_code}|{entity_id}|{date}`
- Ví dụ: `EVT_LEAD_CREATED|HOUSE123|20251225`

### Consent_flag Và Strip PII

**PII fields:** phone, name, address, email, id_number

**Rule:**
- Nếu record có PII field → phải có `consent_flag=true`
- Nếu không có consent → strip PII (xóa) hoặc reject

**Ví dụ:**
```json
// Đúng: Có consent
{
  "household_id": "HOUSE123",
  "phone": "+8435xxxxxxx",
  "consent_flag": true
}

// Sai: Không có consent nhưng có PII
{
  "household_id": "HOUSE123",
  "phone": "+8435xxxxxxx"
  // Thiếu consent_flag → sẽ bị strip hoặc reject
}
```

### Provider-Neutral: Canonical vs provider_raw

**Canonical (chuẩn):**
- `canonical.customer_id`
- `canonical.household_id`
- `canonical.service_level`

**Provider raw:**
- `provider_raw.vendor_xyz_customer_id`
- `provider_raw.abc_crm_household_code`

### Gate: No Evidence/Bad Evidence No Pay

**Evidence types:**
- Photo: Ảnh chụp hiện trường
- GPS: Tọa độ địa lý
- Timestamp: Thởi gian thực hiện

**Quy tắc:**
- No Evidence → No Pay
- Bad Evidence (blur, fake) → No Pay
- Evidence Pass Rate < threshold → No Pay

### Evidence_pass_rate Chỉ Có Nếu evidence_qa.jsonl Tồn Tại

**Nếu** `data/evidence/evidence_qa.jsonl` **tồn tại:**
- Tính được evidence_pass_rate
- Hiển thị trong Gate Monitor

**Nếu không tồn tại:**
- evidence_pass_rate = UNKNOWN
- Gate Monitor hiển thị "N/A - No evidence data"

---

## G7) TROUBLESHOOTING

| Symptom (Triệu chứng) | Likely Cause (Nguyên nhân) | Fix (Cách sửa) |
|----------------------|---------------------------|----------------|
| `validate_registry FAIL` | events.yaml sai format (thiếu dấu : hoặc indent) | Kiểm tra YAML syntax với online validator |
| `preflight FAIL` | Gọi sai argument (--input thay vì --input_csv) | Sửa thành --input_csv |
| `streamlit không lên` | set_page_config gọi nhiều lần | Đảm bảo chỉ 1 set_page_config trong app.py |
| `plotly missing` | requirements.txt thiếu plotly | pip install plotly>=5.18.0 |
| `glossary syntax error` | f-string xuống dòng | Thay \n thật thành \\n |
| `evidence_pass_rate N/A` | Thiếu evidence_qa.jsonl | Bình thường nếu chưa có evidence data |
| `quarantine UI Unknown` | Schema mismatch | Quarantine record có fields: reason, errors, record, ingest_ts |

### Debug Commands

**Check registry syntax:**
```bash
python -c "import yaml; print(yaml.safe_load(open('registry/events.yaml')))"
```

**Verify data files:**
```bash
wc -l data/event_store/event_log.jsonl
wc -l data/quarantine/quarantine_events.jsonl
```

**Check Streamlit logs:**
```bash
streamlit run code/ok_computer/app.py --logger.level=debug
```

---

## G8) DEFINITION BOX (GLOSSARY MINI)

**KPI** = Key Performance Indicator = Chỉ số đo hiệu suất | Metric đánh giá hiệu suất | Various units

**EVT** = Event = Sự kiện | Bản ghi sự kiện chuẩn với format EVT_[A-Z0-9_]+ | Event record

**idempotency_key** = Khóa chống ghi trùng | Key ngăn chặn xử lý trùng lặp | String

**append-only** = Chỉ thêm không sửa | Dữ liệu chỉ append, không sửa/xóa | Principle

**quarantine** = Vùng cách ly | Khu vực cách ly dữ liệu lỗi | Data storage area

**kill-switch** = Cầu dao ngắt | Ngưỡng dừng khẩn cấp khi vượt quá | Threshold value

**PII** = Personally Identifiable Information = Thông tin định danh cá nhân | Name/phone/address | Data classification

**consent** = Đồng ý | Sự đồng ý xử lý dữ liệu cá nhân | Legal status

**SLA** = Service Level Agreement = Cam kết mức dịch vụ | Uptime/response time | Performance metrics

**DSO** = Days Sales Outstanding = Số ngày thu tiền bình quân | Days

**evidence_pass_rate** = Tỷ lệ bằng chứng đạt chuẩn | % evidence đạt chất lượng | Percentage

**CORRECTION_EVENT** = Sự kiện sửa sai | Event sửa lỗi không sửa history | Event type

**provider-neutral** = Trung tính nhà cung cấp | Không dùng vendor prefix | Principle

**canonical** = Chuẩn hóa | Định dạng chuẩn toàn hệ thống | Data format

**UST** = Đại diện thương mại địa phương | Sales team đô thị | Team/Role

**ADG Pro** = Kỹ thuật viên lắp đặt | Installation technician | Personnel

**EPC ADG** = (Chưa định nghĩa trong registry) | [CHƯA XÁC MINH] | -

**ANC** = (Chưa định nghĩa trong registry) | [CHƯA XÁC MINH] | -

**VAM** = (Chưa định nghĩa trong registry) | [CHƯA XÁC MINH] | -

**L1** = Biên sản phẩm lõi | Service tier cơ bản | Service tier

**L2** = Cross-sell theo vòng đờ House_ID | Service tier cao cấp | Service tier

---

## APPENDIX: Version History

| Version | Date | Changes |
|---------|------|---------|
| V5.0.2 | 2025-12-25 | Initial release with full features |

---

**Document End**

*Guide written by OK Computer AI Agent*  
*Registry-First | Append-Only | Provider-Neutral | Consent-Compliant*
