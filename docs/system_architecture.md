# System Architecture

```
+-----------------------+       HTTPS / REST        +---------------------------+
|  React + Vite +       | <-----------------------> |  FastAPI Backend          |
|  Tailwind + Recharts  |   JWT Bearer Auth (JSON)  |  (API v1, RBAC, Services) |
+-----------------------+                           +-------------+-------------+
                                                                  |
                         +----------------------------------------+----------------------------------------+
                         |                                                                                 |
                         v                                                                                 v
        +---------------------------------+                                               +---------------------------------+
        | PostgreSQL / SQLAlchemy ORM     |                                               | ML Engine (ml_engine/)          |
        | - users, leads, predictions     |                                               | - Preprocessing Pipeline        |
        | - model_versions, history       |                                               | - Gradient Boosting / XGBoost   |
        | - activity_logs, reports        |                                               | - SHAP & Scoring Engine         |
        +---------------------------------+                                               +---------------------------------+
```

## Architectural Layers
- **Frontend (`frontend/`)**: SPA built with React 18, Vite, Tailwind CSS, Recharts, and Axios.
- **Backend (`backend/`)**: Layered FastAPI architecture (`api/v1/endpoints` -> `services` -> `repositories` -> `database/models`).
- **ML Engine (`ml_engine/`)**: Reusable scikit-learn preprocessing pipeline (`LeadFeatureEngineer`, `RareCategoryGrouper`, `OneHotEncoder`), multi-model trainer, SHAP explainability, and scoring engine.
- **Database (`database/`)**: PostgreSQL schema (`init.sql`), Alembic migrations, and idempotent CSV seeder (`seed_data.py`).
