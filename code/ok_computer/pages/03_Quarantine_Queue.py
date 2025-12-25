"""
Quarantine Queue Monitor
Author: OK Computer AI Agent
Version: 5.0.2 - Fixed Schema Compliance

Monitor and manage quarantined events that failed validation.
Đọc đúng schema từ ingest_pipeline: ingest_ts, source_batch_id, reason, errors, record
"""

import json
from pathlib import Path
from typing import List, Dict, Any

import pandas as pd
import streamlit as st

# Page config
st.set_page_config(
    page_title="Quarantine Queue",
    layout="wide"
)

st.title("🚫 Quarantine Queue")
st.caption("Monitor and manage quarantined events that failed validation | Giám sát sự kiện bị cách ly do lỗi")

# Load registry for context
from registry_loader import load_registries

regs = load_registries()
repo_root = Path(regs["repo_root"]) if isinstance(regs.get("repo_root"), str) else Path(".")

# Load quarantine data
quarantine_path = repo_root / "data" / "quarantine" / "quarantine_events.jsonl"

@st.cache_data(ttl=60)
def load_quarantine_events() -> List[Dict[str, Any]]:
    """Load quarantined events from file - đọc đúng schema ingest_pipeline"""
    events = []
    if quarantine_path.exists():
        try:
            with open(quarantine_path, 'r', encoding='utf-8') as f:
                for line in f:
                    try:
                        event = json.loads(line.strip())
                        events.append(event)
                    except json.JSONDecodeError:
                        continue
        except Exception:
            pass
    return events

quarantine_events = load_quarantine_events()

# Helper functions
def extract_from_record(record: Dict[str, Any], key: str) -> str:
    """Extract value từ record hoặc payload"""
    if not record:
        return "N/A"
    
    # Thử lấy trực tiếp từ record
    value = record.get(key)
    if value:
        return str(value)
    
    # Thử lấy từ payload nếu có
    payload = record.get("payload", {})
    if isinstance(payload, dict):
        value = payload.get(key)
        if value:
            return str(value)
    
    return "N/A"

def has_pii_in_record(record: Dict[str, Any]) -> bool:
    """Check if record contains PII data"""
    if not record:
        return False
    
    # Flatten record và payload để check
    def check_dict(d: Dict[str, Any]) -> bool:
        return any(key.startswith('pii_') for key in d.keys())
    
    # Check record trực tiếp
    if check_dict(record):
        return True
    
    # Check payload nếu có
    payload = record.get("payload", {})
    if isinstance(payload, dict) and check_dict(payload):
        return True
    
    return False

# Summary stats - đọc đúng schema mới
col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric("Total Quarantined", len(quarantine_events))

with col2:
    # Group by reason từ schema mới
    reasons = {}
    for event in quarantine_events:
        reason = event.get('reason', 'Unknown')
        reasons[reason] = reasons.get(reason, 0) + 1
    
    if reasons:
        top_reason = max(reasons, key=reasons.get)
        st.metric("Top Reason", f"{top_reason} ({reasons[top_reason]})")
    else:
        st.metric("Top Reason", "None")

with col3:
    # Events with PII - check từ record
    pii_count = sum(1 for e in quarantine_events if has_pii_in_record(e.get('record', {})))
    st.metric("With PII", pii_count)

with col4:
    # Events by source batch từ schema mới
    batches = {}
    for e in quarantine_events:
        batch = e.get('source_batch_id', 'Unknown')
        batches[batch] = batches.get(batch, 0) + 1
    if batches:
        top_batch = max(batches, key=batches.get)
        st.metric("Top Batch", f"{top_batch} ({batches[top_batch]})")
    else:
        st.metric("Top Batch", "None")

# Filter options
st.markdown("---")
st.subheader("🔍 Filters")

col_filter1, col_filter2, col_filter3 = st.columns(3)

with col_filter1:
    reason_filter = st.multiselect(
        "Filter by Reason:",
        options=list(reasons.keys()) if reasons else ["No data"],
        default=[]
    )

with col_filter2:
    batch_filter = st.multiselect(
        "Filter by Batch:",
        options=list(batches.keys()) if batches else ["No data"],
        default=[]
    )

with col_filter3:
    has_pii_filter = st.selectbox(
        "Contains PII:",
        options=["All", "Yes", "No"]
    )

# Apply filters
filtered_events = quarantine_events

if reason_filter:
    filtered_events = [e for e in filtered_events if e.get('reason', '') in reason_filter]

if batch_filter:
    filtered_events = [e for e in filtered_events if e.get('source_batch_id', '') in batch_filter]

