# Specification — Plataforma ML Hardening, ML Upgrade & UX/UI Redesign

- **Slug**: `plataforma-ml-hardening`
- **Criticality**: `medium`
- **Stack**: Python 3.12, Flask, Jinja2, scikit-learn, pandas, matplotlib/seaborn, SQLite, google-genai, Bootstrap 5, DOMPurify.

## Problem & Goals
1. **Security ("Quitar lo peligroso")**:
   - Eliminate hardcoded `secret_key` and `debug=True`.
   - Protect all `POST` endpoints against CSRF (`session['_csrf_token']` + `X-CSRF-Token`).
   - Apply strict CSP (no inline executable JS), `X-Frame-Options: DENY`, `X-Content-Type-Options: nosniff`, `Referrer-Policy`, and `Permissions-Policy`.
   - Eliminate XSS vectors in flash messages, chatbot rendering, and live prediction results.
   - Stop leaking internal stack traces (`traceback.format_exc()`) to HTTP clients.
   - Enforce CSV upload limits (16 MB, 50,000 rows, 200 cols), parameter allowlists/clamping, `secure_filename`, and CSV formula injection neutralization.
   - Isolate saved models per session (`models/<uuid>/`) with UUID validation and SHA-256 verification before `joblib.load()`.
   - Migrate deprecated `google-generativeai` to `google-genai` with separated `system_instruction` and prompt length caps.

2. **Machine Learning Engine Upgrade**:
   - Zero-leakage preprocessing (all-NaN, constant, and ID-like column pruning, `±inf` handling, median imputation, capped `OneHotEncoder(max_categories=20, min_frequency=0.01)`).
   - Stratified train/test split (when class counts allow) + dynamic K-Fold / StratifiedKFold CV (`CV Mean ± Std`).
   - Overfitting / underfitting detection (`healthy`, `overfitting`, `underfitting`).
   - `auto` mode (**Auto-Comparar Modelos**) evaluating candidates via CV and returning a sorted `leaderboard`.
   - Expanded metrics (`F1 Weighted/Macro`, `ROC-AUC`, `RMSE`, `MAE`, `MSE`, `R2 Score`), residual plots, real class labels on confusion matrices, and universal XAI (`feature_importances_`, multiclass-safe `coef_`, and `permutation_importance`).
   - Schema-aware live prediction with `predict_proba` confidence bars.

3. **UX/UI & Accessibility (`/role-ux-ui`)**:
   - Maintain Flask + Jinja2 with cohesive design tokens (`Plus Jakarta Sans`, `JetBrains Mono`, WCAG 2.1 AA >= 4.5:1 contrast).
   - Accessible navigation, skip-link, `:focus-visible`, touch targets >= 44px, `prefers-reduced-motion`, keyboard/ARIA chatbot (`Escape` closes, `role="log"`).
   - CSV dropzone with live client-side 5-row preview, progressive disclosure (`<details>`) for advanced hyperparameters, exposed Batch CSV prediction, model `.joblib` download, and `.py` script download.
   - Complete ES/EN bilingual coverage.

## Out of Scope
- Migration to React/Vite SPA, multi-user authentication/login accounts, or external cloud deployment.
