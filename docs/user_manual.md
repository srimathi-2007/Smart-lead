# SmartLead AI User Manual

1. **Sign In / Register**: Log in via `/login` using a seeded demo account or create a new account at `/register`.
2. **Dataset Check & Upload**: If `Leads.csv` is absent, the Overview page displays an upload prompt. Uploading the 37-column CSV validates the schema, trains all models, and populates the database.
3. **Executive Overview (`/dashboard`)**: Inspect KPIs (Total Leads, High/Medium/Low Potential counts, Historical Conversion Rate, Model ROC-AUC) and interactive Recharts visualizations.
4. **Lead Management (`/leads`)**: Search across IDs, sources, and cities; filter by category (`High Potential`, `Medium Potential`, `Low Potential`), source, or sales status; add, edit, or delete leads with confirmation.
5. **AI Lead Scoring (`/lead-scoring`)**: Simulate a prospective student website enquiry, compute conversion probability and 0–100 score in real time, inspect top SHAP feature drivers, and save to CRM.
6. **Lead Details & Follow-Up (`/leads/:id`)**: Review SHAP drivers and log counselor calls, status updates, and conversion outcomes.
7. **Analytics & Model Management (`/analytics`, `/models`)**: Examine confusion matrix, ROC curve, feature importance, SHAP summary, model version history, and trigger retraining.
8. **Reports & Export (`/reports`)**: Download scored leads CSV, analytics JSON, model metrics JSON, and PNG evaluation figures.