if has_pii_filter == "Yes":
    filtered_events = [e for e in filtered_events if has_pii_in_record(e.get('record', {}))]
elif has_pii_filter == "No":
    filtered_events = [e for e in filtered_events if not has_pii_in_record(e.get('record', {}))]

# Display events
st.markdown(f"### 📋 Showing {len(filtered_events)} quarantined events")

if filtered_events:
    # Convert to DataFrame for display - đúng schema mới
    df_data = []
    for i, event in enumerate(filtered_events):
        record = event.get('record', {})
        
        # Extract từ record hoặc payload
        house_id = extract_from_record(record, 'house_id')
        event_code = extract_from_record(record, 'event_code')
        
        # Count errors (nếu là list/dict)
        errors = event.get('errors', [])
        errors_count = len(errors) if isinstance(errors, list) else 1
        
        df_data.append({
            "#": i + 1,
            "ingest_ts": event.get('ingest_ts', 'N/A'),
            "source_batch_id": event.get('source_batch_id', 'Unknown'),
            "reason": event.get('reason', 'Unknown'),
            "errors_count": errors_count,
            "house_id": house_id,
            "event_code": event_code,
            "pii": "Yes" if has_pii_in_record(record) else "No"
        })
    
    df = pd.DataFrame(df_data)
    
    # Color code PII column
    def color_pii(val):
        if val == "Yes":
            return "background-color: #ffcccc; color: #cc0000"
        return ""
    
    st.dataframe(
        df.style.applymap(color_pii, subset=["pii"]),
        use_container_width=True,
        height=400
    )
    
    # Show full record details if requested
    if st.checkbox("Show raw records", value=False) and len(filtered_events) > 0:
        st.markdown("### 📄 Raw Records")
        for i, event in enumerate(filtered_events):
            with st.expander(f"Event {i+1} - {event.get('event_code', 'N/A')}"):
                st.json(event)
    
    # Event details expander
    if len(filtered_events) > 0:
        st.markdown("### 🔍 Event Details")
        event_index = st.selectbox("Select event to view details:", range(len(filtered_events)), format_func=lambda x: f"Event {x+1}")
        
        if event_index < len(filtered_events):
            selected_event = filtered_events[event_index]
            st.json(selected_event)
            
            # Action buttons
            col_btn1, col_btn2, col_btn3 = st.columns(3)
            
            with col_btn1:
                if st.button("✅ Approve & Release"):
                    st.info("Approval workflow - would move event to event_store")
            
            with col_btn2:
                if st.button("🔄 Request Correction"):
                    st.info("Correction workflow - would create EVT_CORRECTION event")
            
            with col_btn3:
                if st.button("🗑️ Delete Permanently"):
                    st.warning("Deletion workflow - would permanently remove PII data")

else:
    st.info("No quarantined events match the current filters.")

# Bulk actions
st.markdown("---")
st.subheader("⚡ Bulk Actions")

if len(filtered_events) > 0:
    col_bulk1, col_bulk2 = st.columns(2)
    
    with col_bulk1:
        if st.button("📤 Export to CSV"):
            export_data = []
            for event in filtered_events:
                record = event.get('record', {})
                export_data.append({
                    "ingest_ts": event.get('ingest_ts'),
                    "source_batch_id": event.get('source_batch_id'),
                    "reason": event.get('reason'),
                    "errors": json.dumps(event.get('errors', [])),
                    "house_id": extract_from_record(record, 'house_id'),
                    "event_code": extract_from_record(record, 'event_code'),
                    "record": json.dumps(record, ensure_ascii=False)
                })
            
            df_export = pd.DataFrame(export_data)
            csv = df_export.to_csv(index=False)
            st.download_button(
                label="📥 Download CSV",
                data=csv,
                file_name=f"quarantine_export_{pd.Timestamp.now().strftime('%Y%m%d_%H%M%S')}.csv",
                mime="text/csv"
            )
    
    with col_bulk2:
        if st.button("📊 Generate Report"):
            st.info("Generating quarantine analysis report...")
            
            report = {
                "total_quarantined": len(quarantine_events),
                "filtered_count": len(filtered_events),
                "reasons_breakdown": reasons,
                "pii_count": pii_count,
                "generated_at": pd.Timestamp.now().isoformat()
            }
            
            st.json(report)

# Footer
st.markdown("---")
st.markdown("<small>Quarantine Queue | OK Computer D2Com Pilot Yên Lạc V5.0.2 | Data Privacy Compliant</small>", 
            unsafe_allow_html=True)

# Cache cleanup
st.cache_data.clear()
