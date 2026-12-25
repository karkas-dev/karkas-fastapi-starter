<div align="center">
  <img src="assets/cover.svg" alt="Karkas FastAPI Starter" width="100%" />
</div>

<p align="center">
  <img src="https://img.shields.io/badge/FastAPI-REST_API-009688?style=for-the-badge&logo=fastapi&logoColor=white" alt="FastAPI" />
  <img src="https://img.shields.io/badge/Auth-JWT_+_PBKDF2-FF7A2F?style=for-the-badge" alt="JWT Auth" />
  <img src="https://img.shields.io/badge/Docker-Ready-2496ED?style=for-the-badge&logo=docker&logoColor=white" alt="Docker" />
</p>

## Production-ready шаблон backend-сервиса

Слоистый REST API на **Python + FastAPI + SQLite + Docker** с аутентификацией (HS256 JWT + salted PBKDF2), защищённым CRUD, request-ID middleware, замером латентности и Swagger UI (`/docs`).

### Эндпоинты
- `GET /health` — проверка состояния сервиса
- `POST /auth/register` · `POST /auth/login` — регистрация и получение Bearer JWT
- `GET /items` · `POST /items` · `DELETE /items/{id}` — защищённый CRUD владельца

### Запуск
```bash
docker compose up --build
# или локально:
pip install -r requirements.txt
uvicorn main:app --reload
```

---
<div align="center">
  <img src="assets/preview.webp" alt="Backend API visual" width="72%" />
  <br />
  <sub>Сделано в <a href="https://karkas-dev.github.io"><b>Karkas</b></a> · <a href="https://t.me/ne_dosyp">@ne_dosyp</a></sub>
</div>
