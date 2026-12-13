# FastAPI + React authentication app

For a beginner-friendly deployment walkthrough, see
[DEPLOYMENT-GUIDE.md](./DEPLOYMENT-GUIDE.md).
For this repository's Neon connection and local database details, see
[NEON-SETUP.md](./NEON-SETUP.md).

## Local development

Keep local configuration in the repository-root `.env` file. It is git-ignored;
never commit secrets. For the Docker test database and local frontend, set:
 
```dotenv
DATABASE_URL=postgresql://fastapi:local-dev-password@localhost:5433/fastapi_auth
NEON_DATABASE_URL=your-Neon-connection-string
VITE_API_BASE_URL=http://localhost:8000
```

The API writes new registrations to both the local Docker database and Neon.
Set `NEON_DATABASE_URL` in the root `.env` to the Neon connection string; keep
it secret and use Neon's pooled URL with SSL for application traffic.

The app supplies local defaults for `FRONTEND_URL` and `JWT_SECRET` if they are
not set. The Docker database is published on port `5433` to avoid conflicts
with a PostgreSQL server already using `5432`.

### Run the full app locally

Open three PowerShell terminals in VS Code. Run every command below from the
repository root; no folder changes are needed.

1. **Start the test database**:

   ```powershell
   docker compose up -d db
   docker compose ps
   ```

   Wait until the `db` service is healthy.

2. **Install and run the backend** from VS Code's integrated PowerShell terminal:

   ```powershell
   # First time only
   python -m venv .venv
   .\.venv\Scripts\python.exe -m pip install -r backend\requirements.txt

   # Start the backend
   cd backend
   .\.venv\Scripts\python.exe -m uvicorn main:app --app-dir backend --reload
   ```

3. **Install and run the frontend**:

   ```powershell
   npm.cmd --prefix .\frontend install
   npm.cmd --prefix .\frontend run dev
   ```

4. Open `http://localhost:5173`, register a test account, and confirm the
   dashboard shows the API as connected. The API docs and health endpoint are
   available at `http://localhost:8000/docs` and `http://localhost:8000/health`.

To run the backend and database in Docker instead of running Uvicorn locally,
use `docker compose up --build`; run the frontend using step 3. Compose connects
the API to PostgreSQL using `db:5432`. Run `docker compose down` to stop the
containers while preserving the test database volume.

## Free-tier deployment for testing

This repository is designed for:
- GitHub: source repository
- Cloudflare Pages: React static frontend, connected to GitHub
- Render: FastAPI Docker web service
- Neon: managed PostgreSQL

Free tiers and quotas change. Render free web services can spin down after 15 minutes idle and take about a minute to wake. Render free Postgres is not suitable for durable data because free databases expire after 30 days; use a separate managed database such as Neon and review its current quotas.

### 1. Create Neon database
Create a PostgreSQL project in Neon, copy its pooled connection string, and use it as `DATABASE_URL` in Render. Ensure SSL is required (`sslmode=require`).

### 2. Deploy backend to Render
- Push this repository to GitHub.
- In Render, create a new Blueprint and select the repository.
- Render reads `render.yaml`.
- Set `DATABASE_URL` to the Neon connection string.
- Set `FRONTEND_URL` temporarily to the Cloudflare Pages URL after creating the frontend.
- Deploy and copy the API URL, e.g. `https://your-api.onrender.com`.

### 3. Deploy frontend to Cloudflare Pages
- Create a Pages project and connect the same GitHub repository.
- Root directory: `frontend`
- Build command: `npm install && npm run build`
- Build output directory: `dist`
- Environment variable: `VITE_API_BASE_URL=https://your-api.onrender.com`
- Deploy.

### 4. Finalize CORS
Set Render `FRONTEND_URL` to the exact deployed Cloudflare Pages origin (no trailing slash), then redeploy the backend.

### 5. Test
- Open the frontend URL.
- Register a test account.
- Log in.
- Confirm the dashboard loads and API status says Connected.
- Confirm `/docs` and `/health` on the API host.

## Git workflow
```bash
git add .
git commit -m "Build React frontend and deployment configuration"
git push origin main
```
Cloudflare Pages and Render can automatically redeploy when the connected branch changes.

## Important production hardening before real users
- The supplied `/api/auth/users` endpoint is intentionally not mounted in this package until proper admin-role authorization is implemented.
- Add login/register rate limiting, security headers, monitoring, database backups, and expanded automated tests.
- Restrict CORS to the exact frontend origin.
- Keep all secrets in Render environment variables, never in Git.
- Use a paid always-on API/database plan for production workloads; free tiers are for testing and have availability/usage limits.
- The current backend's token expiry is 60 minutes.
