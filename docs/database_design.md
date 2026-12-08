# Database Design

SmartLead AI uses PostgreSQL (with SQLAlchemy ORM and Alembic migrations) structured around seven relational tables:

1. `users`: Role-based user accounts (`admin`, `manager`, `sales_rep`) with bcrypt password hashes.
2. `leads`: Stores historical X Education records (`is_historical = true`) and live simulated CRM enquiries (`is_historical = false`), including `sales_status` and `converted`.
3. `model_versions`: Tracks trained ML artifacts, hyperparameters/metrics JSON, training sample counts, and active deployment flag.
4. `predictions`: One-to-one latest prediction (`conversion_probability`, `lead_score`, `lead_category`, `recommended_action`, `explanation_json`) per lead.
5. `prediction_history`: Audit trail of every scoring event across updates and model retrains.
6. `activity_logs`: Sales follow-up calls, status transitions, dataset uploads, and retraining logs.
7. `reports`: Audit log of exported CSV and analytics reports.

See [schema_documentation.md](file:///C:/Users/ELCOT/.gemini/antigravity/scratch/smartlead-ai/database/schema_documentation.md) and [init.sql](file:///C:/Users/ELCOT/.gemini/antigravity/scratch/smartlead-ai/database/init.sql) for complete DDL.
