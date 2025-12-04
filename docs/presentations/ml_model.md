% ML Loan Estimator — FinanceTools
% Team Demo

# ML Loan Estimator

## Overview

- Predicts the maximum loan amount given applicant features
- Input features: Age, Monthly Income, Credit Score, Tenure (years), Existing Loan Amount, Dependents
- Model is trained offline by `ml/generate_and_train.py` and saved to `ml/outputs/model.joblib`

---

## Key files

- `ml/generate_and_train.py` — synthetic data generation, training pipeline (StandardScaler + RandomForestRegressor), saves joblib
- `bankapp/forms_loan.py` — `LoanEstimateForm`
- `bankapp/views.py` — `tool_loan_estimate` (loads cached model and predicts)

---

## Demo steps

1. Ensure `ml/outputs/model.joblib` exists (run the training script if needed)
2. Visit Loan Estimate page, fill form and submit
3. Observe predicted loan amount or "model not available" message

---

## Notes

- For production: bake model into image or store in S3 and fetch at container startup
- Add input validation and monitoring for model drift
