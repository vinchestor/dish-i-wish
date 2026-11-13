
from fastapi import FastAPI

app = FastAPI(
    title="Dish-I-Wish API",
    description="API исследовательской платформы Dish-I-Wish",
    version="1.0.0",
)


@app.get("/")
def root():
    return {"message": "Dish-I-Wish API is running"}


@app.get("/api/v1/health")
def health_check():
    return {"status": "ok"}
