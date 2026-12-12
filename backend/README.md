# FastAPI backend

The API stores registered users in PostgreSQL. Docker Compose starts both the API and a PostgreSQL container; a named volume keeps the database data when the containers are stopped or rebuilt.

## Run with Docker Desktop

1. Install and start [Docker Desktop](https://www.docker.com/products/docker-desktop/).
2. Open PowerShell in the project root (the directory containing `docker-compose.yml`).
3. Start the API and database:

   ```powershell
   docker compose up --build -d
   ```

4. Open http://localhost:8000/docs to register, log in, and authorize with the returned JWT before calling `/api/auth/me`.

Check container status and logs:

```powershell
docker compose ps
docker compose logs -f api
```

Stop the containers without deleting user data:

```powershell
docker compose down
```

The local development database is available on `localhost:5432` with database `fastapi_auth`, user `fastapi`, and password `local-dev-password`. These credentials are for local development only. Set a strong `JWT_SECRET` in PowerShell before starting Compose when needed:

```powershell
$env:JWT_SECRET = "replace-with-a-long-random-secret"
docker compose up --build -d
```

Users persist in the `postgres_data` Docker volume. To remove the database and all stored users, run `docker compose down -v`.

## Run tests

With the backend Python dependencies installed, run the auth-route tests from the project root:

```powershell
python -m unittest discover -s Test -v
```

These tests mock database access, so they do not require Docker or a running PostgreSQL container.
