from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api import (
    routes_auth,
    routes_dashboards,
    routes_datasets,
    routes_health,
    routes_materialized_views,
    routes_pivot,
    routes_query,
)
from app.config import settings
from app.database import init_db


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield


app = FastAPI(
    title=settings.app_name,
    description="Mini Sigma — CSV analytics, SQL query engine, dashboards, pivots, caching, and materialized views",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5175",
        "http://localhost:5173",
        "http://frontend:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(routes_health.router)
app.include_router(routes_auth.router)
app.include_router(routes_datasets.router)
app.include_router(routes_query.router)
app.include_router(routes_dashboards.router)
app.include_router(routes_pivot.router)
app.include_router(routes_materialized_views.router)
