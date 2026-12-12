# Deployment

Everything runs on Vercel, as two projects in the same Vercel account:

| Vercel project | Folder | What it is | Live URL |
|---|---|---|---|
| `encore-api` | `backend/` | FastAPI as a Python serverless function | https://encore-api-xi.vercel.app |
| `encore` | `frontend/` | Vite build served as a static site | https://encore-olive-omega.vercel.app |

The database is PostgreSQL on Neon, added from the Vercel Marketplace and connected to `encore-api`. Vercel functions cannot keep a SQLite file between requests, which is why production uses Postgres while local development uses SQLite.

No secret is stored in this repository. Every secret lives in the Vercel project settings.

## How the backend runs on Vercel

- `backend/api/index.py` creates the FastAPI app.
- `backend/vercel.json` rewrites every path to that function, so `/api/events`, `/docs` and the rest all reach FastAPI.
- `backend/requirements.txt` lists the runtime dependencies for Vercel. It is generated from `uv.lock`, and CI fails if the two drift apart. Regenerate it after changing dependencies:

  ```bash
  cd backend
  uv export --no-dev --no-hashes --no-emit-project --no-header --no-annotate --format requirements-txt -o requirements.txt
  ```

- `backend/.vercelignore` keeps tests, the virtual environment, local databases and `.env` files out of the upload.

## Environment variables

`encore-api` (backend):

| Variable | Set by | Purpose |
|---|---|---|
| `DATABASE_URL` | Neon integration | Pooled Postgres URL used by the app |
| `DATABASE_URL_UNPOOLED` | Neon integration | Direct Postgres URL, used for migrations |
| `JWT_SECRET` | you, as a sensitive variable | Signs login tokens. Generate with `openssl rand -hex 32` |
| `CORS_ORIGINS` | you | `["https://encore-olive-omega.vercel.app"]` |

`encore` (frontend):

| Variable | Purpose |
|---|---|
| `VITE_API_URL` | `https://encore-api-xi.vercel.app`, read at build time |

## First deployment, step by step

These are the steps used for the live demo. The Vercel CLI runs on Node 20 (`nvm use 20`).

1. Log in: `vercel login`.
2. Backend project:
   ```bash
   cd backend
   vercel project add encore-api
   vercel link --yes --project encore-api
   openssl rand -hex 32 | tr -d '\n' | vercel env add JWT_SECRET production
   ```
3. Database: run `vercel integration add neon` in `backend/` (or in the dashboard: **Storage, Create Database, Neon**) and connect it to `encore-api`. Accepting Neon's terms is a step you do yourself.
4. Create the tables and the demo data from your machine. Sensitive variables are pulled as blanks, so give the scripts any local `JWT_SECRET`; they do not sign tokens.
   ```bash
   vercel env pull /tmp/encore.env --environment=production --yes
   set -a; source /tmp/encore.env; set +a
   export DATABASE_URL="$DATABASE_URL_UNPOOLED" JWT_SECRET=local-only-secret-for-migrations-0123456789
   uv run alembic upgrade head
   uv run python -m scripts.seed_demo
   rm /tmp/encore.env
   ```
5. Deploy the backend: `vercel deploy --prod`. Check `https://<backend>/api/health`.
6. Frontend project:
   ```bash
   cd ../frontend
   vercel project add encore
   vercel link --yes --project encore
   printf 'https://encore-api-xi.vercel.app' | vercel env add VITE_API_URL production
   vercel deploy --prod
   ```
   `frontend/vercel.json` sets the Vite output folder and rewrites every path to `index.html`, so refreshing `/bookings` or `/admin/events` works.
7. Allow the frontend in the backend and redeploy it:
   ```bash
   cd ../backend
   printf '["https://encore-olive-omega.vercel.app"]' | vercel env add CORS_ORIGINS production
   vercel deploy --prod
   ```

## Later deployments

- Backend code change: `cd backend && vercel deploy --prod`.
- New migration: run step 4 again (without the seed if you do not want it), then deploy.
- Frontend change: `cd frontend && vercel deploy --prod`.

To deploy automatically on every push instead, connect the GitHub repository to both projects in the Vercel dashboard (**Settings, Git**), with Root Directory `backend` and `frontend` respectively.

## Private admin instead of the public demo admin

The live demo uses the public test accounts on purpose, so reviewers can try the admin side. For a real deployment, skip `scripts.seed_demo` and run `scripts.seed_admin` with your own `ADMIN_EMAIL` and `ADMIN_PASSWORD` instead.

## Other hosts

`backend/Dockerfile` builds a container that runs migrations, seeds the admin from `ADMIN_EMAIL` and `ADMIN_PASSWORD`, and starts uvicorn. CI builds it and checks `/api/health`, so it works on any container host if Vercel is ever replaced.
