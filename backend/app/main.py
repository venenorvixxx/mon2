import asyncio
import logging

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.database import init_db, SessionLocal
from app.models import User
from app.services.auth import get_password_hash
from app.routers import alerts, checks, monitors, auth
from app.services.monitoring import run_all_checks

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="AppMonitor",
    description="API для мониторинга веб-приложений",
    version="1.0.0",
)

# CORS for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(monitors.router)
app.include_router(checks.router)
app.include_router(alerts.router)


def init_default_user():
    """Create default users if they do not exist."""
    db = SessionLocal()
    try:
        # 1. Создаем обычного admin
        user1 = db.query(User).filter(User.username == "admin").first()
        if not user1:
            user1 = User(username="admin", hashed_password=get_password_hash("admin"))
            db.add(user1)
            logger.info("User 'admin' created")

        # 2. Создаем обычного admin2
        user2 = db.query(User).filter(User.username == "admin2").first()
        if not user2:
            user2 = User(username="admin2", hashed_password=get_password_hash("admin2"))
            db.add(user2)
            logger.info("User 'admin2' created")

        # 3. ДОБАВЬТЕ ЭТО: Создаем superadmin с полными правами
        user3 = db.query(User).filter(User.username == "superadmin").first()
        if not user3:
            user3 = User(username="superadmin", hashed_password=get_password_hash("superadmin")) # Пароль: superadmin
            db.add(user3)
            logger.info("Superuser 'superadmin' created (password: superadmin)")
            
        db.commit()
    except Exception as exc:
        logger.error(f"Error creating default users: {exc}")
        db.rollback()
    finally:
        db.close()



@app.on_event("startup")
async def startup():
    init_db()
    init_default_user()
    logger.info("Database initialized")

    # Start background monitoring task
    asyncio.create_task(run_all_checks())
    logger.info(
        "Background monitoring started (interval: %ds)",
        settings.check_interval_seconds,
    )


@app.get("/health")
async def health():
    return {"status": "ok"}


@app.get("/")
async def root():
    return {
        "name": "AppMonitor",
        "version": "1.0.0",
        "docs": "/docs",
        "endpoints": {
            "monitors": "/monitors",
            "checks": "/checks",
            "alerts": "/alerts",
        },
    }
