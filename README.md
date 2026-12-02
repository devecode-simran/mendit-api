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
