#!/usr/bin/env python3
"""
OK Computer: D2Com Pilot Yên Lạc - Main App
Author: OK Computer AI Agent
Version: 5.0.2 - FINAL with Tiers Threshold
"""

import json
import subprocess
import sys
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Any, Optional

import pandas as pd
import streamlit as st

# Local loader (cùng thư mục) để nạp registry/SSOT
from registry_loader import load_registries

# =============================================================================
# DASHBOARD DATA GENERATION
# =============================================================================

def load_dashboard_data():
    """Load data for dashboard display"""
    try:
        # Load latest KPI pulse
        repo_root = Path(".")
        kpi_files = list((repo_root / "data" / "kpi_pulse").glob("kpi_pulse_*.json"))
        if kpi_files:
            latest_kpi = max(kpi_files, key=lambda x: x.stat().st_mtime)
            with open(latest_kpi, 'r') as f:
                return json.load(f)
    except:
        pass
    
    # Fallback data
    return {
        "accepted_events": 1500,
        "unique_house_count": 8500,
        "quarantined_events": 23,
        "processing_time": 2.3
    }

# =============================================================================
# AUDIT DIFF CHECK - Đọc thresholds.yaml đúng schema tiers
# =============================================================================

def get_threshold(metric_code: str, thresholds_data: Dict[str, Any]) -> Optional[Dict[str, Any]]:
    """Tìm threshold theo metric_code (case-insensitive)"""
    if not isinstance(thresholds_data, dict):
        return None
    
    thresholds_list = thresholds_data.get("thresholds", [])
    for threshold in thresholds_list:
        if isinstance(threshold, dict) and threshold.get("metric_code", "").lower() == metric_code.lower():
            return threshold
    return None

def eval_tiers(value: float, tiers: List[Dict[str, Any]], unit: str) -> tuple:
    """Đánh giá value so với tiers, trả về (status, matched_tier)"""
    if not tiers:
        return "UNKNOWN", None
    
    # Sắp xếp tiers theo severity (TIER_3_HARD_STOP > TIER_2_THROTTLE > TIER_1_WARNING)
    tier_order = {"TIER_1_WARNING": 1, "TIER_2_THROTTLE": 2, "TIER_3_HARD_STOP": 3}
    sorted_tiers = sorted(tiers, key=lambda x: tier_order.get(x.get("tier", ""), 0), reverse=True)
    
    for tier in sorted_tiers:
        condition = tier.get("condition", {})
        op = condition.get("op", "")
        threshold_value = condition.get("value")
        inclusive = condition.get("inclusive", True)
        
        if threshold_value is None:
            continue
            
        # So sánh theo operator
        if op == ">":
            if inclusive and value >= threshold_value:
                return tier.get("tier", "UNKNOWN"), tier
            elif not inclusive and value > threshold_value:
                return tier.get("tier", "UNKNOWN"), tier
        elif op == "<":
            if inclusive and value <= threshold_value:
                return tier.get("tier", "UNKNOWN"), tier
            elif not inclusive and value < threshold_value:
                return tier.get("tier", "UNKNOWN"), tier
        elif op == "==":
            if value == threshold_value:
                return tier.get("tier", "UNKNOWN"), tier
    
    return "PASS", None

