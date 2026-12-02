@'
# Dish-I-Wish

Веб-приложение для проведения исследований пищевого поведения.

## Структура проекта

- backend/ — Python, FastAPI
- frontend/ — React, Vite
- docker-compose.yml — окружение приложения

## Запуск

Терминал № 1 — база данных
docker compose up -d
docker compose ps

У контейнера dish_i_wish_db должен быть статус healthy.

Терминал № 2 — backend
.\backend\.venv\Scripts\python.exe -m uvicorn app.main:app --app-dir backend --reload

Терминал № 3 — frontend
cd frontend
npm run dev

React — frontend
http://localhost:5173

FastAPI — проверка сервера
http://127.0.0.1:8000/api/v1/health

PostgreSQL — проверка подключения
http://127.0.0.1:8000/api/v1/db-health

Swagger — документация API
http://127.0.0.1:8000/docs

'@ | Set-Content README.md