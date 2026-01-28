"""
Небольшой скрипт для проверки всех эндпоинтов API
для обеих реализаций (Python и Go).

Запуск:

    python test_endpoints.py

Скрипт предполагает, что серверы доступны по:
    - http://127.0.0.1:5000  (Python / Flask, api.py)
    - http://127.0.0.1:8080  (Go, go_server)
"""

from __future__ import annotations

import json
import sys
import urllib.error
import urllib.request
from typing import Any, Dict, Optional, Tuple


SERVERS = [
    ("Python (Flask)", "http://127.0.0.1:5000"),
    ("Go (net/http)", "http://127.0.0.1:8080"),
]


def request(
    method: str,
    url: str,
    body: Optional[Dict[str, Any]] = None,
    timeout: float = 5.0,
) -> Tuple[Optional[int], Optional[Dict[str, Any]]]:
    """Выполняет HTTP‑запрос и возвращает (status_code, parsed_json_or_None)."""

    data: Optional[bytes] = None
    headers = {}
    if body is not None:
        data = json.dumps(body).encode("utf-8")
        headers["Content-Type"] = "application/json"

    req = urllib.request.Request(url, data=data, headers=headers, method=method)

    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            status = resp.status
            raw = resp.read().decode("utf-8") or ""
    except urllib.error.HTTPError as e:
        status = e.code
        raw = e.read().decode("utf-8") or ""
    except Exception as e:  # noqa: BLE001
        print(f"[ERROR] Request to {url!r} failed: {e}", file=sys.stderr)
        return None, None

    if not raw:
        return status, None

    try:
        return status, json.loads(raw)
    except json.JSONDecodeError:
        return status, None


def test_server(name: str, base_url: str) -> None:
    print(f"=== Тестируем {name} ({base_url}) ===")

    # 1. Успешное создание пользователя
    status, payload = request("POST", f"{base_url}/users", {"name": "Alice"})
    print("POST /users (valid):", status, payload)

    if not isinstance(payload, dict) or "id" not in payload:
        print("  Не удалось создать пользователя, пропускаем дальнейшие проверки.\n")
        return

    user_id = payload["id"]

    # 2. Успешное получение созданного пользователя
    status, payload = request("GET", f"{base_url}/users/{user_id}")
    print(f"GET /users/{user_id}:", status, payload)

    # 3. Получение несуществующего пользователя
    status, payload = request("GET", f"{base_url}/users/999999")
    print("GET /users/999999 (not_found):", status, payload)

    # 4. Некорректное тело запроса
    status, payload = request("POST", f"{base_url}/users", {"name": "   "})
    print("POST /users (invalid name):", status, payload)

    print()


def main() -> None:
    for name, url in SERVERS:
        test_server(name, url)


if __name__ == "__main__":
    main()

