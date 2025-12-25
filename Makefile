.PHONY: lint test run

lint:
	python code/scripts/validate_registry.py --repo_root .

test:
	pytest -q

run:
	streamlit run code/ok_computer/app.py

# ---- Convenience targets (demo out-of-box) ----
.PHONY: reset demo_prep demo

reset:
	python code/scripts/reset_demo_data.py --repo_root .

demo_prep:
	python code/scripts/validate_registry.py --repo_root .
	python code/scripts/reset_demo_data.py --repo_root .
	python code/scripts/preflight_templates.py --repo_root . --template_code A7_events_evt_star --input_csv demo_inputs/events/events_demo.csv
	python code/scripts/ingest_events.py --repo_root . --input_csv demo_inputs/events/events_demo.csv --source_batch_id DEMO_OUTOFBOX_001
	python code/scripts/demo_kpi_pulse.py --repo_root .

demo: demo_prep
	streamlit run code/ok_computer/app.py
