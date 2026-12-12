# Deployment

The backend runs on Fly.io as a Docker container with a persistent volume for the SQLite file. The frontend runs on Vercel. GitHub Actions deploys the backend only after CI passes on `main`; Vercel deploys the frontend from its own GitHub integration.

No secret is stored in this repository. Every secret below is set in the host's dashboard or CLI.

## 1. Backend on Fly.io

Install the CLI and log in:

```bash
brew install flyctl
fly auth login
```

Create the app from the `backend` folder. Pick your own app name if `encore-event-booking-api` is taken, and update `app` in `backend/fly.toml` to match.

```bash
cd backend
fly launch --no-deploy --copy-config
```

Create the volume that keeps the SQLite database across deploys and restarts. It must be in the same region as `primary_region` in `fly.toml`.

```bash
fly volumes create booking_data --region lhr --size 1
```

Set the secrets:

| Secret | What it is | Example |
|---|---|---|
| `JWT_SECRET` | Key that signs login tokens. At least 32 random characters. | `openssl rand -hex 32` |
| `CORS_ORIGINS` | JSON list of frontend origins allowed to call the API. | `["https://your-app.vercel.app"]` |
| `ADMIN_EMAIL` | Email of the admin created on every start if missing. | `admin@yourdomain.com` |
| `ADMIN_PASSWORD` | Password for that admin. | a strong password |
| `ADMIN_NAME` | Optional display name for the admin. | `Administrator` |

```bash
fly secrets set JWT_SECRET="$(openssl rand -hex 32)" \
  CORS_ORIGINS='["https://your-app.vercel.app"]' \
  ADMIN_EMAIL="admin@yourdomain.com" \
  ADMIN_PASSWORD="choose-a-strong-password"
```

Deploy once by hand to check everything works:

```bash
fly deploy
curl https://encore-event-booking-api.fly.dev/api/health
```

On every start the container runs `alembic upgrade head`, then `python -m scripts.seed_admin` (only when `ADMIN_EMAIL` and `ADMIN_PASSWORD` are set), then uvicorn.

### Automatic deploys from GitHub

Create a deploy token and save it as a GitHub Actions secret named `FLY_API_TOKEN` (repository Settings, Secrets and variables, Actions):

```bash
fly tokens create deploy -x 999999h
```

From then on, `.github/workflows/deploy.yml` deploys the backend after the CI workflow succeeds on `main`. Without the secret the deploy job is skipped, so CI still passes.

## 2. Frontend on Vercel

1. Import the GitHub repository in Vercel.
2. Set **Root Directory** to `frontend`. Vercel detects Vite and uses `npm run build` with output `dist`.
3. Add the environment variable `VITE_API_URL` with the backend URL, for example `https://encore-event-booking-api.fly.dev`.
4. Deploy. `frontend/vercel.json` rewrites every path to `index.html`, so refreshing `/bookings` or `/admin/events` works.

Then put the Vercel URL into the backend's `CORS_ORIGINS` secret (step 1) if you did not know it yet.

Netlify works too: `frontend/public/_redirects` does the same rewrite there.

## 3. Demo data

Log in with the admin account and create a few events from **Admin, New event**, or register a demo user. Put demo-only credentials in the README so reviewers can log in.
