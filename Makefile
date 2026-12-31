.PHONY: ingest validate dashboard test

ingest:
	python -m pipeline.ingest

validate:
	python -m pipeline.validate

dashboard:
	python -m streamlit run dashboard/app.py

test:
	python -m pytest -q

label:
	python -m pipeline.label_rows

build:
	python -m pipeline.build