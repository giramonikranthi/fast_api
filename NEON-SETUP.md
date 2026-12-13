# Neon setup for this app

This project uses Neon as its hosted PostgreSQL database. The FastAPI backend
connects to it with the existing `psycopg` driver and the `NEON_DATABASE_URL`
environment variable. When running with Docker Compose, new registrations are
written to both the local Docker database (`DATABASE_URL`) and Neon. The React
frontend does not connect to Neon directly.

## Neon project linked to this repository

This repository is linked to the existing Neon project
[divine-brook-95968675](https://console.neon.tech/app/projects/divine-brook-95968675/).
The Neon CLI setup also added:

- `neon.ts` — Neon branch configuration.
- `.neon` — local link metadata; this file is git-ignored.
- `@neon/config` and `@neon/env` — Neon configuration packages.
- Neon environment values in the root `.env`; `.env` is git-ignored.

Do not copy `.env` into GitHub, share it, or add its values to frontend code.
It contains connection credentials.

## Run the app using Neon

1. Keep the Neon connection string in the ignored root `.env`, never in source
   files. With Docker Compose, the API uses Docker Postgres as `DATABASE_URL`
   and uses `NEON_DATABASE_URL` if set, otherwise the root `.env`'s
   `DATABASE_URL`, for Neon. If running Uvicorn directly and you want dual
   writes, set `DATABASE_URL` to the reachable local Docker URL (`localhost:5433`)
   and `NEON_DATABASE_URL` to Neon.
2. From the project root, start the FastAPI backend as described in
   [README-DEPLOY.md](./README-DEPLOY.md).
3. When both database URLs are configured, the backend creates the `users`
   table in each database and writes new registrations to both.
4. Start the frontend. Set `VITE_API_BASE_URL` to the backend URL; this is the
   API URL, not a Neon URL.
5. Register a test account and sign in to confirm the API can read and write
   to the database.

If you switch Neon branches with the CLI, Neon may update the branch
connection variables in `.env`. Restart the backend after switching branches.
Use a development branch for test data rather than writing test accounts to a
production branch.

## Local Docker database versus Neon

This repository also has a PostgreSQL container for local testing. It is
separate from Neon:

- Backend running directly on Windows uses `DATABASE_URL` from the root
  `.env`. Set `NEON_DATABASE_URL` as well to enable dual writes.
- The API running with `docker compose up --build` uses the Compose database
  at `db:5432` and the Neon URL from `NEON_DATABASE_URL` or the root
  `DATABASE_URL`; new registrations are written to both.
- The Compose database is published to Windows on `localhost:5433`.

The hostname `db` works only between Docker Compose containers. When running
Uvicorn directly on Windows, use a reachable address such as
`localhost:5433` for the local Compose database. Keep local test accounts out
of production.

Dual writes use a compensating delete if one database rejects a registration;
two independent PostgreSQL databases cannot share one atomic transaction.

## Deploy with Neon and Render

1. In Render, open the backend web service's **Environment** settings.
2. Set `DATABASE_URL` to the connection string from the linked Neon project.
   Use Neon's pooled connection string for application traffic, and ensure it
   requires SSL (`sslmode=require`).
3. Set `FRONTEND_URL` to the exact Cloudflare Pages origin, with no trailing
   slash. Render generates `JWT_SECRET` from the repository's `render.yaml`;
   keep it secret.
4. Save the settings and redeploy the backend.
5. In Cloudflare Pages, set the production variable
   `VITE_API_BASE_URL` to the Render API origin, with no trailing slash, then
   trigger a new frontend deployment.
6. Test registration and login on the deployed frontend. Check the Render
   logs if database connection fails.

Never put `DATABASE_URL` or `JWT_SECRET` in Cloudflare's frontend variables:
frontend values are delivered to the browser. Do not commit any credentials to
GitHub.

## Troubleshooting

- **Host is `host` or cannot be resolved:** the backend is reading a placeholder
  or incorrect `DATABASE_URL`. Set the actual Neon URL in the root `.env` for
  local use, or in Render's environment settings for deployment.
- **Connection or SSL error:** verify that the URL is copied completely,
  requires SSL, and that reserved characters in the password are URL-encoded.
- **Authentication error:** reset or recopy the database password in Neon,
  update the environment variable where the app runs, and restart/redeploy.
- **Browser CORS error:** set Render's `FRONTEND_URL` to the exact frontend
  origin and redeploy.
- **Frontend calls localhost after deployment:** update
  `VITE_API_BASE_URL` in Cloudflare Pages and rebuild the frontend.

For the full beginner deployment walkthrough, see
[DEPLOYMENT-GUIDE.md](./DEPLOYMENT-GUIDE.md).
