PYTHON ?= .venv/bin/python
APP_DIR := crawler
PORT ?= 5001

.PHONY: install run run-debug

install: 
	$(PYTHON) -m pip install -r requirements.txt

run:
	FLASK_APP=$(APP_DIR)/app.py $(PYTHON) -m flask run --port $(PORT)

run-debug:
	FLASK_APP=$(APP_DIR)/app.py $(PYTHON) -m flask run --port $(PORT) --debug
