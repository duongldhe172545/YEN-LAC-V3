import json
import time
from pathlib import Path
from typing import Any, Dict, List

import pandas as pd
import streamlit as st

from audit_store import append_jsonl, read_jsonl
from registry_loader import load_registries

# English → Việt:
# - gate: cổng (quyết định cho qua/không cho qua)
# - evidence: bằng chứng (gói chứng cứ)
# - pass rate: tỷ lệ đạt
# - No Evidence + Bad Evidence No Pay: không bằng chứng + bằng chứng lỗi => không trả

st.set_page_config(page_title="Gate Monitor", layout="wide")
st.title("Gate Monitor")

regs = load_registries()
repo_root = Path(regs["repo_root"])

# --- 1) SSOT: gate_matrix ---
gate = regs.get("gate_matrix") or {}
meta = gate.get("meta", {})
st.caption(
    f"gate_matrix.version={meta.get('version')} | build_date={meta.get('build_date')} | repo_root={repo_root}"
)

colA, colB = st.columns([1, 1])
with colA:
    st.subheader("Gate Matrix (SSOT)")
    st.json(gate.get("gates", gate))

with colB:
    st.subheader("Runtime snapshot (data/)")
    event_log_path = repo_root / "data" / "event_store" / "event_log.jsonl"
    quarantine_path = repo_root / "data" / "quarantine" / "quarantine_events.jsonl"

    def count_lines(p: Path) -> int:
        if not p.exists():
            return 0
        with p.open("r", encoding="utf-8") as f:
            return sum(1 for _ in f)

    st.write(
        {
            "event_store/event_log.jsonl": str(event_log_path),
            "event_count": count_lines(event_log_path),
            "quarantine/quarantine_events.jsonl": str(quarantine_path),
            "quarantine_count": count_lines(quarantine_path),
        }
    )

st.divider()

# --- 2) evidence_pass_rate (canonical metric) ---
metrics: pd.DataFrame = regs.get("metrics")
metric_row = None
if isinstance(metrics, pd.DataFrame) and "metric_code" in metrics.columns:
    m = metrics[metrics["metric_code"].astype(str) == "evidence_pass_rate"]
    if len(m) == 1:
        metric_row = m.iloc[0].to_dict()

st.subheader("evidence_pass_rate (tỷ lệ event có Evidence Pack đạt chuẩn)")
if metric_row:
    st.caption(str(metric_row.get("definition_vi", "")))
    st.code(f"source_tables: {metric_row.get('source_tables')}")
else:
    st.warning("Không tìm thấy metric_code=evidence_pass_rate trong metrics.csv")

# Runtime evidence QA (nếu có)
evidence_qa_path = repo_root / "data" / "evidence" / "evidence_qa.jsonl"
if evidence_qa_path.exists():
    rows: List[Dict[str, Any]] = []
    with evidence_qa_path.open("r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                rows.append(json.loads(line))
            except Exception:
                continue
    if rows:
        df = pd.DataFrame(rows)
        # expect a boolean column name: passed / pass / ok
        pass_col = None
        for c in ["passed", "pass", "ok"]:
            if c in df.columns:
                pass_col = c
                break
        if pass_col:
            total = len(df)
            passed = int(df[pass_col].astype(bool).sum())
            rate = (passed / total) if total else 0.0
            st.metric("evidence_pass_rate (runtime)", f"{rate:.3f}", help=f"passed={passed} / total={total}")
            st.dataframe(df.tail(200), use_container_width=True)
        else:
            st.info(
                "Có data/evidence/evidence_qa.jsonl nhưng không thấy cột passed/pass/ok để tính pass rate."
            )
            st.dataframe(df.tail(200), use_container_width=True)
    else:
        st.info("data/evidence/evidence_qa.jsonl đang rỗng.")
else:
    st.info(
        "Chưa có runtime evidence QA ở data/evidence/evidence_qa.jsonl => evidence_pass_rate chưa tính được (GD1)."
    )

st.divider()

# --- 3) Gate decisions & No Pay reason (append-only logs) ---
st.subheader("Gate decisions (runtime log) + No Pay reason")

# (a) show quarantined records as 'No Pay reasons' for ingest stage
quarantine_path = repo_root / "data" / "quarantine" / "quarantine_events.jsonl"
if quarantine_path.exists():
    q_rows = []
    with quarantine_path.open("r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                q_rows.append(json.loads(line))
            except Exception:
                continue
    if q_rows:
        st.markdown("**Quarantine (ingest FAIL) = No Pay (tối thiểu ở bước ingest).**")
        dfq = pd.DataFrame(q_rows)
        st.dataframe(dfq.tail(200), use_container_width=True)
    else:
        st.info("Quarantine log chưa có record.")
else:
    st.info("Chưa có quarantine log.")

st.divider()

# (b) manual/simulated gate decision log (append-only)
log_path = repo_root / "data" / "audit" / "gate_decision_log.jsonl"
st.caption(f"Append-only log: {log_path}")

with st.form("append_gate_decision"):
    st.write("Append quyết định gate (demo).")
    scope = st.selectbox("scope", ["job", "transaction", "system", "house"], index=0)
    entity_id = st.text_input("entity_id (job_id/txn_id/house_id)")
    decision = st.selectbox("decision", ["PAY", "NO_PAY"], index=1)
    reason = st.text_area("reason (No Pay reason)")
    evidence_ref = st.text_input("evidence_ref (uri/file/event_log_id)")
    submit = st.form_submit_button("Append")

if submit:
    append_jsonl(
        log_path,
        {
            "ts_epoch": int(time.time()),
            "scope": scope,
            "entity_id": entity_id,
            "decision": decision,
            "reason": reason,
            "evidence_ref": evidence_ref,
            "mode": "SIMULATION",
        },
    )
    st.success("Đã append gate decision.")
    st.rerun()

records = read_jsonl(log_path)
if records:
    dfg = pd.DataFrame(records)
    st.dataframe(dfg.tail(300), use_container_width=True)
else:
    st.info("Chưa có gate decision log.")
