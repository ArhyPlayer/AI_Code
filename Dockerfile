## Многостадийный Dockerfile для Python- и Go-версий API

### Этап сборки Go-сервера
FROM golang:1.21 AS go-builder

WORKDIR /build

# Копируем исходники Go-сервера
COPY go_server/ ./go_server/

WORKDIR /build/go_server

# Загружаем зависимости и собираем бинарник
RUN go mod tidy && \
    go build -o /go/bin/go_server .

### Финальный образ с Python и готовым Go-бинарником
FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

# Системные зависимости для SQLite уже есть в базовом образе,
# поэтому достаточно поставить Python-зависимости проекта.
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Копируем исходники проекта
COPY api.py utils.py openapi.yaml ./
COPY go_server/README.md ./go_server/README.md

# Копируем собранный Go-сервер из предыдущего этапа
COPY --from=go-builder /go/bin/go_server /usr/local/bin/go_server

# Порт 5000 — Python/Flask, 8080 — Go-сервер
EXPOSE 5000 8080

# Стартовый скрипт поднимает оба сервера
CMD ["sh", "-c", "go_server & FLASK_APP=api:app flask run --host=0.0.0.0 --port=5000"]