def audit_diff_check(regs: Dict[str, Any]) -> pd.DataFrame:
    """
    Audit Diff Check theo LOCKED decisions - đọc thresholds.yaml đúng schema tiers
    Returns DataFrame with audit results.
    """
    results = []
    repo_root = Path(regs.get("repo_root", "."))

    # 1. Event canonical check
    event_log_path = repo_root / "data" / "event_store" / "event_log.jsonl"
    canonical_events = []
    if event_log_path.exists():
        try:
            with open(event_log_path, 'r', encoding='utf-8') as f:
                for line in f:
                    try:
                        event = json.loads(line.strip())
                        if 'event_code' in event:
                            canonical_events.append(event['event_code'])
                    except:
                        continue
        except:
            pass

    # Check event_code format: ^EVT_[A-Z0-9_]+$
    import re
    invalid_events = [e for e in canonical_events if not re.match(r"^EVT_[A-Z0-9_]+$", e)]

    status = "UNKNOWN" if len(canonical_events) == 0 else ("PASS" if not invalid_events else "FAIL")
    results.append({
        "Check": "Event Canonical",
        "Rule": "event_code must match ^EVT_[A-Z0-9_]+$",
        "Status": status,
        "Details": f"Found {len(invalid_events)} invalid events" if invalid_events else ("No events to check" if len(canonical_events) == 0 else "All events canonical"),
        "Count": len(canonical_events)
    })

    # 2. Idempotency check
    idempotency_events = []
    if event_log_path.exists():
        try:
            with open(event_log_path, 'r', encoding='utf-8') as f:
                for line in f:
                    try:
                        event = json.loads(line.strip())
                        if 'idempotency_key' in event and event['idempotency_key']:
                            idempotency_events.append(event['idempotency_key'])
                    except:
                        continue
        except:
            pass

    missing_idempotency = len(canonical_events) - len(idempotency_events)

    results.append({
        "Check": "Idempotency",
        "Rule": "All events must have idempotency_key",
        "Status": "PASS" if missing_idempotency == 0 else "WARNING" if missing_idempotency < len(canonical_events) else "FAIL",
        "Details": f"{missing_idempotency} events missing idempotency_key" if missing_idempotency else "All events have idempotency_key",
        "Count": len(idempotency_events)
    })

    # 3. Append-only check - đọc ingest_ts
    data_path = repo_root / "data"
    jsonl_count = sum(1 for _ in data_path.rglob("*.jsonl")) if data_path.exists() else 0
    
    # Check timestamp order nếu có event log
    append_only_status = "UNKNOWN"
    if event_log_path.exists():
        try:
            timestamps = []
            with open(event_log_path, 'r', encoding='utf-8') as f:
                for line in f:
                    try:
                        event = json.loads(line.strip())
                        ingest_ts = event.get('ingest_ts')
                        if ingest_ts:
                            timestamps.append(ingest_ts)
                    except:
                        continue
            
            # Check if timestamps are increasing
            if len(timestamps) >= 2:
                append_only_status = "PASS" if timestamps == sorted(timestamps) else "FAIL"
            elif len(timestamps) == 1:
                append_only_status = "UNKNOWN"  # Only 1 record, can't determine
            else:
                append_only_status = "UNKNOWN"  # No timestamps
        except:
            pass
    
    results.append({
        "Check": "Append-Only",
        "Rule": "All output/log is JSONL append to data/ with increasing ingest_ts",
        "Status": append_only_status,
        "Details": f"Found {jsonl_count} JSONL files in data/" if jsonl_count > 0 else "No JSONL files found",
        "Count": jsonl_count
    })

    # 4. Provider-neutral check
    registry_data = regs.get("thresholds", {})
    canonical_fields = []
    vendor_fields = []

    def check_provider_neutral(obj, parent_key=""):
        if isinstance(obj, dict):
            for k, v in obj.items():
                full_key = f"{parent_key}.{k}" if parent_key else k
                if k.startswith(('canonical.', 'canonical_')):
                    canonical_fields.append(full_key)
                elif any(prefix in k for prefix in ['vendor_', 'provider_', 'raw.']):
                    vendor_fields.append(full_key)
                check_provider_neutral(v, full_key)

    check_provider_neutral(registry_data)

    results.append({
        "Check": "Provider-Neutral",
        "Rule": "canonical.* without vendor prefix; raw in provider_raw.*",
        "Status": "PASS" if canonical_fields else "WARNING",
        "Details": f"Found {len(canonical_fields)} canonical fields, {len(vendor_fields)} raw fields",
        "Count": len(canonical_fields)
    })

    # 5. Consent/PII check - đọc thresholds.yaml đúng schema tiers
    thresholds_data = regs.get("thresholds", {})
    pii_threshold = get_threshold("unconsented_pii_risk", thresholds_data)
    
    # Lưu ý schema event_store/event_log.jsonl (từ ingest_pipeline):
    # {
    #   event_code, event_ts, idempotency_key,
    #   payload: {...},  ingest_ts, source_batch_id, event_log_id
    # }
    # => PII/consent nằm trong payload (không nằm ở key "record").
    pii_events = []
    if event_log_path.exists():
        try:
            with open(event_log_path, 'r', encoding='utf-8') as f:
                for line in f:
                    try:
                        event = json.loads(line.strip())
                        payload = event.get('payload', {})
                        if not isinstance(payload, dict):
                            payload = {}

                        # PII được chuẩn hoá theo prefix pii_* (thông tin định danh cá nhân)
                        has_pii = any(str(k).lower().startswith('pii_') for k in payload.keys())

                        # consent_flag (cờ đồng ý) mặc định là chưa có (None) => coi như chưa consent.
                        consent_flag = payload.get('consent_flag', None)
                        if has_pii and consent_flag is not True:
                            pii_events.append(event)
                    except Exception:
                        continue
        except Exception:
            pass

    # Đánh giá theo tiers
    pii_count = len(pii_events)
    pii_status = "UNKNOWN"
    pii_details = "No PII threshold found in registry"
    
    if pii_threshold:
        tiers = pii_threshold.get("tiers", [])
        pii_status, matched_tier = eval_tiers(pii_count, tiers, "count")
        pii_details = f"Unconsented PII events: {pii_count}"
        if matched_tier:
            pii_details += f" (matched: {matched_tier.get('tier', 'N/A')})"
    elif len(canonical_events) > 0:
        # Nếu không có threshold nhưng có events => FAIL vì PII không được phép
        pii_status = "FAIL"
        pii_details = f"Unconsented PII events: {pii_count} (no threshold in registry - PII not allowed)"
    
    results.append({
        "Check": "Consent/PII",
        "Rule": "No PII without consent; Unconsented_PII_Risk kill-switch",
        "Status": pii_status,
        "Details": pii_details,
        "Count": pii_count
    })

    # 6. Gate Rule check - evidence_pass_rate
    evidence_threshold = get_threshold("evidence_pass_rate", thresholds_data)
    
    # Tính evidence pass rate từ file evidence_qa.jsonl nếu có
    evidence_pass_rate = None
    evidence_count = 0
    evidence_path = repo_root / "data" / "evidence" / "evidence_qa.jsonl"
    if evidence_path.exists():
        try:
            total_evidence = 0
            passed_evidence = 0
            with open(evidence_path, 'r', encoding='utf-8') as f:
                for line in f:
                    try:
                        evidence = json.loads(line.strip())
                        if evidence.get("qa_pass_flag") is not None:
                            total_evidence += 1
                            if evidence.get("qa_pass_flag"):
                                passed_evidence += 1
                    except:
                        continue
            
            if total_evidence > 0:
                evidence_pass_rate = passed_evidence / total_evidence
                evidence_count = total_evidence
        except:
            pass
    
    # Đánh giá theo tiers
    gate_status = "UNKNOWN"
    gate_details = "No evidence data found"
    
    if evidence_pass_rate is not None and evidence_threshold:
        tiers = evidence_threshold.get("tiers", [])
        gate_status, matched_tier = eval_tiers(evidence_pass_rate, tiers, "rate")
        gate_details = f"Evidence pass rate: {evidence_pass_rate:.2%}"
        if matched_tier:
            gate_details += f" (matched: {matched_tier.get('tier', 'N/A')})"
    elif evidence_pass_rate is not None:
        # Có data nhưng không có threshold
        gate_status = "UNKNOWN"
        gate_details = f"Evidence pass rate: {evidence_pass_rate:.2%} (no threshold in registry)"
    elif evidence_threshold:
        # Có threshold nhưng không có data
        gate_status = "UNKNOWN"
        gate_details = "No evidence data found"
    
    results.append({
        "Check": "Gate Rule",
        "Rule": "No Evidence + Bad Evidence = No Pay",
        "Status": gate_status,
        "Details": gate_details,
        "Count": f"{evidence_pass_rate:.2%}" if evidence_pass_rate is not None else "N/A"
    })

    # 7. KPI Tree K0-K8 check - đọc từ metrics.csv
    # metrics.csv có cột k_level (K0..K8). metric_code KHÔNG chứa 'K0' text.
    kpis = [f"K{i}" for i in range(9)]
    found_levels = []
    metrics_df = regs.get("metrics")

    try:
        if isinstance(metrics_df, pd.DataFrame) and "k_level" in metrics_df.columns:
            levels = set([str(x).strip() for x in metrics_df["k_level"].dropna().unique().tolist()])
            found_levels = [k for k in kpis if k in levels]
    except Exception:
        found_levels = []

    status = "UNKNOWN" if len(found_levels) == 0 else ("PASS" if len(found_levels) >= 9 else "WARNING")
    results.append({
        "Check": "KPI Tree",
        "Rule": "K0-K8 locked; K9/K10 backlog",
        "Status": status,
        "Details": f"Found {len(found_levels)}/9 required levels: {', '.join(found_levels)}",
        "Count": len(found_levels)
    })

    return pd.DataFrame(results)

