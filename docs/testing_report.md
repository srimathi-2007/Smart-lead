# SmartLead AI — Testing Report

## 1. Backend Automated Tests (`pytest`)
Executed via `python -m pytest backend/tests -v --rootdir=.`:
- **Result**: **8 passed, 0 failed** in `4.30s`.
- **Test Cases Verified**:
  1. `backend/tests/test_analytics.py::test_analytics_endpoints` — Verified `/api/v1/analytics/overview`, `/api/v1/analytics/engagement`, and `/api/v1/analytics/model-evaluation`.
  2. `backend/tests/test_analytics.py::test_csv_upload_rejects_invalid_schema` — Verified invalid CSV upload returns HTTP 400 without overwriting `ml_engine/data/raw/Leads.csv`.
  3. `backend/tests/test_auth.py::test_register_login_and_me` — Verified user registration, duplicate email HTTP 409 conflict, JWT login, and `/auth/me`.
  4. `backend/tests/test_auth.py::test_protected_endpoint_requires_token` — Verified unauthenticated access to `/api/v1/leads` returns HTTP 401.
  5. `backend/tests/test_leads.py::test_lead_lifecycle_and_csv_export` — Verified lead creation with ML auto-scoring, search filtering, update + re-score, follow-up activity logging, CSV export, and deletion.
  6. `backend/tests/test_predictions.py::test_score_calculation_and_segmentation` — Verified 0–100 score calculation and High/Medium/Low threshold boundaries.
  7. `backend/tests/test_predictions.py::test_dataset_validation_real_csv` — Verified schema validation on the 9,240-row, 37-column `Leads.csv`.
  8. `backend/tests/test_predictions.py::test_prediction_api_with_shap_and_public_enquiry` — Verified `/api/v1/predictions/score`, SHAP driver output, CRM persistence, and prediction history tracking.

## 2. Frontend Tests (`vitest` + React Testing Library)
Executed via `npm test` in `frontend/`:
- **Result**: **2 test files passed, 3 tests passed** in `4.37s`.
  1. `src/__tests__/LeadScoreBadge.test.jsx` (2 tests) — High Potential badge rendering and Unscored state.
  2. `src/__tests__/Login.test.jsx` (1 test) — Login form inputs and submit button rendering.

## 3. Production Build & Live End-to-End Verification
- **Vite Production Build (`npm run build`)**: Built 2,271 modules cleanly in `7.40s` into `frontend/dist/`.
- **Live Server Integration Check**:
  - FastAPI `/health`: `200 OK` (`{"status":"healthy","service":"SmartLead AI"}`).
  - Authenticated `/api/v1/analytics/overview` (direct and via Vite `/api` proxy): `total_leads=9240`, `high=1931`, `med=1553`, `low=5756`, `conv_rate=38.54%`, `model_auc=0.8876`.
  - Real-time `/api/v1/predictions/score`: Returned `lead_score=99`, `lead_category=High Potential`, `conversion_probability=0.987` with `6` SHAP feature drivers.
  - Frontend `http://127.0.0.1:5173/`: `HTTP 200`, title `SmartLead AI` present.
