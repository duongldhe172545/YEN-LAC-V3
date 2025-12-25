#!/bin/bash
# Test script for D2Com Pilot Yên Lạc - Out-of-Box Experience
# Tests all 4 conditions (C1-C4) for demo validation

echo "=========================================="
echo "OK Computer D2Com Pilot Yên Lạc - V5.0.2"
echo "Out-of-Box Experience Test Suite"
echo "=========================================="

# C1: Compile Quarantine Queue page
echo -e "\n🔍 C1: Testing Quarantine Queue syntax..."
if python -m pycompile code/ok_computer/pages/03_Quarantine_Queue.py 2>/dev/null || python -c "import ast; ast.parse(open('code/ok_computer/pages/03_Quarantine_Queue.py').read())"; then
    echo "✅ C1 PASSED: Quarantine Queue syntax valid"
else
    echo "❌ C1 FAILED: Quarantine Queue syntax error"
    exit 1
fi

# C2: Reset demo data
echo -e "\n🔄 C2: Resetting demo data..."
if python code/scripts/reset_demo_data.py --repo_root . >/dev/null 2>&1; then
    echo "✅ C2 PASSED: Demo data reset successfully"
else
    echo "❌ C2 FAILED: Demo data reset failed"
    exit 1
fi

# C3: Run ingest pipeline
echo -e "\n📥 C3: Running ingest pipeline..."
result=$(python code/scripts/ingest_events.py --repo_root . --input_csv demo_inputs/events/events_demo.csv --source_batch_id DEMO_OUTOFBOX_001 2>&1)
echo "Ingest result: $result"

if echo "$result" | grep -q "accepted=[1-9]"; then
    echo "✅ C3 PASSED: Ingest accepted events"
else
    echo "❌ C3 FAILED: Ingest did not accept events"
    exit 1
fi

# C4: Generate KPI pulse
echo -e "\n📊 C4: Generating KPI pulse..."
result=$(python code/scripts/demo_kpi_pulse.py --repo_root . 2>&1)
echo "KPI result: $result"

if echo "$result" | grep -q '"accepted_events": [1-9]' && echo "$result" | grep -q '"unique_house_count": [1-9]'; then
    echo "✅ C4 PASSED: KPI pulse shows valid data"
else
    echo "❌ C4 FAILED: KPI pulse shows zero data"
    exit 1
fi

echo -e "\n=========================================="
echo "🎉 ALL TESTS PASSED! Out-of-Box Experience Ready"
echo "📦 Demo is ready for 'unzip xong chạy được ngay'"
echo "=========================================="

echo -e "\n🚀 To start the demo:"
echo "   streamlit run code/ok_computer/app.py"

echo -e "\n📁 Demo location:"
echo "   $(pwd)"