# =============================================================================
# MAIN PAGE (Streamlit multipage)
# =============================================================================

# Streamlit multipage: các page khác nằm trong thư mục `pages/` (00_*.py, 01_*.py...)
st.set_page_config(
    page_title="OK Computer - Yên Lạc GD1",
    layout="wide",
    initial_sidebar_state="expanded",
    menu_items={
        "Get Help": None,
        "Report a bug": None,
        "About": "OK Computer D2Com Pilot Yên Lạc V5.0.2"
    }
)

# Load registry + demo KPI
regs = load_registries()
kpi_data = load_dashboard_data()

st.title("🏠 OK Computer: D2Com Pilot Yên Lạc")
st.caption("V5.0.2 | Registry-first (lấy registry làm chuẩn) | Append-only (chỉ thêm) | Consent-compliant (đúng consent)")

# Demo Status Banner
col_status1, col_status2, col_status3, col_status4 = st.columns(4)

with col_status1:
    st.metric("Demo Status", "🟢 READY")

with col_status2:
    registry_count = sum(1 for _ in Path("registry").rglob("*.yaml")) if Path("registry").exists() else 0
    st.metric("Registry Files", registry_count)

with col_status3:
    data_files = list(Path("data").rglob("*.jsonl")) if Path("data").exists() else []
    st.metric("Data JSONL", len(data_files))

