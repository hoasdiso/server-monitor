from contextlib import asynccontextmanager
from fastapi import FastAPI, Request
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.responses import HTMLResponse
from sqlalchemy import select, desc

from app.database import engine, Base
from app.models import metric, alert  # noqa: F401 — register ORM models
from app.api import metrics as metrics_router
from app.api import alerts as alerts_router
from app.services.scheduler import start_scheduler, stop_scheduler
from app.config import settings


@asynccontextmanager
async def lifespan(app: FastAPI):
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    start_scheduler(settings.COLLECT_INTERVAL)
    yield
    stop_scheduler()


app = FastAPI(title="服务器监控告警系统", lifespan=lifespan)

app.mount("/static", StaticFiles(directory="app/static"), name="static")
templates = Jinja2Templates(directory="app/templates")

app.include_router(metrics_router.router)
app.include_router(alerts_router.router)


@app.get("/", response_class=HTMLResponse)
async def dashboard(request: Request):
    return templates.TemplateResponse("dashboard.html", {"request": request})


@app.get("/alerts", response_class=HTMLResponse)
async def alerts_page(request: Request):
    from app.database import AsyncSessionLocal
    from app.models.alert import Alert, AlertStatus

    async with AsyncSessionLocal() as db:
        result = await db.execute(
            select(Alert).order_by(desc(Alert.triggered_at)).limit(100)
        )
        alerts = result.scalars().all()

    active_count = sum(1 for a in alerts if a.status == AlertStatus.triggered)
    return templates.TemplateResponse(
        "alerts.html",
        {"request": request, "alerts": alerts, "active_count": active_count},
    )
