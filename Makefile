PYTHON ?= python3

.PHONY: back-run ui-run

back-run:
	$(PYTHON) -m app.backend.main

ui-run:
	$(PYTHON) -m http.server 5173 --directory app/frontend
