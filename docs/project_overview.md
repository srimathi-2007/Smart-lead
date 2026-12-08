# SmartLead AI — Project Overview

**SmartLead AI** is an enterprise real-time lead scoring and conversion prediction platform built for **X Education**, an online education provider receiving prospective student enquiries across search engines, direct web traffic, live chat, advertisements, and referrals.

## Core Capabilities
- **Authentic Data Processing**: Ingests and validates the 9,240-record, 37-column X Education `Leads.csv` dataset with explicit handling of `'Select'` form defaults and strict target-leakage exclusion.
- **Multi-Model ML Pipeline**: Trains and compares Logistic Regression, Decision Tree, Random Forest, Gradient Boosting, and XGBoost using 5-fold stratified cross-validation and held-out validation/test splits.
- **Lead Scoring Engine**: Produces calibrated conversion probabilities (`0.0–1.0`), 0–100 integer Lead Scores, and priority tiers (`High Potential: 80–100`, `Medium Potential: 50–79`, `Low Potential: 0–49`).
- **Explainable AI (SHAP)**: Provides both global feature impact summaries and per-lead local feature attribution drivers.
- **Full-Stack CRM & Analytics Dashboard**: React + Tailwind CSS (white & teal enterprise theme) connected to FastAPI REST APIs and SQLAlchemy/PostgreSQL persistence.
