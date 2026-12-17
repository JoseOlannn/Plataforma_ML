# Architecture & Security Decisions

1. **Flask + Jinja2 over React SPA**: Preserves zero-build simplicity and keeps deployment single-process while achieving WCAG 2.1 AA, strict CSP (zero inline JS), and modular ES/EN client scripts.
2. **Session-bound CSRF + Strict CSP**: Uses `secrets.token_urlsafe(32)` + `hmac.compare_digest` without extra Flask-WTF dependency; removes all inline `<script>` execution and `on*` handlers by passing server data via `<script type="application/json">` islands.
3. **UUID Model Store + SHA-256 Integrity**: Replaces shared global `models/latest_model.joblib` with `models/<uuid>/pipeline.joblib` + `metadata.json` verified via SHA-256 before `joblib.load()`, preventing cross-tab overwrites, path traversal, and tampered artifact deserialization.
4. **SDK Migration to `google-genai`**: Replaces deprecated `google-generativeai` with `google.genai.Client`, isolating system instructions via `GenerateContentConfig`.
5. **Universal XAI & Auto-Compare**: Combines native `feature_importances_` / multiclass-averaged `coef_` with `permutation_importance` fallback so every supported algorithm provides explainability.
