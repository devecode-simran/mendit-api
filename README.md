# Mendit API (MediDash backend)

FastAPI service for the MediDash quick-commerce pharmacy demo: catalogue, cart-backed orders, prescriptions, and tracking.

This is a **portfolio demonstration**. It does not verify prescriptions, process payments, or provide medical advice.

Companion UI: [devecode-simran/mendit](https://github.com/devecode-simran/mendit)

## Run

Requires Python 3.12+.

```bash
python -m pip install -r requirements.txt
python -m uvicorn main:app --reload --port 8010
```

- API: http://127.0.0.1:8010
- OpenAPI: http://127.0.0.1:8010/docs

Demo users (seeded): `aditi.sharma@email.com` / `demo1234` and `ops@medidash.demo` / `demo1234`.

Copy `.env.example` to `.env` if you need to override `DATABASE_URL` or CORS.

```bash
pytest -q
```

## Database

**Production uses [Neon](https://neon.tech) serverless Postgres** (free tier: 0.5 GB, scale-to-zero). Locally the API still uses SQLite so `pytest` and `uvicorn` work offline.

On first boot SQLAlchemy creates and seeds:

`users` · `addresses` · `medicines` · `categories` · `prescriptions` · `orders` · `order_items` · `payments` · `analytics_events` · `counters`

### Neon (recommended for vercel.app)

1. Open [console.neon.tech](https://console.neon.tech) → **New project** → name `mendit`
2. Copy the **pooled** connection string
3. On the **mendit-api** Vercel project: Settings → Environment Variables → `DATABASE_URL` = that string
4. Redeploy `mendit-api`, then the frontend

The API rewrites Neon URLs to `postgresql+psycopg://…-pooler…?sslmode=require` automatically.

Locally you can point at the same DB:

```bash
# backend/.env (gitignored)
DATABASE_URL=postgresql://USER:PASSWORD@ep-xxxx-pooler.REGION.aws.neon.tech/neondb?sslmode=require
```

Without `DATABASE_URL` on Vercel, the function falls back to `/tmp` SQLite (data resets on cold start).

### Render

1. New → Blueprint → this repo (`mendit-api`)
2. Render creates **mendit-api** + **mendit-db** (Postgres)
3. Copy the service URL into the frontend `VITE_API_URL`

Schema: `users`, `orders`, `order_items`, `prescriptions`, `analytics_events`, catalogue tables. JWT auth on checkout; PM events land in `analytics_events`.

## API

| Method | Path | Auth |
| --- | --- | --- |
| GET | `/api/health` | — |
| GET | `/api/medicines` | — |
| POST | `/api/auth/login` | — |
| POST | `/api/auth/register` | — |
| GET | `/api/auth/me` | Bearer |
| POST | `/api/orders` | Bearer |
| GET | `/api/orders` | Bearer (admin sees all) |
| GET | `/api/admin/stats` | admin |
| POST | `/api/analytics/events` | optional |
| GET | `/api/analytics/metrics` | admin |

OpenAPI lives at `/docs`.
