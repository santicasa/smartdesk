from fastapi import FastAPI

from app.routers import auth, health, tickets

app = FastAPI(title="SmartDesk API", version="0.1.0")

app.include_router(health.router)

app.include_router(auth.router)

app.include_router(tickets.router)