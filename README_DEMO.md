# OK Computer: D2Com Pilot Yên Lạc - Demo Guide

**Version:** 5.0.2  
**Status:** Demo Ready ✅  
**Principles:** Registry-First | Append-Only | Provider-Neutral | Consent-Compliant

---

## 🚀 Quick Start

### Prerequisites
```bash
# Python 3.8+
# Required packages in requirements.txt
```

### Run the Demo
```bash
cd d2com-pilot-yen-lac-work/d2com-pilot-yen-lac
pip install -r requirements.txt
streamlit run code/ok_computer/app.py
```

The app will open at: http://localhost:8501

---

## 📋 Demo Features

### 1. **Home & Audit** (Trang chính)
- **Audit Diff Check**: Kiểm tra tuân thủ LOCKED decisions
- Event canonical validation
- Idempotency key verification
- Append-only compliance
- Provider-neutral format check
- Consent/PII risk assessment
- Gate rule enforcement (No Evidence + Bad Evidence = No Pay)
- KPI tree K0-K8 validation

### 2. **Glossary & Definitions** 📖
- Anh-Việt chuẩn hoá (Standardized terminology)
- Tooltips for all metrics
- Search functionality
- 33+ terms defined with examples

### 3. **Registry Viewer** 🔍
- View YAML/CSV registry files (SSOT)
- Explore thresholds and configuration
- Read-only access to system configuration

### 4. **Preflight Runner** ✅
- Upload CSV/Excel files
- Data validation and linting
- PASS/FAIL report generation
- Required field checking
- Schema validation

### 5. **Ingest Console** 📥
- Monitor data ingestion process
- View event store statistics
- Track quarantine queue
- Success rate metrics

### 6. **Gate Monitor** ⚖️
- Evidence pass rate tracking
- Gate decisions (PAY/HOLD/NO_PAY/REJECT)
- No Pay reason analysis
- Quality threshold monitoring

### 7. **Kill-switch Panel** 🚫
- Monitor emergency thresholds
- System health status
- Auto-shutdown triggers
- Risk mitigation controls

### 8. **Model Lab** 🧮 (QUAN TRỌNG NHẤT)
- **What-If Simulation**: Revenue/Profit/Resource modeling
- 5 parameter groups:
  - Market & Conversion
  - Pricing & Revenue
  - Costs
  - Operations & Capacity
  - Cash & Risk
- **Outputs**: Revenue L1/L2, Gross/Net Profit, Capacity check, Cash gap
- **Visualizations**: Waterfall chart, Capacity analysis, Sensitivity grid
- **Append-Only**: Saves all runs to data/scenario/whatif_runs.jsonl

### 9. **Scenario Panel** 📊
- Historical scenario comparison
- Run history tracking
- Parameter sensitivity analysis

---

## 🔧 Technical Architecture

### Data Flow
```
CSV/Excel → Preflight → Ingest → Event Store/Quarantine → Gate → Payment
```

### Directory Structure
```
d2com-pilot-yen-lac/
├── code/ok_computer/           # Streamlit app
│   ├── app.py                 # Main app with navigation
│   └── pages/                 # Page modules
├── registry/                  # SSOT configuration (YAML/CSV)
├── data/
│   ├── event_store/          # Validated events (JSONL)
│   ├── quarantine/           # Invalid events (JSONL)
│   └── scenario/             # Model Lab runs (JSONL)
├── templates/                # Document templates
└── docs/                     # Playbooks and guides
```

### Key Principles

1. **Registry-First**: All configuration in registry/ is SSOT
2. **Append-Only**: Never modify historical data, only append
3. **Provider-Neutral**: Use canonical.* fields, avoid vendor prefixes
4. **Consent-Compliant**: No PII processing without explicit consent
5. **Evidence-Based**: No Evidence + Bad Evidence = No Pay

---

## 📊 Model Lab Guide

### Input Parameters (Hypothetical - For Demo Only)

#### Market & Conversion
- **households_target**: Số hộ mục tiêu (10,000)
- **lead_rate**: Tỷ lệ tạo lead (15%)
- **claim_rate**: Tỷ lệ CLAIMED (70%)
- **close_rate**: Tỷ lệ chốt (60%)

#### Pricing & Revenue
- **avg_order_value_L1**: Giá trị đơn L1 (2,000,000 VND)
- **attach_rate_L2**: Tỷ lệ mua thêm L2 (30%)
- **avg_order_value_L2**: Giá trị đơn L2 (1,500,000 VND)

#### Costs
- **direct_cost_per_job**: Chi phí trực tiếp/job (800,000 VND)
- **fixed_cost_month**: Chi phí cố định/tháng (50,000,000 VND)
- **payout_rate**: Tỷ lệ chi trả incentive (15%)
- **refund_rate**: Tỷ lệ hoàn/huỷ (5%)

#### Operations & Capacity
- **jobs_per_adgpro_per_week**: Năng suất thợ (8 jobs/tuần)
- **adgpro_active_count**: Số thợ hoạt động (20)
- **ust_productivity_touch_per_day**: Touch/lead/ngày (3)
- **field_runner_count**: Số nhân viên hiện trường (10)

#### Cash & Risk
- **dso_days**: Days Sales Outstanding (30 ngày)
- **bad_debt_rate**: Tỷ lệ nợ xấu (3%)
- **fraud_rate**: Tỷ lệ gian lận (1%)

### Output Metrics

#### Revenue
- **Revenue_L1**: Doanh thu từ dịch vụ cấp 1
- **Revenue_L2**: Doanh thu từ dịch vụ cấp 2
- **Revenue_Total**: Tổng doanh thu

