# Beginner deployment guide

This guide deploys the React frontend to Cloudflare Pages, the FastAPI backend
to Render, and PostgreSQL to Neon. The browser talks to the API on Render; the
API connects to the database on Neon.

Platform dashboards change over time, so some button names may differ slightly.

## What you need

- Accounts on GitHub, Neon, Render, and Cloudflare.
- This project pushed to a GitHub repository.
- A web browser and access to each service's dashboard.

You do not need to install Docker or PostgreSQL to deploy this hosted setup.
The local Docker database is only for local testing.

## 1. Prepare and push the project to GitHub

1. In GitHub, create a **new empty repository**. Do not initialize it with a
   README, license, or `.gitignore` because this project already has files.
2. Open a terminal in the project root.
3. If this folder is not already a Git repository, initialize it:

   ```powershell
   git init
   git branch -M main
   ```

4. Confirm your local `.env` is ignored before staging files:

   ```powershell
   git check-ignore .env
   git status --short
   ```

   The first command should show `.env` as ignored. Never push `.env`, database
   URLs, passwords, or JWT secrets.

5. Connect the empty GitHub repository and push the project. Replace the URL
   with your repository's URL:

   ```powershell
   git add .
   git commit -m "Prepare app for deployment"
   git remote add origin https://github.com/YOUR-USERNAME/YOUR-REPOSITORY.git
   git push -u origin main
   ```

   If `origin` is already configured, skip the `git remote add` command.

## 2. Create the production database on Neon

1. Sign in to Neon and create a PostgreSQL project.
2. Choose a region near the Render service you will create.
3. Open the project's connection details and copy its connection string. Use
   the pooled connection string if Neon offers that option.
4. Check that the URL includes `sslmode=require`. It will look similar to:

   ```text
   postgresql://USER:PASSWORD@YOUR-NEON-HOST/DATABASE?sslmode=require
   ```

   This is only an example. Use the complete URL Neon gives you. If your
   password contains URL-reserved characters (such as `@`, `/`, or `#`), they
   must be URL-encoded in the connection string.
5. Keep the connection string private. You will enter it in Render, not in
   GitHub or the frontend.

## 3. Create the frontend project on Cloudflare Pages

Create the frontend first so you know its public URL when setting up backend
CORS.

1. In Cloudflare, open **Workers & Pages** and create a **Pages** project.
2. Connect the GitHub account and select this repository.
3. Configure the build:

   | Setting | Value |
   | --- | --- |
   | Production branch | `main` |
   | Root directory | `frontend` |
   | Build command | `npm install && npm run build` |
   | Build output directory | `dist` |

4. If the dashboard asks for `VITE_API_BASE_URL` now, you can leave it unset
   for this first build. The initial site will build, but it will not connect
   to the production API until you set the variable in step 5.
5. Deploy the site and copy its public origin, for example:

   ```text
   https://your-project.pages.dev
   ```

   Use the origin only: no page path and no trailing slash.

## 4. Deploy the backend to Render

The root [render.yaml](./render.yaml) describes the Render service. It uses
[backend/Dockerfile](./backend/Dockerfile), generates `JWT_SECRET`, and asks
you to provide `DATABASE_URL` and `FRONTEND_URL`.

1. In Render, choose **New** → **Blueprint** (or the equivalent Blueprint
   deployment option).
2. Connect GitHub and select this repository.
3. Review the service settings loaded from `render.yaml`.
4. Set the environment variables:

   | Variable | Value |
   | --- | --- |
   | `DATABASE_URL` | The complete Neon connection string from step 2 |
   | `FRONTEND_URL` | The Cloudflare Pages origin from step 3 |
   | `JWT_SECRET` | Let Render generate it as configured in `render.yaml` |

   Do not put these secrets in the repository. `VITE_API_BASE_URL` is not a
   secret; it is a public API address used by the browser.
5. Create/deploy the service and wait until Render reports it as **Live**.
6. Copy the service URL from Render, for example:

   ```text
   https://your-api.onrender.com
   ```

   Do not add a trailing slash.

If deployment fails, open the service's **Logs** in Render. A database
connection error usually means the Neon URL, password encoding, or SSL
parameter needs checking.

## 5. Point Cloudflare Pages at the API

Vite inserts `VITE_API_BASE_URL` into the frontend during the build, so changing
the variable requires a new frontend deployment.

1. In Cloudflare Pages, open your project settings and find its environment
   variables for **Production**.
2. Add or update:

   ```text
   VITE_API_BASE_URL=https://your-api.onrender.com
   ```

   Use the Render URL from step 4, with no trailing slash.
3. Save the setting and trigger a new deployment (or push a new commit).
4. Wait for the deployment to finish, then open the Pages URL.

If you use Cloudflare Preview deployments, configure their variable separately
if you want previews to call the same API.

## 6. Test the complete app

1. Open the Cloudflare Pages URL.
2. Register a test account.
3. Sign in with that account.
4. Confirm the dashboard loads and reports the API as connected.
5. Open these API URLs:
   - `https://your-api.onrender.com/docs` — interactive API documentation.
   - `https://your-api.onrender.com/health` — API health response.

The health endpoint confirms the API is responding; it does not independently
run a database query. Successful registration and login are the end-to-end
checks that exercise the database.

## How updates deploy

After you change code, commit and push it to the connected GitHub branch:

```powershell
git add .
git commit -m "Describe your change"
git push
```

Cloudflare Pages and Render can then build and deploy the new commit
automatically. Check each service's deployment logs if a build fails.

## Common problems and safety reminders

- **CORS error in the browser:** `FRONTEND_URL` in Render must exactly match
  the Pages origin, such as `https://your-project.pages.dev`. It must not
  include a path or trailing slash. Save the Render variable and redeploy.
- **Frontend calls localhost:** set `VITE_API_BASE_URL` in Cloudflare to the
  Render API URL and rebuild the frontend.
- **Database host or SSL error:** use the full Neon connection string, ensure
  `sslmode=require`, and URL-encode reserved characters in credentials.
- **Never expose secrets:** do not commit `.env`, paste credentials into source
  code, or add database/JWT secrets to Cloudflare frontend variables.
- **Before real users:** add rate limiting, monitoring, backups, and other
  production protections described in [README-DEPLOY.md](./README-DEPLOY.md).
- Review current platform plans, quotas, and database retention policies;
  free-tier limits can change.
