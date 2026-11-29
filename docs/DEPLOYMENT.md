# TaxOS Deployment Guide

## Prerequisites
- Docker Engine >= 24.0 & Docker Compose >= v2.20
- OR Local environment:
  - Node.js >= 20.x, npm >= 10.x
  - Python >= 3.10
  - PostgreSQL >= 15 with pgvector extension (or standard SQLite for lightweight local dev)

---

## 1. Quick Start via Docker Compose

```bash
# 1. Clone or navigate to the repository
cd tax_os

# 2. Copy environment variable template
cp .env.example .env

# 3. Launch entire stack (Postgres, Redis, FastAPI Backend, Next.js Frontend)
docker-compose up --build -d

# 4. Access services
# Frontend: http://localhost:3000
# Backend API: http://localhost:8000
# OpenAPI Docs: http://localhost:8000/docs
```

---

## 2. Local Manual Development Setup

### Backend (FastAPI)
```bash
cd backend

# Create virtual environment
python -m venv venv
# Activate on Windows:
.\venv\Scripts\Activate.ps1
# Activate on Linux/macOS:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Run migrations / database setup
python -m app.db.init_db

# Start FastAPI server with live reload
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

### Frontend (Next.js)
```bash
cd frontend

# Install npm dependencies
npm install

# Start Next.js development server
npm run dev

# Open browser at http://localhost:3000
```

---

## 3. Environment Variables Overview

| Variable | Description | Default |
|---|---|---|
| `DATABASE_URL` | PostgreSQL or SQLite connection string | `sqlite:///./tax_os.db` |
| `SECRET_KEY` | JWT signing secret key | Generated random 64-char string |
| `ALGORITHM` | JWT token algorithm | `HS256` |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | Token validity duration | `1440` (24h) |
| `AI_PROVIDER` | AI provider (`local`, `gemini`, `openai`) | `local` |
| `GEMINI_API_KEY` | Google Gemini API key (optional) | `""` |
| `STORAGE_BACKEND` | Storage backend (`local`, `s3`) | `local` |
| `UPLOAD_DIR` | Local storage directory for tax files | `./uploads` |