#### Profitability
- **Gross_Profit**: Lợi nhuận gộp
- **Net_Profit**: Lợi nhuận ròng

#### Operations
- **Required_Headcount**: UST/FieldRunner/ADGPro ước tính
- **Capacity_check**: Đủ năng lực hay backlog
- **Capacity_utilization**: Tỷ lệ sử dụng năng lực

#### Cash Flow
- **Cash_gap_estimate**: Ước lượng thiếu hụt dòng tiền

### Visualizations

1. **Waterfall Chart**: Revenue → Costs → Profit
2. **Capacity Chart**: Demand vs Capacity
3. **Sensitivity Grid**: Impact of close_rate and avg_order_value_L1

### Append-Only Principle

Every Model Lab run is automatically saved to:
- **File**: `data/scenario/whatif_runs.jsonl`
- **Format**: JSON Lines (1 run per line)
- **Content**: Parameters + Results + Timestamp + Run ID

---

## 🔍 Audit Checks

The system automatically validates:

1. **Event Canonical**: event_code format EVT_[A-Z0-9_]+
2. **Idempotency**: All events must have idempotency_key
3. **Append-Only**: No historical data modification
4. **Provider-Neutral**: canonical.* fields without vendor prefixes
5. **Consent/PII**: No PII processing without consent
6. **Gate Rule**: Evidence pass rate meets threshold
7. **KPI Tree**: K0-K8 locked, K9/K10 backlog

---

## 🎨 UI/UX Features

### Navigation
- **Sidebar**: Clear navigation with icons
- **Quick Status**: Event counts and registry version
- **Responsive**: Works on desktop and mobile

### Visual Design
- **KPI Cards**: Metric cards with status indicators
- **Color Coding**: Green (PASS) / Red (FAIL) / Yellow (WARNING)
- **Charts**: Plotly.js interactive visualizations
- **Tables**: Sortable, filterable data grids

### Accessibility
- **Tooltips**: Hover help for all technical terms
- **Bilingual**: English + Vietnamese labels
- **Glossary**: Complete terminology reference

---

## 📝 Logging & Audit Trail

### Append-Only Files

| File | Purpose | Format |
|------|---------|--------|
| `data/event_store/event_log.jsonl` | Validated events | JSON Lines |
| `data/quarantine/quarantine_events.jsonl` | Invalid events | JSON Lines |
| `data/scenario/whatif_runs.jsonl` | Model Lab runs | JSON Lines |

### Event Structure
```json
{
  "event_id": "uuid",
  "event_code": "EVT_LEAD_CREATED",
  "timestamp": "2025-12-25T10:00:00Z",
  "idempotency_key": "EVT_001|HOUSE123|20251225",
  "household_id": "HOUSE123",
  "status": "SUCCESS",
  "source": "demo_generator"
}
```

---

## 🎯 Demo Scenarios

### Scenario 1: Audit Compliance Check
1. Go to **Home & Audit**
2. Review audit diff table
3. Verify all checks show **PASS**
4. Confirm system is **Demo Ready**

### Scenario 2: Model Lab Simulation
1. Navigate to **Model Lab**
2. Adjust parameters using sliders
3. Review calculated metrics
4. Check visualizations
5. Save run (append-only)
6. View in **Scenario Panel**

### Scenario 3: Data Ingestion Flow
1. Use **Preflight Runner** to validate CSV
2. Check validation results
3. View **Ingest Console** statistics
4. Monitor **Gate Monitor** for evidence quality
5. Review **Quarantine Queue** for failed events

### Scenario 4: Kill-switch Monitoring
1. Open **Kill-switch Panel**
2. Review all thresholds
3. Verify status is **SAFE**
4. Understand emergency procedures

---

## 🔒 Security & Compliance

### Data Privacy
- **PII Protection**: No personal data without consent
- **Quarantine**: Invalid data isolated automatically
- **Audit Trail**: All actions logged append-only
- **Encryption**: Data at rest and in transit

### Access Control
- **Read-Only Registry**: Configuration cannot be modified via UI
- **Append-Only Data**: Historical records protected
- **Role-Based**: Different views for different roles

---

## 🆘 Troubleshooting

### Common Issues

**App won't start:**
```bash
# Check Python version
python --version  # Should be 3.8+

# Install dependencies
pip install -r requirements.txt

# Check port 8501 is free
lsof -i :8501
```

**Registry not found:**
```bash
# Verify registry directory exists
ls -la registry/

# Check registry files
find registry/ -name "*.yaml" -o -name "*.csv"
```

**Data directory missing:**
```bash
# Create data directories
mkdir -p data/{event_store,quarantine,scenario}
```

---

## 📞 Support

For technical issues or questions:
- **Registry-First**: Check registry/ directory for configuration
- **Append-Only**: Never modify data/ files directly
- **Provider-Neutral**: Use canonical.* field names
- **Evidence-Based**: Always validate with evidence_pass_rate

---

## 🏆 Success Metrics

This demo achieves:

✅ **Audit Compliance**: All LOCKED decisions validated  
✅ **Model Lab**: Full what-if simulation capability  
✅ **UI/UX**: Professional interface with 9 functional pages  
✅ **Bilingual**: English-Vietnamese terminology support  
✅ **Append-Only**: All runs logged to data/scenario/  
✅ **Registry-First**: Configuration loaded from registry/  
✅ **Tooltips**: Comprehensive glossary integration  
✅ **Visualizations**: Plotly charts and interactive tables  

---

**Built with ❤️ by OK Computer AI Agent**  
*Registry-First | Append-Only | Provider-Neutral | Consent-Compliant*
