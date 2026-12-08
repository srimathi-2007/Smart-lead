# SmartLead AI — Final Project Report

## Executive Summary
**SmartLead AI** delivers a complete, production-structured Lead Scoring and Conversion Prediction platform for **X Education** using the real 9,240-record, 37-column X Education `Leads.csv` dataset.

## Key Engineering Highlights
1. **Strict Target-Leakage Prevention**: Excluded identifier columns (`Prospect ID`, `Lead Number`), zero-variance columns, and post-outcome sales disposition columns (`Tags`, `Lead Quality`, `Lead Profile`, `Last Notable Activity`, `Asymmetrique *`). Replaced `'Select'` form defaults cleanly and applied training-only IQR capping and rare-category grouping.
2. **Evaluated ML Performance (Held-Out Test Set, n=1,386)**:
   - Selected Model: `gradient_boosting` (Version `v20261207_073844`)
   - **ROC-AUC**: `0.8876` | **PR-AUC**: `0.8259` | **Accuracy**: `81.96%` | **Precision**: `76.69%` | **Recall**: `76.40%` | **F1**: `0.7655`
3. **Full-Stack Segmentation Across 9,240 Leads**:
   - High Potential (80–100): `1,931` leads
   - Medium Potential (50–79): `1,553` leads
   - Low Potential (0–49): `5,756` leads
   - Historical Conversion Rate: `38.54%`
4. **Enterprise React Dashboard & FastAPI Platform**: White-and-teal responsive UI with JWT authentication, RBAC, real-time SHAP explanations, CRM CRUD & follow-up logging, dataset upload fallback, model retraining registry, and CSV/JSON/PNG report exports.
