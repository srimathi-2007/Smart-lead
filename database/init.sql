-- SmartLead AI - PostgreSQL Initial Schema
CREATE TABLE IF NOT EXISTS users (
    id SERIAL PRIMARY KEY,
    full_name VARCHAR(120) NOT NULL,
    email VARCHAR(255) NOT NULL UNIQUE,
    hashed_password VARCHAR(255) NOT NULL,
    role VARCHAR(32) NOT NULL DEFAULT 'sales_rep',
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS leads (
    id SERIAL PRIMARY KEY,
    prospect_id VARCHAR(64) NOT NULL UNIQUE,
    lead_number INTEGER NOT NULL UNIQUE,
    full_name VARCHAR(150),
    email VARCHAR(255),
    phone VARCHAR(40),
    lead_origin VARCHAR(100) NOT NULL DEFAULT 'Landing Page Submission',
    lead_source VARCHAR(100) NOT NULL DEFAULT 'Direct Traffic',
    do_not_email VARCHAR(10) NOT NULL DEFAULT 'No',
    do_not_call VARCHAR(10) NOT NULL DEFAULT 'No',
    total_visits DOUBLE PRECISION NOT NULL DEFAULT 0.0,
    total_time_spent_on_website INTEGER NOT NULL DEFAULT 0,
    page_views_per_visit DOUBLE PRECISION NOT NULL DEFAULT 0.0,
    last_activity VARCHAR(120),
    country VARCHAR(100),
    specialization VARCHAR(120),
    how_did_you_hear VARCHAR(120),
    current_occupation VARCHAR(120),
    what_matters_most VARCHAR(150),
    city VARCHAR(100),
    free_copy_mastering_interview VARCHAR(10) NOT NULL DEFAULT 'No',
    converted INTEGER,
    is_historical BOOLEAN NOT NULL DEFAULT FALSE,
    sales_status VARCHAR(40) NOT NULL DEFAULT 'New',
    notes TEXT,
    assigned_to_id INTEGER REFERENCES users(id) ON DELETE SET NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS model_versions (
    id SERIAL PRIMARY KEY,
    version VARCHAR(64) NOT NULL UNIQUE,
    algorithm VARCHAR(80) NOT NULL,
    accuracy DOUBLE PRECISION NOT NULL,
    precision_score DOUBLE PRECISION NOT NULL,
    recall_score DOUBLE PRECISION NOT NULL,
    f1_score DOUBLE PRECISION NOT NULL,
    roc_auc DOUBLE PRECISION NOT NULL,
    pr_auc DOUBLE PRECISION NOT NULL,
    training_rows INTEGER NOT NULL,
    feature_count INTEGER NOT NULL,
    metrics_json JSONB,
    artifact_path VARCHAR(255) NOT NULL,
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    trained_by_id INTEGER REFERENCES users(id) ON DELETE SET NULL,
    trained_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS predictions (
    id SERIAL PRIMARY KEY,
    lead_id INTEGER NOT NULL UNIQUE REFERENCES leads(id) ON DELETE CASCADE,
    model_version_id INTEGER REFERENCES model_versions(id) ON DELETE SET NULL,
    conversion_probability DOUBLE PRECISION NOT NULL,
    lead_score INTEGER NOT NULL,
    lead_category VARCHAR(32) NOT NULL,
    recommended_action VARCHAR(255),
    explanation_json JSONB,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS prediction_history (
    id SERIAL PRIMARY KEY,
    lead_id INTEGER NOT NULL REFERENCES leads(id) ON DELETE CASCADE,
    model_version_id INTEGER REFERENCES model_versions(id) ON DELETE SET NULL,
    conversion_probability DOUBLE PRECISION NOT NULL,
    lead_score INTEGER NOT NULL,
    lead_category VARCHAR(32) NOT NULL,
    trigger_source VARCHAR(40) NOT NULL DEFAULT 'manual_form',
    triggered_by_id INTEGER REFERENCES users(id) ON DELETE SET NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS activity_logs (
    id SERIAL PRIMARY KEY,
    lead_id INTEGER REFERENCES leads(id) ON DELETE CASCADE,
    user_id INTEGER REFERENCES users(id) ON DELETE SET NULL,
    action_type VARCHAR(64) NOT NULL,
    description TEXT NOT NULL,
    metadata_json JSONB,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS reports (
    id SERIAL PRIMARY KEY,
    report_name VARCHAR(150) NOT NULL,
    report_type VARCHAR(50) NOT NULL,
    file_path VARCHAR(255),
    row_count INTEGER NOT NULL DEFAULT 0,
    summary_json JSONB,
    generated_by_id INTEGER REFERENCES users(id) ON DELETE SET NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_leads_converted ON leads(converted);
CREATE INDEX IF NOT EXISTS idx_leads_is_historical ON leads(is_historical);
CREATE INDEX IF NOT EXISTS idx_predictions_score ON predictions(lead_score);
CREATE INDEX IF NOT EXISTS idx_predictions_category ON predictions(lead_category);
CREATE INDEX IF NOT EXISTS idx_prediction_history_lead_id ON prediction_history(lead_id);
CREATE INDEX IF NOT EXISTS idx_activity_logs_lead_id ON activity_logs(lead_id);
