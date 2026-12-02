
from fastapi import FastAPI
from sqlalchemy import text
from pathlib import Path
from app.api.catalogs import router as catalogs_router


from fastapi.staticfiles import StaticFiles
from app.db.session import engine

app = FastAPI(
    title="Dish-I-Wish API",
    description="API исследовательской платформы Dish-I-Wish",
    version="1.0.0",
)

STATIC_DIR = Path(__file__).resolve().parents[1] / "static"
app.include_router(catalogs_router)
app.mount(
    "/static",
    StaticFiles(directory=STATIC_DIR),
    name="static",
)

@app.get("/")
def root():
    return {"message": "Dish-I-Wish API is running"}


@app.get("/api/v1/health")
def health_check():
    return {"status": "ok"}


@app.get("/api/v1/db-health")
def database_health_check():
    with engine.connect() as connection:
        connection.execute(text("SELECT 1"))

    return {"database": "connected"}
