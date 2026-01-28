from __future__ import annotations

import sqlite3
from pathlib import Path
from typing import Any, Dict, Optional

from flask import Flask, jsonify, request


DB_PATH = Path("test.db")


def get_db_connection() -> sqlite3.Connection:
    """
    Создаёт новое соединение с БД.

    Каждое обращение к БД использует отдельное соединение, что
    упрощает работу в многопоточной среде и не держит глобальный коннект.
    """

    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    """Инициализирует таблицу пользователей, если её ещё нет."""

    with get_db_connection() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS users (
                id   INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL
            )
            """
        )
        conn.commit()


app = Flask(__name__)
# Инициализируем БД сразу при импорте модуля, чтобы не зависеть от before_first_request.
init_db()


@app.post("/users")
def create_user():
    """
    Создаёт пользователя.

    Ожидает JSON `{ "name": "<string>" }`.
    Возвращает JSON с созданным пользователем и HTTP 201.
    """

    payload: Optional[Dict[str, Any]] = request.get_json(silent=True)
    if not isinstance(payload, dict):
        return jsonify({"error": "invalid_json"}), 400

    name = (payload.get("name") or "").strip()
    if not name:
        return jsonify({"error": "name_required"}), 400

    with get_db_connection() as conn:
        cur = conn.cursor()
        # Параметризованный запрос защищает от SQL-инъекций
        cur.execute("INSERT INTO users (name) VALUES (?)", (name,))
        conn.commit()
        user_id = int(cur.lastrowid)

    return jsonify({"id": user_id, "name": name}), 201


@app.get("/users/<int:user_id>")
def get_user(user_id: int):
    """
    Возвращает пользователя по id.

    При успехе: JSON с пользователем и HTTP 200.
    Если пользователь не найден: JSON с ошибкой и HTTP 404.
    """

    with get_db_connection() as conn:
        cur = conn.cursor()
        # Также используем параметризованный запрос
        cur.execute("SELECT id, name FROM users WHERE id = ?", (user_id,))
        row = cur.fetchone()

    if row is None:
        return jsonify({"error": "not_found"}), 404

    return jsonify({"id": row["id"], "name": row["name"]}), 200


if __name__ == "__main__":
    # Запуск для локальной отладки
    app.run(debug=True)

