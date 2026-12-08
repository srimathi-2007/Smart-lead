# SmartLead AI — Real-Time Lead Scoring & Conversion Prediction Platform

SmartLead AI is a full-stack machine learning and CRM intelligence platform built for **X Education** to score prospective student enquiries, predict enrollment probability, explain key drivers using SHAP, and help sales counselors prioritize high-intent leads.

---

## 1. Real-World Business Problem Statement
X Education receives prospective student enquiries through websites, search engines (`Google`, `Organic Search`), live chat (`Olark Chat`), direct traffic, advertisements, and referrals. Across **9,240 historical records**, only **38.54%** converted into paid enrollments. SmartLead AI predicts conversion probability prior to sales calls, assigns a **0–100 Lead Score**, and prioritizes leads into actionable segments.

## 2. Project Objectives
- Analyze and clean the authentic 9,240-record, 37-column X Education `Leads.csv` dataset without generating synthetic replacement data.
- Prevent target leakage by removing identifiers and post-outcome CRM dispositions (`Tags`, `Lead Quality`, `Lead Profile`, `Last Notable Activity`, `Asymmetrique *`).
- Train and compare 5 ML algorithms (Logistic Regression, Decision Tree, Random Forest, Gradient Boosting, XGBoost) using 5-fold stratified CV and separate train/validation/test splits.
- Serve calibrated scores (`High Potential: 80–100`, `Medium Potential: 50–79`, `Low Potential: 0–49`) with local & global SHAP explainability via FastAPI REST APIs.
- Deliver an enterprise white-and-teal React + Tailwind dashboard with RBAC, CRM lead management, dataset upload workflow, model retraining, and report exports.

## 3. System Architecture
```
React + Vite + Tailwind + Recharts  <-- JWT / REST -->  FastAPI + Pydantic + RBAC
                                                              |           |
                                                SQLAlchemy / PostgreSQL   ML Engine (Scikit-learn / LightGBM / XGBoost / SHAP)
```

## 4. Technology Stack
- **Frontend**: React 18, Vite, Tailwind CSS, Recharts, Axios, Lucide Icons, Vitest + React Testing Library
- **Backend**: Python 3.11, FastAPI, Pydantic v2, Uvicorn, Passlib/Bcrypt, Python-JOSE (JWT)
- **Machine Learning**: Pandas, NumPy, Scikit-learn, XGBoost, LightGBM, SHAP, Joblib, Matplotlib, Seaborn, Jupyter
- **Database**: PostgreSQL (primary / Docker), SQLAlchemy 2.0, Alembic migrations (with local SQLite fallback for quick local runs)
- **Testing & Deployment**: Pytest, Vitest, Docker, Docker Compose, Nginx

## 5. Dataset Description
- **File**: `ml_engine/data/raw/Leads.csv` (9,240 records, 37 original columns)
- **Target**: `Converted` (`1` = 3,561 / 38.54%, `0` = 5,679 / 61.46%)
- **Missing Dataset Handling**: If `Leads.csv` is absent, the Overview screen presents a validated CSV upload workflow with clear instructions rather than generating fake data.

## 6. Folder Structure
```text
smartlead-ai/
├── frontend/          # React + Vite + Tailwind CSS dashboard & tests
├── backend/           # FastAPI API v1, services, repositories, security, pytest suite
├── ml_engine/         # Data cleaning, feature engineering, models, SHAP, scoring, 8 notebooks
├── database/          # PostgreSQL DDL (init.sql), Alembic migrations, seed_data.py
├── docs/              # Architecture, ML methodology, API docs, testing & final reports
├── scripts/           # Setup, training, dataset import, and run scripts
└── deployment/        # Docker Compose, Nginx config, backend & frontend Dockerfiles
```

## 7. Database Schema
Seven normalized tables: `users`, `leads`, `predictions`, `model_versions`, `prediction_history`, `activity_logs`, and `reports`. See [schema_documentation.md](file:///C:/Users/ELCOT/.gemini/antigravity/scratch/smartlead-ai/database/schema_documentation.md) and [init.sql](file:///C:/Users/ELCOT/.gemini/antigravity/scratch/smartlead-ai/database/init.sql).

## 8. Key API Endpoints
- `POST /api/v1/auth/register`, `POST /api/v1/auth/login`, `GET /api/v1/auth/me`
- `GET/POST /api/v1/leads`, `GET/PUT/DELETE /api/v1/leads/{id}`, `POST /api/v1/leads/{id}/follow-up`, `POST /api/v1/leads/public-enquiry`
- `POST /api/v1/predictions/score`, `GET /api/v1/predictions/history/{lead_id}`
- `GET /api/v1/analytics/overview`, `GET /api/v1/analytics/engagement`, `GET /api/v1/analytics/model-evaluation`
- `GET /api/v1/models`, `POST /api/v1/models/upload-dataset`, `POST /api/v1/models/retrain`
- `GET /api/v1/reports/export-csv`, `GET /api/v1/reports/analytics-json`, `GET /api/v1/reports/metrics-json`, `GET /api/v1/reports/figures/{name}`

## 9. ML Evaluation Results (Observed)
Trained on 6,468 rows, selected on 1,386 validation rows, evaluated on 1,386 held-out test rows:

| Model | Val ROC-AUC | Val F1 | Val Accuracy |
| :--- | :---: | :---: | :---: |
| **Gradient Boosting (Selected)** | **0.8927** | **0.7698** | **0.8261** |
| XGBoost | 0.8920 | 0.7675 | 0.8247 |
| Random Forest | 0.8831 | 0.7500 | 0.8095 |
| Logistic Regression | 0.8808 | 0.7527 | 0.8038 |
| Decision Tree | 0.8675 | 0.7486 | 0.7994 |

**Held-Out Test Set Metrics (`gradient_boosting`)**:
- **ROC-AUC**: `0.8876` | **PR-AUC**: `0.8259`
- **Accuracy**: `81.96%` | **Precision**: `76.69%` | **Recall**: `76.40%` | **F1 Score**: `0.7655`

## 10. Installation & Execution Commands

### Local Development
1. **Configure environment**:
   ```bash
   cp .env.example .env
   ```
2. **Install Python dependencies & train/seed**:
   ```bash
   python -m pip install -r requirements.txt
   python scripts/train_model.py
   python database/seed_data.py
   ```
3. **Start Backend API** (from `smartlead-ai/`):
   ```bash
   python -m uvicorn backend.app.main:app --host 127.0.0.1 --port 8000 --reload
   ```
4. **Install & Start Frontend** (in a second terminal):
   ```bash
   cd frontend
   npm install
   npm run dev
   ```
5. Open `http://localhost:5173` in your browser. For local dev demo login, set `SMARTLEAD_DEMO_PASSWORD` before running `database/seed_data.py` or register a new user on `/register`.

### Automated Tests
```bash
# Backend (from smartlead-ai/)
python -m pytest backend/tests -v --rootdir=.

# Frontend (from smartlead-ai/frontend/)
npm test
npm run build
```

### Docker Compose Deployment (PostgreSQL + Backend + Nginx Frontend)
```bash
cd deployment
docker compose up --build -d
```

## 11. Future Enhancements
- Real-time webhook connectors for HubSpot, Salesforce, and LeadSquared CRMs.
- Automated drift detection on incoming lead distributions with scheduled retraining triggers.
- Multi-touch attribution modeling across email/SMS/counselor call timelines.
