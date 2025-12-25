# OK Computer: D2Com Pilot Yên Lạc
## Streamlit Demo V5.0.2

**Version:** V5.0.2  
**Date:** 2025-12-25  
**Status:** Demo Ready ✅  
**Principles:** Registry-First | Append-Only | Provider-Neutral | Consent-Compliant

---

## 🎯 TỔNG QUAN

Demo này mô phỏng toàn bộ hệ thống D2Com Pilot Yên Lạc từ khâu **tiền kiểm (Preflight)** đến **nạp dữ liệu (Ingest)** và **phân tích KPI/scenario**.

### Luồng Dữ Liệu
```
CSV/Excel → Preflight → Ingest → Event Store/Quarantine → Gate → KPI/Scenario
```

### Nguyên Tắc LOCKED
- **Append-Only**: Chỉ thêm không sửa, sửa sai bằng CORRECTION_EVENT
- **Registry-First**: Mọi config đọc từ registry/
- **Consent/PII**: Không lưu PII khi chưa consent
- **Provider-Neutral**: Dùng canonical.* thay vì vendor prefix
- **Idempotency**: Mỗi event có idempotency_key duy nhất
- **Gate Rule**: "No Evidence + Bad Evidence No Pay"

---

## 🚀 CÁCH CHẠY NHANH

### Linux
```bash
cd d2com-pilot-yen-lac-work/d2com-pilot-yen-lac
python -m venv .venv --copies
source .venv/bin/activate
pip install -r requirements.txt
export PYTHONPATH="$(pwd)/code"
streamlit run code/ok_computer/app.py
```

### Windows
```powershell
cd d2com-pilot-yen-lac-work\d2com-pilot-yen-lac
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
$env:PYTHONPATH="$(Get-Location)\code"
streamlit run code\ok_computer\app.py
```

**Truy cập:** http://localhost:8501

---

## 📋 CÁC TRANG TRONG DEMO

### 1. 🏠 Home & Audit
- Audit Diff table với 7 kiểm tra LOCKED
- Demo status và quick actions

### 2. 📖 Glossary & Definitions  
- 22+ thuật ngữ Anh-Việt chuẩn hóa
- Search và source tracking

### 3. 🔍 Registry Viewer
- Xem YAML/CSV registry files (SSOT)

### 4. ✅ Preflight Runner
- Upload CSV/Excel → Validation → PASS/FAIL

### 5. 📥 Ingest Console
- Monitor ingestion process
- Event store và quarantine statistics

### 6. ⚖️ Gate Monitor
- Evidence pass rate tracking
- Gate decisions (PAY/HOLD/NO_PAY)

### 7. 🚫 Kill-switch Panel
- Emergency thresholds monitoring
- System health status

### 8. 🧮 Model Lab (Nổi Bật)
- What-if simulation Revenue/Profit
- 20+ parameters, Waterfall chart, Sensitivity analysis
- Append-only logging mỗi run

### 9. 📊 Scenario Panel
- Historical runs comparison
- Parameter tracking

---

## 📂 CẤU TRÚC THƯ MỤC

```
d2com-pilot-yen-lac/
├── code/ok_computer/          # Streamlit app
│   ├── app.py                # Main app
│   └── pages/                # 9 trang con
├── registry/                 # SSOT configuration
│   ├── glossary.csv         # 22 terms định nghĩa
│   ├── events.yaml          # Event schema
│   └── thresholds.yaml      # KPI thresholds
├── data/
│   ├── event_store/         # Events đã validate
│   ├── quarantine/          # Events bị reject
│   ├── audit/              # Log các action
│   └── scenario/           # Model Lab runs
├── docs/
│   ├── USER_GUIDE_STREAMLIT_GD1_V5_0_2.md     # Hướng dẫn chi tiết
│   ├── QUICKSTART_STREAMLIT_GD1_V5_0_2.md     # Quick start
│   └── ...
├── requirements.txt          # Python dependencies
└── README.md                # File này
```

---

## 🔍 DỮ LIỆU DEMO

### Event Store
- **File:** `data/event_store/event_log.jsonl`
- **Số lượng:** 50 events
- **Loại:** EVT_LEAD_CREATED, EVT_CLAIM_SUBMITTED, EVT_FINANCIAL_CLOSE

### Quarantine
- **File:** `data/quarantine/quarantine_events.jsonl`
- **Số lượng:** 10 events
- **Lý do:** INVALID_SCHEMA, MISSING_REQUIRED_FIELD

