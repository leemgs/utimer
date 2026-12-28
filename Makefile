.PHONY: setup simulate analyze test clean

PYTHON ?= .venv/bin/python

setup:
	python3 -m venv .venv
	.venv/bin/python -m pip install -r docker/requirements.txt

simulate:
	$(PYTHON) scripts/run_experiments.py --seed 42 --reps 30

analyze:
	$(PYTHON) analysis/make_tables.py

test:
	$(PYTHON) -m unittest discover -s tests

clean:
	rm -f data/logs/*.csv data/out/*.csv
