.PHONY: setup test warehouse train explain bi all clean
PYTHON=.venv/bin/python

setup:
	python -m venv .venv
	.venv/bin/python -m pip install --upgrade pip
	.venv/bin/pip install -r requirements.txt

test:
	$(PYTHON) -m pytest -q

warehouse:
	$(PYTHON) src/build_warehouse.py

train:
	$(PYTHON) src/train.py

explain:
	$(PYTHON) src/explain.py

bi:
	$(PYTHON) src/build_bi_marts.py

all:
	$(PYTHON) src/run_pipeline.py

clean:
	rm -f data/warehouse/saas_analytics.duckdb
	rm -f models/churn_model.joblib
	rm -f reports/*.csv reports/*.json reports/figures/*.png
	rm -f powerbi/exports/*.csv
