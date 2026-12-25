# 🛠 Karkas FastAPI Starter

Чистый и готовый к деплою шаблон backend-сервиса на **Python + FastAPI + Docker**.

## Возможности
- Health-check endpoint (`/health`) с UTC-временем
- CRUD API (`/items`) с Pydantic-валидацией и Swagger UI (`/docs`)
- Готовый `Dockerfile` для запуска в контейнере

## Запуск
```bash
pip install -r requirements.txt
uvicorn main:app --reload
# или через Docker:
docker build -t karkas-api .
docker run -p 8000:8000 karkas-api
```

---
Сделано в **[Karkas](https://karkas-dev.github.io)** · Telegram: [@ne_dosyp](https://t.me/ne_dosyp)
