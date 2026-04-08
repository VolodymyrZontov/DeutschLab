# DeutschLab

DeutschLab is a local single-user German learning app.

Current version includes one trainer:
- `verb_preposition`

The app consists of:
- a Python backend with HTTP API;
- a static frontend on plain HTML, CSS, and JavaScript.

## Features

- manual block start;
- `Random`, `Test`, and `Drill` modes;
- separate `Problem mode` flag;
- question flow with `Check -> Next`;
- independent feedback for preposition and case;
- block completion without automatic restart for `Random`/`Test`.
- `Drill` specifics:
  - fixed window of `5` questions;
  - automatic repeat of current window until full success;
  - automatic transition to the next window after full success;
  - `Problem mode` is disabled in `Drill`;
  - case-check cannot be disabled in `Drill`.

## Requirements

- Python `3.9+`
- `pip`

## Installation

1. Create and activate a virtual environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

2. Install runtime dependencies:

```bash
pip install -r requirements.txt
```

3. Optional: install development dependencies for the frontend smoke test:

```bash
pip install -r requirements-dev.txt
python3 -m playwright install chromium
```

## Project Structure

- `app/backend/` - backend API and domain logic
- `app/frontend/` - static frontend app
- `data/verb_preposition/` - trainer data and stats files
- `tests/` - unit, integration, and smoke tests
- `docs/` - architecture notes and API contract

## Run Locally

1. Start the backend API:

```bash
python3 -m app.backend.main
```

Backend runs at:
- `http://127.0.0.1:8000`

2. In a second terminal, start the frontend static server:

```bash
python3 -m http.server 5173 --directory app/frontend
```

3. Open the app in a browser:

- `http://127.0.0.1:5173`

## API Overview

Main endpoints:
- `GET /api/trainers`
- `GET /api/trainers/verb_preposition/config`
- `POST /api/trainers/verb_preposition/blocks`
- `POST /api/trainers/verb_preposition/check`

Detailed API examples are documented in:
- [docs/api_contract.md](docs/api_contract.md)

## Smoke Test

Run the frontend browser smoke test:

```bash
python3 -m unittest tests.test_frontend_smoke -v
```

Run the full test suite:

```bash
python3 -m unittest discover -s tests -p 'test_*.py' -v
```

## Notes

- Frontend expects the backend API at `http://127.0.0.1:8000` by default.
- Trainer content is stored in `data/verb_preposition/data.txt`.
- Stats are persisted in `data/verb_preposition/stats.txt`.
- Drill progress is persisted in `data/verb_preposition/drill_state.txt`.
