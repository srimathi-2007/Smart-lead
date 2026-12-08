# API Documentation

Base URL: `/api/v1` (Interactive OpenAPI docs available at `/docs`).

## Authentication
- `POST /auth/register`: Register a new user (`sales_rep` or `manager`).
- `POST /auth/login`: Authenticate with email/password and receive a JWT Bearer token.
- `GET /auth/me`: Return authenticated user profile.

## Leads & CRM Workflow
- `GET /leads`: Paginated, searchable, and filterable list of leads (`lead_category`, `lead_source`, `sales_status`, `sort_by`).
- `POST /leads`: Create a new lead and auto-score it.
- `POST /leads/public-enquiry`: Simulated website enquiry submission endpoint (persists lead + score to CRM).
- `GET /leads/{lead_id}`: Fetch lead profile, latest prediction + SHAP drivers, and activity logs.
- `PUT /leads/{lead_id}`: Update lead attributes and automatically re-score.
- `DELETE /leads/{lead_id}`: Delete lead record.
- `POST /leads/{lead_id}/follow-up`: Record counselor follow-up note, sales status, and conversion outcome.

## Predictions & Analytics
- `POST /predictions/score`: Score a prospective lead payload in real time (optionally saving to CRM).
- `GET /predictions/history/{lead_id}`: Retrieve historical scores for a lead.
- `GET /analytics/overview`: Executive KPIs, dataset presence status, score distribution, and channel performance.
- `GET /analytics/engagement`: Conversion rates grouped by origin, occupation, and time spent on site.
- `GET /analytics/model-evaluation`: Validation leaderboard, held-out test metrics, confusion matrix, ROC points, and SHAP summary.

## Model Management & Reports
- `GET /models`: List registered model versions.
- `POST /models/upload-dataset`: Upload and validate `Leads.csv`, train models, and import records.
- `POST /models/retrain`: Trigger model retraining (Admin/Manager RBAC required).
- `GET /reports/export-csv`: Download scored leads CSV (optional `lead_category` filter).
- `GET /reports/analytics-json`: Download analytics JSON bundle.
- `GET /reports/metrics-json`: Download ML evaluation JSON.
- `GET /reports/figures/{figure_name}`: Download PNG evaluation charts.