### Scenario
- **File:** `data/scenario/whatif_runs.jsonl`
- **Số lượng:** 3 runs

---

## 📊 TÍNH NĂNG NỔI BẬT

### ✅ Audit Diff (7 Checks)
1. Event Canonical - EVT format validation
2. Idempotency - Key presence check
3. Append-Only - File integrity
4. Provider-Neutral - Canonical vs vendor fields
5. Consent/PII - Unconsented risk assessment
6. Gate Rule - Evidence pass rate
7. KPI Tree - K0-K8 completeness

### ✅ Model Lab
- **Input:** 20+ parameters (Market, Pricing, Costs, Ops, Cash)
- **Output:** Revenue, Profit, Capacity, Cash gap
- **Charts:** Waterfall, Capacity, Sensitivity grid
- **Logging:** Append-only vào data/scenario/

### ✅ Glossary Anh-Việt
- 22+ terms với định nghĩa chuẩn
- EN = VI | Definition | Unit | Example
- Source tracking (registry vs PROVISIONAL)

---

## 📖 TÀI LIỆU

### User Guide (Chi Tiết)
- **File:** `docs/USER_GUIDE_STREAMLIT_GD1_V5_0_2.md`
- **Nội dung:** Cài đặt, chạy CLI, UI guide, troubleshooting

### Quick Start (1 Trang)
- **File:** `docs/QUICKSTART_STREAMLIT_GD1_V5_0_2.md`
- **Nội dung:** 10 lệnh nhanh, 5 nút bấm, 3 đường dẫn output

---

## 🎯 THÀNH TỰU

### ✅ Tuân Thủ LOCKED
- **Registry-First:** Đọc config từ registry/
- **Append-Only:** Log vào data/*.jsonl
- **Provider-Neutral:** canonical.* không vendor prefix
- **PII Consent:** Unconsented_PII_Risk kill-switch

### ✅ 9 Trang UI
- Home & Audit, Glossary, Registry, Preflight
- Ingest, Gate, Kill-switch, Model Lab, Scenario

### ✅ Model Lab Hoàn Chỉnh
- 20+ parameters, Waterfall chart, Sensitivity
- Append-only logging, JSON export

### ✅ Demo Data Sẵn Sàng
- 50 events, 10 quarantine, 3 scenarios

---

## 🚀 NEXT STEPS

1. **Đọc Quick Start:** `docs/QUICKSTART_STREAMLIT_GD1_V5_0_2.md`
2. **Chạy demo:** Theo hướng dẫn trong Quick Start
3. **Explore UI:** Click từng trang trong sidebar
4. **Test Model Lab:** Thay đổi parameters xem kết quả
5. **Review logs:** Mở file JSONL trong data/ để xem append-only

---

## 🔒 NGUYÊN TẮC

**LOCKED Decisions:**
- Append-Only: Chỉ thêm không sửa
- Registry-First: Registry là SSOT
- Provider-Neutral: Trung tính vendor
- Consent/PII: Không PII không consent
- Gate Rule: No Evidence No Pay

**House_ID Lifecycle:**
SHADOW → QUALIFIED → CLAIMED → FINANCIAL → GOLDEN

---

## 📞 HỖ TRỢ

**Nếu gặp lỗi:**
1. Đọc `docs/USER_GUIDE_STREAMLIT_GD1_V5_0_2.md` (section G7 - Troubleshooting)
2. Kiểm tra requirements.txt đã cài đủ
3. Verify PYTHONPATH đã set đúng
4. Xem logs trong thư mục data/audit/

---

## 🏆 KẾT LUẬN

Demo này là **bản complete nhất** cho D2Com Pilot Yên Lạc GD1:

✅ **9 trang UI** functional với Streamlit multipage  
✅ **Audit Diff** 7/7 checks theo LOCKED decisions  
✅ **Model Lab** với 20+ parameters và visualizations  
✅ **Glossary** 22+ terms Anh-Việt chuẩn hóa  
✅ **Registry-First** - đọc từ registry/ làm SSOT  
✅ **Append-Only** - log vào data/*.jsonl  
✅ **Demo data** sẵn sàng (50 events, 10 quarantine, 3 scenarios)  

**Status:** 🟢 **DEMO READY - KHÔNG CHÁY** 🟢

---

*Built with ❤️ by OK Computer AI Agent*  
*Version: V5.0.2 | Date: 2025-12-25*  
*Registry-First | Append-Only | Provider-Neutral | Consent-Compliant*
