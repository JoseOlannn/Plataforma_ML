# Tasks — Plataforma ML Hardening & Upgrade

- [x] **T1**: Setup Python 3.12 `.venv` via `uv`, update `requirements.txt` (`google-genai`, `pytest`), create `.env.example`, clean `static/plot_44cc6ded.png`, update `.gitignore`.
  - `verify: .venv\Scripts\python.exe -c "import flask, sklearn, pandas, numpy, matplotlib, seaborn, joblib, pytest; from google import genai; print('OK')"` -> OK 1.10.0
- [x] **T2**: Implement `security.py` and `model_store.py`.
  - `verify: .venv\Scripts\pytest.exe -v tests/test_security.py` -> 14 passed
- [x] **T3**: Upgrade `ml_engine.py` (zero-leakage preprocessing, stratified CV, overfitting detection, `auto` leaderboard, universal XAI, schema extraction).
  - `verify: .venv\Scripts\pytest.exe -v tests/test_ml_pipeline.py` -> 17 passed
- [x] **T4**: Upgrade `chatbot.py` (`google-genai`) and harden `app.py` (CSRF, headers, session isolation, SQLite context managers, safe error handling).
  - `verify: .venv\Scripts\pytest.exe -v tests/test_routes.py` -> 1 passed (full E2E flow)
- [x] **T5**: Redesign templates (`base.html`, `index.html`, `results.html`, `diagnostic.html`, `history.html`) and static assets (`style.css`, `main.js`, `results.js`, `chat.js`, `i18n.js`) for WCAG 2.1 AA and strict CSP.
  - `verify: .venv\Scripts\pytest.exe -v` -> 32 passed
- [x] **T6**: Run full automated tests + legacy compatibility scripts (`test_ml_engine.py`, `validation_test.py`).
  - `verify: .venv\Scripts\pytest.exe -v; .venv\Scripts\python.exe test_ml_engine.py; .venv\Scripts\python.exe validation_test.py` -> 32 passed, 0 failures
- [ ] **T7**: Live browser verification across routes, keyboard accessibility, ES/EN toggle, CSV preview, Auto-Compare, and live prediction; update `PROGRESS.md` and `README.md`.
  - `verify: Browser subagent timed out on Chrome DevTools MCP list_pages awaiting "Allow remote debugging?" dialog in Google Chrome. PROGRESS.md and README.md updated.`