with col_status4:
    st.metric("Accepted Events", int(kpi_data.get("accepted_events", 0)))

st.markdown("---")

st.header("🔍 Audit Diff | Đối chiếu LOCKED decisions")
st.markdown("Audit diff đối chiếu các nguyên tắc đã khóa: event canonical, idempotency, append-only, consent/PII, KPI tree...")

audit_df = audit_diff_check(regs)

def color_status(val):
    if val == "PASS":
        return "background-color: #d4edda; color: #155724"
    if val == "FAIL":
        return "background-color: #f8d7da; color: #721c24"
    if val == "WARNING":
        return "background-color: #fff3cd; color: #856404"
    return "background-color: #e2e3e5; color: #6c757d"

st.dataframe(
    audit_df.style.applymap(color_status, subset=["Status"]),
    use_container_width=True,
    height=420,
)

pass_count = int((audit_df["Status"] == "PASS").sum())
total_count = len(audit_df)

if pass_count == total_count:
    st.success(f"✅ All {total_count} audit checks PASSED. Sẵn sàng go-live demo.")
else:
    fail_count = int((audit_df["Status"] == "FAIL").sum())
    unknown_count = int((audit_df["Status"] == "UNKNOWN").sum())
    warning_count = int((audit_df["Status"] == "WARNING").sum())

    if fail_count:
        st.error(f"❌ {fail_count}/{total_count} check FAIL. Chưa nên go-live.")
    if unknown_count:
        st.warning(f"⚠️ {unknown_count}/{total_count} check UNKNOWN. Thiếu data để kết luận.")
    if warning_count:
        st.info(f"ℹ️ {warning_count}/{total_count} check WARNING. Nên rà thêm.")

st.markdown("---")
st.caption("Tip: mở menu trái để vào các page: Glossary, Registry Viewer, Gate Monitor, Quarantine Queue, Kill-Switch Panel...")

st.markdown("<div style='text-align: center; color: #6c757d; padding: 1rem;'><small>OK Computer D2Com Pilot Yên Lạc V5.0.2 | Append-only & Consent first</small></div>", unsafe_allow_html=True)
