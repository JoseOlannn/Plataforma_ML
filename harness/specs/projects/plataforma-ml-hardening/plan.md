# Architecture Plan — Plataforma ML Hardening & Upgrade

## Module Boundaries
- `security.py`: Session CSRF tokens, HTTP security headers (CSP), CSV upload validator, training parameter allowlists & clamping, CSV formula injection sanitizer, safe download filenames.
- `model_store.py`: Isolated UUID-keyed model persistence under `models/<uuid>/` (`pipeline.joblib` + `metadata.json`), SHA-256 verification before `joblib.load()`, path traversal prevention, retention pruning (max 20), and schema-guided live payload coercion.
- `ml_engine.py`: Zero-leakage `Pipeline`, stratified split, K-Fold CV, `auto` model comparison leaderboard, overfitting diagnostics, universal XAI (`permutation_importance` fallback), clean matplotlib/seaborn charts, and `model_store` integration.
- `chatbot.py`: `google-genai` client with `system_instruction`, context key whitelisting, input length limits, and simulated offline fallback.
- `app.py`: Flask routes with `before_request` CSRF check, `after_request` security headers, safe SQLite context managers, error handlers (`403`, `413`, `500`), session model isolation, and dynamic Python code export.
- `templates/` & `static/`: WCAG 2.1 AA semantic HTML without inline JS, `<script type="application/json">` data islands, `DOMPurify` Markdown sanitization, live CSV preview, and complete ES/EN i18n.
