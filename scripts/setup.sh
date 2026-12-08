#!/usr/bin/env bash
set -e
python -m pip install -r requirements.txt
python scripts/train_model.py
python database/seed_data.py
cd frontend && npm install
echo "SmartLead AI setup complete."
