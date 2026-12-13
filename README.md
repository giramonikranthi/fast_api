# FastAPI Authentication

A full-stack authentication app with a React frontend, FastAPI backend, and PostgreSQL storage. When configured, new registrations are written to both the local Docker database and Neon.

## Features

- User registration and login
- JWT-based authentication
- Password hashing
- FastAPI interactive API docs
- Local PostgreSQL with Docker Compose
- Optional dual writes to Neon

## Tech stack

- **Frontend:** React, Vite
- **Backend:** Python, FastAPI
- **Database:** PostgreSQL, Psycopg
- **Authentication:** JWT, bcrypt
- **Hosted database:** Neon

## Run locally

### 1. Configure environment

Create a root `.env` file. Keep it private and do not commit it.

```env
# Neon connection string; Compose uses this as the Neon destination.
DATABASE_URL=postgresql://USER:PASSWORD@YOUR-NEON-HOST/DATABASE?sslmode=require

# Optional: set this to a Neon connection string to override DATABASE_URL.
# NEON_DATABASE_URL=postgresql://USER:PASSWORD@YOUR-NEON-HOST/DATABASE?sslmode=require

FRONTEND_URL=http://localhost:5173,http://127.0.0.1:5173
VITE_API_BASE_URL=http://localhost:8000


docker compose up --build

npm.cmd --prefix .\frontend run dev

uvicorn main:app --app-dir backend --reload --port 8000

uvicorn main:app --app-dir backend --reload
