# Child Safety App — Phishing Detection Backend

Research/portfolio project: machine-learning phishing detection with an automated response playbook. This repository holds the ML/backend side; the Android child-safety client lives in the companion `Automated-Phishing-Response-Playbook` repository.

## What's here

- `ml_model_training.ipynb` — notebook used to train and evaluate the phishing-detection models.
- `flask_api/app.py` — Flask API exposing `POST /predict`, loading the trained models (`.pkl` files in `flask_api/`, via joblib) to classify email content.
- `fetch_emails.py` / `process_emails.py` — scripts to fetch and process emails for analysis.
- `playbook/` — automated response playbook, including creating a Jira ticket when a phishing email is detected.

## Notes

- This is a research/portfolio project, not a production system.
- The trained model files (`.pkl`) in `flask_api/` are required by the API at runtime.
- Configure any service credentials via environment variables; never commit secrets to the repository.
