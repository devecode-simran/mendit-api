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

The API **is** connected to a database through SQLAlchemy. Locally that is a SQLite file (`medidash.db`) created on first boot and seeded with the demo catalogue.

- Local / Docker: `sqlite:///medidash.db` (a file on disk — not visible to recruiters)
- Production: set `DATABASE_URL` to a hosted Postgres URL, e.g. Neon / Supabase  
  `postgresql+psycopg://user:pass@host/db`

On **Vercel** the API uses SQLite under `/tmp` and **re-seeds** medicines, users, addresses, orders, payments, prescriptions, and analytics on each cold start. That is enough for the live demo. For durable data, set `DATABASE_URL` to Postgres (Render blueprint in `render.yaml`).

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
