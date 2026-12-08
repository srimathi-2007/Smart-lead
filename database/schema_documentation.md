# SmartLead AI Database Schema Documentation

## Entity-Relationship Overview

```
users (1) ──< leads (N) [assigned_to_id]
leads (1) ─── predictions (1) [lead_id UNIQUE, latest score]
leads (1) ──< prediction_history (N) [audit trail of every scoring event]
leads (1) ──< activity_logs (N) [CRM follow-up & lifecycle events]
model_versions (1) ──< predictions (N)
model_versions (1) ──< prediction_history (N)
users (1) ──< activity_logs (N)
users (1) ──< reports (N)
```

## Tables

1. **users**: Authenticated sales counselors, managers, and administrators (`role`: `admin`, `manager`, `sales_rep`).
2. **leads**: Stores both historical X Education records (`is_historical = true`, `converted` in `{0, 1}`) and live website/CRM prospective student enquiries (`is_historical = false`, `sales_status` tracking).
3. **predictions**: Current active score, probability (`0.0–1.0`), category (`High Potential`, `Medium Potential`, `Low Potential`), recommended action, and top SHAP feature explanations for each lead.
4. **model_versions**: Registry of trained ML models with validation/test metrics (`accuracy`, `precision_score`, `recall_score`, `f1_score`, `roc_auc`, `pr_auc`), training metadata, and active deployment flag.
5. **prediction_history**: Immutable time-series log of every prediction run across model versions and lead updates.
6. **activity_logs**: Sales team follow-ups, status transitions, CSV imports, and model retraining events.
7. **reports**: Metadata and summary payloads for exported CSV and analytics reports.
