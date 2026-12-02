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

Copy `.env.example` to `.env` if you need to override `DATABASE_URL` or CORS.

```bash
pytest -q
```

## Database

The API **is** connected to a database through SQLAlchemy. Locally that is a SQLite file (`medidash.db`) created on first boot and seeded with the demo catalogue.

- Local / Docker: `sqlite:///medidash.db` (a file on disk — not visible to recruiters)
- Production: set `DATABASE_URL` to a hosted Postgres URL, e.g. Neon / Supabase  
  `postgresql+psycopg://user:pass@host/db`

SQLite will not persist on Vercel serverless. Host this API on Render, Railway, or Fly, then set `CORS_ORIGIN_REGEX` to include your Vercel app and `VITE_API_URL` on the frontend.
