# Installation & Execution Guide

## Option 1: Local Development (Python + Node.js)

1. **Clone & configure environment**:
   ```bash
   cp .env.example .env
   ```
2. **Install Python dependencies**:
   ```bash
   python -m pip install -r requirements.txt
   ```
3. **Place dataset**:
   Ensure `ml_engine/data/raw/Leads.csv` exists (or upload it via the UI once running).
4. **Train ML models & seed database**:
   ```bash
   python scripts/train_model.py
   python database/seed_data.py
   ```
5. **Install & start frontend**:
   ```bash
   cd frontend
   npm install
   npm run dev
   ```
6. **Start backend**:
   ```bash
   uvicorn backend.app.main:app --host 0.0.0.0 --port 8000 --reload
   ```

## Option 2: Docker Compose (PostgreSQL + FastAPI + Nginx React)
```bash
cd deployment
docker compose up --build -d
```
Access the application at `http://localhost` and FastAPI docs at `http://localhost:8000/docs`.
