# Frontend Shell

## Chosen Stack

- Plain `HTML + CSS + Vanilla JavaScript` (no build tooling).
- Pragmatic for local single-user app and quick API integration.

## Entry Points

- Main UI entry: `app/frontend/index.html`
- API module: `app/frontend/static/js/api.js`
- App shell module: `app/frontend/static/js/app.js`
- Session state module: `app/frontend/static/js/sessionState.js`
- Styles: `app/frontend/static/css/app.css`

## Local Run

1. Start backend API:

```bash
python3 -m app.backend.main
```

2. Start frontend static server (in another terminal):

```bash
python3 -m http.server 5173 --directory app/frontend
```

3. Open:

- `http://127.0.0.1:5173`

## Notes

- Frontend reads trainers and trainer config from backend API.
- Block launch form posts to `POST /api/trainers/verb_preposition/blocks`.
- Answer check posts to `POST /api/trainers/verb_preposition/check`.
- Active block is kept in client session state (`items`, `currentIndex`).
- Each question uses backend-provided `preposition_options` (3 unique options, including the correct one).
- Global header toggle controls case-check mode for the whole user session.
- Question flow supports `Check -> Next`, separate preposition/case feedback, and block completion state without auto-restart.
- UI modes: `Random`, `Test`, `Drill`.
- In `Drill` mode frontend locks launch controls and semantics:
  - `Problem mode` is disabled;
  - `Block size` is fixed to `5`;
  - global `case-toggle` is locked on and cannot weaken answer checks.
- `Drill` flow auto-restarts with either:
  - repeat current window (`Repeat current drill block.`);
  - transition to next window (`Moved to next drill block.`).
- API base URL defaults to `http://127.0.0.1:8000`.
- Override API base via `window.DEUTSCHLAB_API_BASE` before loading `app.js`.

## Smoke Test

- Tool: Playwright (Python)
- Command:

```bash
python3 -m unittest tests.test_frontend_smoke -v
```
