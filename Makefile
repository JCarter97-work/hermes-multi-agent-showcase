PYTHON ?= python

.PHONY: doctor setup-dry setup sim-429 demo demo-gif test

doctor:
	$(PYTHON) scripts/doctor.py --offline --check-profiles

setup-dry:
	$(PYTHON) scripts/setup.py --dry-run

setup:
	$(PYTHON) scripts/setup.py

sim-429:
	$(PYTHON) scripts/simulate_429.py --fail 1 --port 8765

demo:
	$(PYTHON) scripts/simulate_429.py --demo

test:
	$(PYTHON) -m pytest -v

demo-gif:
	$(PYTHON) scripts/demo.py --gif docs/demo.gif
