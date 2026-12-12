# Deployment

Everything runs on Vercel, as two projects in the same Vercel account:

| Vercel project | Folder | What it is | Live URL |
|---|---|---|---|
| `encore-api` | `backend/` | FastAPI as a Python serverless function | https://encore-api-xi.vercel.app |
| `encore` | `frontend/` | Vite build served as a static site | https://encore-olive-omega.vercel.app |

The database is PostgreSQL on Neon, added from the Vercel Marketplace and connected to `encore-api`. Vercel functions cannot keep a SQLite file between requests, which is why production uses Postgres while local development uses SQLite.

No secret is stored in this repository. Secrets live in the Vercel project settings, except the migration database URL, which is a GitHub environment secret. The database choice is explained in [decisions/0001-database.md](decisions/0001-database.md).

## How a change reaches production

Pushing to `main` is the only way to deploy. There is no second path: nobody runs `vercel deploy --prod`, and GitHub Actions does not deploy.

```
push to main
   |
   +--> GitHub Actions (CI)
   |      1. Backend (lint, types, tests) on SQLite
   |         Backend on PostgreSQL
   |         Frontend (lint, tests, build)
   |         Backend Docker image
   |      2. Migrate production database   (alembic upgrade head on Neon)
   |      3. Ready for production          (passes only if 1 and 2 all passed)
   |                                                  |
   +--> Vercel builds encore and encore-api           |
          new version is held back  <-----------------+
          all checks pass --> promoted to the live URLs
          any check fails --> never promoted, old version stays live
```

- **Vercel Deployment Checks** hold each production build until these five GitHub checks pass, in both projects: `Backend (lint, types, tests)`, `Backend on PostgreSQL`, `Frontend (lint, tests, build)`, `Backend Docker image` and `Ready for production`.
- **The names must match.** Vercel finds checks by job name, so renaming a job in `ci.yml` means updating the checks in both projects.
- **Other branches and pull requests** only get preview deployments. They never migrate the production database.

### When CI runs

CI runs on every push to `main` and on every pull request. A push to another branch without a pull request gets a Vercel preview but no CI run. `Migrate production database` and `Ready for production` run only on pushes to `main`.

### How it got here

1. **First live version, by hand.** Commit `3c5f94d` was deployed with the Vercel CLI (`vercel deploy --prod`) before the repository was connected to Vercel. That is no longer how the project is deployed.
2. **Git connection and Deployment Checks.** Vercel then held back failing commits correctly, but it also held back a good one. `2c021fd` passed every job and was never promoted, because Vercel never registered the result of `Migrate production database`. That is the only job that uses a protected GitHub environment, which is the likely cause.
3. **The gate job.** `Ready for production` uses no environment and fails unless every other job succeeded, so requiring it also requires the migration. It replaced the migration check in both Vercel projects, and the next push was promoted.

### Test results

All on 12 December 2026:

