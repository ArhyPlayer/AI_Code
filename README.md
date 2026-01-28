### Описание проекта

Этот проект демонстрирует примеры **плохого кода** (в папке `examples`) и их **исправленные варианты** в корне проекта.

- `api.py` — исправленный вариант небольшого REST API на Flask поверх SQLite.
- `utils.py` — исправленный набор утилит для работы с пользователями, паролями и списком активных пользователей.
- `examples\api_bug.txt`, `examples\utils_bug.txt` — исходные версии с ошибками, оставлены для обучения.
- `examples\errors_api.md`, `examples\errors_utils.md` — подробный разбор найденных ошибок и описание внесённых исправлений.
- `go_server\` — эквивалентная реализация API на Go.
- `openapi.yaml` — спецификация API в формате OpenAPI 3.1.
- `Dockerfile` — многостадийный Dockerfile для сборки и запуска Python‑ и Go‑версий API.
- `test_endpoints.py` — скрипт для проверки основных эндпоинтов обеих реализаций.

Проект можно использовать как:

- учебный пример по рефакторингу и улучшению безопасности кода;
- основу для небольшого демонстрационного сервиса с пользователями.

### Структура

- `api.py`  
  Веб‑приложение Flask с двумя эндпоинтами:
  - `POST /users` — создание пользователя в базе `test.db`.
  - `GET /users/<int:user_id>` — получение пользователя по идентификатору.

  Особенности:
  - Инициализация БД через функцию `init_db()` при импорте модуля.
  - Работа с SQLite через функцию `get_db_connection()`, без глобального соединения.
  - Параметризованные SQL‑запросы (защита от SQL‑инъекций).
  - Корректные HTTP‑коды (`201` при создании, `200` при успешном чтении, `404` при отсутствии пользователя, `400` при ошибках валидации).

- `utils.py`  
  Набор утилит для работы с базой `users.db` и файлами:
  - `add_user(name: str, tags: Optional[List[str]] = None) -> int` — добавление пользователя с JSON‑полем `tags` и автоматическим тегом `"new"`.
  - `store_password(user_id: int, password: str, filepath: str = "passwords.txt") -> None` — безопасное хеширование пароля (SHA‑256 + соль) и сохранение хеша.
  - `set_active(user_id: int) -> None` — потокобезопасное обновление очереди активных пользователей.
  - `get_user_by_name(name: str) -> Optional[Dict[str, Any]]` — поиск пользователя по имени в `users.db`.

### Go‑версия API (`go_server`)

- `go_server/main.go` — точка входа HTTP‑сервера на стандартной библиотеке `net/http`.
- `go_server/db/` — инициализация и управление соединением с SQLite (`test.db`).
- `go_server/handlers/` — HTTP‑обработчики `POST /users` и `GET /users/{id}`.
- `go_server/models/` — модели данных (`User`).

API Go‑сервера полностью эквивалентно Python‑версии по контракту (см. `openapi.yaml`).

### Установка и запуск без Docker (локально, Python)

1. Установите зависимости (см. `requirements.txt`):

   ```bash
   pip install -r requirements.txt
   ```

2. Запустите API‑сервер:

   ```bash
   python api.py
   ```

3. Проверьте работу эндпоинтов, например через `curl`, Postman или `test_endpoints.py`:

   - Создание пользователя:

     ```bash
     curl -X POST http://127.0.0.1:5000/users \
       -H "Content-Type: application/json" \
       -d "{\"name\": \"Alice\"}"
     ```

   - Получение пользователя:

     ```bash
     curl http://127.0.0.1:5000/users/1
     ```

База данных `test.db` создаётся автоматически при первом запросе к API.

### Запуск через Docker

В проекте есть `Dockerfile`, который:

- собирает Go‑версию API в отдельный бинарник;
- поднимает в одном контейнере:
  - Flask‑API на порту `5000`;
  - Go‑сервер на порту `8080`.

Сборка и запуск:

```bash
docker build -t user-api .
docker run --rm -p 5000:5000 -p 8080:8080 user-api
```

После запуска можно проверить оба сервера скриптом:

```bash
python test_endpoints.py
```

### Использование утилит напрямую

Вы можете использовать функции из `utils.py` в собственных скриптах:

```python
from utils import add_user, store_password, get_user_by_name, set_active

user_id = add_user("Bob", tags=["admin"])
store_password(user_id, "s3cr3t")

user = get_user_by_name("Bob")
print(user)
```

Функции спроектированы так, чтобы быть безопасными по умолчанию (нет SQL‑инъекций, корректная работа с файлами и потоками).

