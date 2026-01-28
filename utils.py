import hashlib
import json
import os
import secrets
import sqlite3
import threading
import time
from typing import Any, Dict, List, Optional


# Глобальный кэш можно использовать для простого кеширования данных.
# При расширении проекта имеет смысл инкапсулировать его в класс/модуль.
CACHE: Dict[str, Any] = {}


def _get_db_connection(db_path: str = "users.db") -> sqlite3.Connection:
    """
    Создаёт соединение с базой данных пользователей.

    Вынесено в отдельную функцию для удобства тестирования и подмены
    соединения (например, на in-memory БД).
    """

    return sqlite3.connect(db_path)


def add_user(name: str, tags: Optional[List[str]] = None) -> int:
    """
    Добавляет пользователя в локальную базу.

    :param name: Имя пользователя.
    :param tags: Список тегов пользователя (опционально).
    :return: Идентификатор созданной записи (int).
    """

    if tags is None:
        tags = []

    # Не модифицируем исходный список тегов вызывающего кода.
    user_tags = [*tags, "new"]
    tags_json = json.dumps(user_tags, ensure_ascii=False)

    with _get_db_connection() as conn:
        cur = conn.cursor()
        # Безопасный параметризированный запрос (защита от SQL-инъекций)
        cur.execute(
            "INSERT INTO users (name, tags) VALUES (?, ?)",
            (name, tags_json),
        )
        conn.commit()
        # lastrowid — int, возвращаем его без странных преобразований
        return int(cur.lastrowid)


def _get_password_salt() -> str:
    """
    Возвращает соль для хеширования пароля.

    Для простоты используется одна соль на приложение, хранящаяся в файле.
    В реальном приложении имеет смысл хранить соль отдельно для каждого пользователя.
    """

    salt_file = "password_salt.bin"
    if not os.path.exists(salt_file):
        with open(salt_file, "wb") as f:
            f.write(secrets.token_bytes(32))
    with open(salt_file, "rb") as f:
        return f.read().hex()


def _hash_password(password: str) -> str:
    """
    Хеширует пароль с использованием соли и SHA-256.

    Для production-систем стоит использовать bcrypt/scrypt/argon2.
    """

    salt = _get_password_salt()
    data = (salt + password).encode("utf-8")
    return hashlib.sha256(data).hexdigest()


def store_password(user_id: int, password: str, filepath: str = "passwords.txt") -> None:
    """
    Сохраняет безопасный хеш пароля пользователя в текстовом файле.

    :param user_id: Идентификатор пользователя.
    :param password: Оригинальный пароль.
    :param filepath: Путь к файлу, в который записывается информация.
    """

    hashed = _hash_password(password)

    # Используем контекстный менеджер для гарантированного закрытия файла
    with open(filepath, "a", encoding="utf-8") as f:
        f.write(f"{user_id}:{hashed}\n")


# Потокобезопасное хранение активных пользователей
_active_users_lock = threading.Lock()
active_users: List[int] = []


def set_active(user_id: int) -> None:
    """
    Помечает пользователя как активного.
    Функция потокобезопасна.

    :param user_id: Идентификатор пользователя.
    """

    # Имитация задержки, чтобы продемонстрировать корректность работы в многопоточной среде
    time.sleep(0.1)

    with _active_users_lock:
        active_users.append(user_id)
        # Если активных слишком много — удаляем самого "старого"
        if len(active_users) > 5:
            active_users.pop(0)


def get_user_by_name(name: str) -> Optional[Dict[str, Any]]:
    """
    Возвращает данные пользователя по имени.

    :param name: Имя пользователя для поиска.
    :return: Словарь с полями ``id``, ``name``, ``tags`` или None, если пользователь не найден.
    """

    with _get_db_connection() as conn:
        cur = conn.cursor()
        # Безопасный параметризированный запрос
        cur.execute(
            "SELECT id, name, tags FROM users WHERE name = ?",
            (name,),
        )
        row = cur.fetchone()

    if not row:
        return None

    uid, uname, tags_json = row

    try:
        tags = json.loads(tags_json) if tags_json is not None else []
    except (TypeError, json.JSONDecodeError):
        # В случае некорректных данных в БД возвращаем пустой список тегов
        tags = []

    return {"id": uid, "name": uname, "tags": tags}