| Commit | What it tested | CI | Migration | Vercel |
|---|---|---|---|---|
| `1a285b1`, on a branch ([pull request 1](https://github.com/vgpatel124/Event-Ticket-/pull/1), [run](https://github.com/vgpatel124/Event-Ticket-/actions/runs/48970551080)) | A failing branch | Failed on purpose | Skipped | Previews only, production unchanged |
| `8c5e298`, on `main` ([run](https://github.com/vgpatel124/Event-Ticket-/actions/runs/48970729225)) | A failing commit on `main` | Failed on purpose | Skipped | Held back, production unchanged |
| `2c021fd`, on `main` ([run](https://github.com/vgpatel124/Event-Ticket-/actions/runs/48970992957)) | A good commit, before the gate job | Passed | Passed | **Not promoted**, the problem described above |
| `671b018`, on `main` ([run](https://github.com/vgpatel124/Event-Ticket-/actions/runs/48974368660)) | A good commit, with the gate job | Passed | Passed | Both projects promoted |
| `1ca3590`, on `main` ([run](https://github.com/vgpatel124/Event-Ticket-/actions/runs/48974694822)) | A second good commit | Passed | Passed | Both projects promoted |

The database was already at the latest revision in these runs, so a migration that changes the schema has not gone through the pipeline yet.

## How the backend runs on Vercel

- `backend/api/index.py` creates the FastAPI app.
- `backend/vercel.json` rewrites every path to that function, so `/api/events`, `/docs` and the rest all reach FastAPI.
- `backend/requirements.txt` lists the runtime dependencies for Vercel. It is generated from `uv.lock`, and CI fails if the two drift apart. Regenerate it after changing dependencies:

  ```bash
  cd backend
  uv export --no-dev --no-hashes --no-emit-project --no-header --no-annotate --format requirements-txt -o requirements.txt
  ```

- `backend/.vercelignore` keeps tests, the virtual environment, local databases and `.env` files out of the upload.

## Secrets and environment variables

GitHub, in the `neon-production` environment, which only `main` can use:

| Secret | Purpose |
|---|---|
| `PRODUCTION_DATABASE_URL` | Neon's **direct** URL (no `-pooler` in the host), used only by the migration job |

Vercel, project `encore-api`:

| Variable | Set by | Purpose |
|---|---|---|
| `DATABASE_URL` | Neon integration | Neon's **pooled** URL, used by the app |
| `DATABASE_POOL` | you | `serverless`: leaves connection pooling to Neon |
| `JWT_SECRET` | you, as a sensitive variable | Signs login tokens. Generate with `openssl rand -hex 32` |
| `CORS_ORIGINS` | you | `["https://encore-olive-omega.vercel.app"]` |

Vercel, project `encore`:

| Variable | Purpose |
|---|---|
| `VITE_API_URL` | `https://encore-api-xi.vercel.app`, read at build time |

No Vercel token is stored anywhere. The migration job creates a throwaway `JWT_SECRET` for each run, because the settings class requires one.

## Migration rules

Migrations run **before** the new code goes live, so the old code briefly runs on the new schema. It stays that way if the Vercel build fails or someone rolls back. Every migration must therefore work with the code that is already live:

1. **Add first.** Add new tables, and new columns that are nullable or have a default.
2. **Then use them.** Ship the code that reads and writes the new columns.
3. **Remove last.** Drop or rename old columns only in a later release, when no live code uses them.

This is a review rule. CI checks that migrations match the models, but it does not check backward compatibility.

## Preview deployments

Each branch gets a preview of both apps. For `encore-api`, the Neon integration also creates a separate database branch called `preview/<git-branch>`, copied from production, so previews do not write to live data.

Limits to know about:

- **Previews do not get migrations.** The migration job runs only on `main`. If a branch adds a migration, its preview runs new code on the old schema, and the parts that need the change fail. The migration itself is still tested in CI on a fresh PostgreSQL database.
- **Preview frontends cannot log in.** They call the production API, and its `CORS_ORIGINS` only allows the live site. Use them to check layout.
- **Preview database branches need cleaning up.** Neon deletes a branch when its Vercel deployments are deleted, not when the Git branch is, and Vercel keeps previews for months by default. Neon plans limit branches and active computes, so too many old previews can stop new ones from getting a database.
  - Delete old ones in the Neon console under **Branches** (names starting with `preview/`). Never delete the production branch.
  - Or delete the old preview deployments in Vercel, or shorten the deployment retention period in the project settings.

## When something goes wrong

- **CI passed but Vercel did not promote.** Open the deployment in Vercel and look at its checks. If one still says running although GitHub shows it finished, Vercel missed the result: re-run that job in GitHub Actions, which sends it again. This happened once during testing. Avoid **Force Promote**, because it skips the checks.
- **The migration failed.** The old version stays live. Fix the migration and push again.
- **The new version is broken.** Use **Instant Rollback** in Vercel on both projects if both changed, then fix `main`. This does not undo migrations, which is why they must be backward compatible.

## First-time setup

Only needed to rebuild everything from scratch.

1. In Vercel, create two projects, `encore-api` with Root Directory `backend` and `encore` with Root Directory `frontend`.
2. Add Neon from the Vercel Marketplace and connect it to `encore-api`. In the connection settings, under **Create database branch for deployment**, tick **Preview** only. Do this before connecting Git, or previews share the production database.
3. Set the Vercel variables listed above.
4. In GitHub, create the environment `neon-production`, allow only the `main` branch, and add the secret `PRODUCTION_DATABASE_URL`.
5. In each Vercel project, under **Settings, Build and Deployment, Deployment Checks**, add the five GitHub checks listed above.
6. Give the Vercel GitHub app access to the repository, then connect it to both projects under **Settings, Git**, with `main` as the production branch.
7. Push to `main`. The first run creates the tables and deploys both apps.
8. Optional: add the demo accounts and events once, from your machine. Run this in `backend/`, with `DATABASE_URL` set to the direct Neon URL in your shell and any local `JWT_SECRET`:

   ```bash
   uv run python -m scripts.seed_demo
   ```

## Private admin instead of the public demo admin

The live demo uses the public test accounts on purpose, so reviewers can try the admin side. For a real deployment, skip `scripts.seed_demo` and run `scripts.seed_admin` with your own `ADMIN_EMAIL` and `ADMIN_PASSWORD` instead.

## Other hosts

`backend/Dockerfile` builds a container that runs migrations, seeds the admin from `ADMIN_EMAIL` and `ADMIN_PASSWORD`, and starts uvicorn. CI builds it and checks `/api/health`, so it works on any container host if Vercel is ever replaced.
