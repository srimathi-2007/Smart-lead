# Machine Learning Methodology

## 1. Dataset & Leakage Prevention
- **Source**: Public X Education Lead Scoring Dataset (`Leads.csv`, 9,240 rows, 37 columns).
- **Target**: `Converted` (`1` = 38.54%, `0` = 61.46%).
- **Excluded Columns**:
  - Identifiers: `Prospect ID`, `Lead Number`
  - Zero-variance constants: `Magazine`, `Receive More Updates About Our Courses`, `Update me on Supply Chain Content`, `Get updates on DM Content`, `I agree to pay the amount through cheque`
  - Post-outcome / target leakage columns: `Tags`, `Lead Quality`, `Lead Profile`, `Last Notable Activity`, `Asymmetrique Activity Index`, `Asymmetrique Profile Index`, `Asymmetrique Activity Score`, `Asymmetrique Profile Score`
- **'Select' Placeholders**: Converted `'Select'` in `Specialization` (1,942), `How did you hear about X Education` (5,043), `Lead Profile` (4,146), and `City` (2,249) into `NaN` prior to imputation.

## 2. Splitting & Reusable Preprocessing Pipeline
- **Stratified Split**: 70% Train (6,468) / 15% Validation (1,386) / 15% Held-Out Test (1,386).
- **Engineered Features**: `avg_time_per_visit`, `pages_x_visits`, `engagement_intensity`, `contactable_flag`, `has_specialization`, `is_working_professional`, `country_india_flag`.
- **Transforms**: Training-only IQR outlier capping (`3.0 * IQR`), median imputation + `RobustScaler` for numerics; `'Missing'` imputation + `RareCategoryGrouper` (`min_freq=0.01`) + `OneHotEncoder(handle_unknown='ignore')` for categoricals (90 total features).

## 3. Model Selection & Observed Results
All 5 algorithms were trained with 5-fold stratified cross-validation and compared on the validation set:
- `gradient_boosting`: Val ROC-AUC = `0.8927`, Val F1 = `0.7698`, Val Accuracy = `0.8261` (Selected)
- `xgboost`: Val ROC-AUC = `0.8920`, Val F1 = `0.7675`, Val Accuracy = `0.8247`
- `random_forest`: Val ROC-AUC = `0.8831`, Val F1 = `0.7500`, Val Accuracy = `0.8095`
- `logistic_regression`: Val ROC-AUC = `0.8808`, Val F1 = `0.7527`, Val Accuracy = `0.8038`
- `decision_tree`: Val ROC-AUC = `0.8675`, Val F1 = `0.7486`, Val Accuracy = `0.7994`

**Held-Out Test Set Performance (`gradient_boosting`)**:
- Accuracy: `0.8196`
- Precision: `0.7669`
- Recall: `0.7640`
- F1 Score: `0.7655`
- ROC-AUC: `0.8876`
- PR-AUC: `0.8259`
