from fastapi import FastAPI

from . import addresses, admin, analytics, auth, health, medicines, orders, prescriptions


def register_routers(app: FastAPI) -> None:
    app.include_router(health.router)
    app.include_router(auth.router)
    app.include_router(medicines.router)
    app.include_router(orders.router)
    app.include_router(prescriptions.router)
    app.include_router(addresses.router)
    app.include_router(analytics.router)
    app.include_router(admin.router)
