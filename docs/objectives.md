# Project Objectives

1. **Leakage-Free Predictive Modeling**: Identify and exclude identifier columns (`Prospect ID`, `Lead Number`), zero-variance columns, and post-outcome sales disposition columns (`Tags`, `Lead Quality`, `Lead Profile`, `Last Notable Activity`, `Asymmetrique *`).
2. **Actionable 0–100 Lead Scoring**: Translate model probabilities into an intuitive 0–100 score and three sales priority bands (`High Potential`, `Medium Potential`, `Low Potential`).
3. **Explainability for Sales Teams**: Expose top positive/negative SHAP drivers per lead so counselors understand *why* a student is prioritized.
4. **End-to-End CRM Workflow**: Support dataset upload when CSV is absent, real-time enquiry scoring, lead CRUD, follow-up activity tracking, CSV/JSON/chart exports, and model retraining.
5. **Production Readiness**: Deliver modular FastAPI backend, React + Tailwind frontend, PostgreSQL schema + Alembic migrations, Docker Compose deployment, and automated backend/frontend tests.
