# Payments Demo

Демо-проект платёжного API на **Python 3.14**, **Sanic** + **SQLAlchemy (async)** + **PostgreSQL**.
Реализована авторизация пользователей и администраторов по JWT, а также создание платежей с
проверкой подписи (HMAC-style SHA-256).

## Содержание

- [Технологии](#технологии)
- [Домены / Модели](#домены--модели)
- [Структура проекта](#структура-проекта)
- [Тесты](#тесты)
- [Список всех роутов](#список-всех-роутов)
- [Запуск приложения](#запуск-приложения)
  - [С Docker](#запуск-с-docker)
  - [Без Docker](#запуск-без-docker)
- [Авторизация](#авторизация)
- [Подпись платежа](#подпись-платежа)
- [Примеры curl-запросов](#примеры-curl-запросов)

## Технологии

| Компонент | Технология |
|---|---|
| Веб-фреймворк | Sanic + Sanic Ext |
| ORM | SQLAlchemy 2.x (async), asyncpg |
| Миграции | Alembic |
| Валидация | Pydantic v2 (`pydantic[email]`) |
| Авторизация | PyJWT (HS256), bcrypt |
| БД | PostgreSQL (CITEXT, UUID) |
| Тестирование | pytest, pytest-asyncio, sanic-testing |
| Менеджер пакетов | uv |
| Контейнеризация | Docker / docker-compose |

## Домены / Модели

Все модели описаны в `src/*/model.py`, наследуются от `Base` (`src/db.py`).
Миграции: `alembic/versions/001...004`.

### User — таблица `users`

| Колонка | Тип | Ограничения |
|---|---|---|
| `id` | Integer | PK, автоинкремент |
| `email` | CITEXT | UNIQUE, NOT NULL |
| `name` | Text | NOT NULL |
| `password` | Text | NOT NULL, bcrypt-хэш |

Связи: один пользователь — много `accounts` (cascade delete), один пользователь — много `payments` (через `accounts`).

### Account — таблица `accounts`

| Колонка | Тип | Ограничения |
|---|---|---|
| `id` | Integer | PK, автоинкремент |
| `user_id` | Integer | FK → `users.id`, ondelete CASCADE, NOT NULL |
| `user_account_id` | Integer | NOT NULL |
| `balance` | Integer | NOT NULL, default 0 |

Уникальный индекс `(user_id, user_account_id)`. Баланс увеличивается при создании платежа.

### Payment — таблица `payments`

| Колонка | Тип | Ограничения |
|---|---|---|
| `id` | Uuid | PK |
| `account_id` | Integer | FK → `accounts.id`, ondelete CASCADE, NOT NULL |
| `amount` | Integer | NOT NULL |

Создание платежа также инкрементит баланс связанного счёта.

### Admin — таблица `admins`

| Колонка | Тип | Ограничения |
|---|---|---|
| `id` | Integer | PK, автоинкремент |
| `email` | CITEXT | UNIQUE, NOT NULL |
| `name` | Text | NOT NULL |
| `password` | Text | NOT NULL, bcrypt-хэш |

### Схема связей

```mermaid
erDiagram
    users {
        int id PK
        citext email UK "UNIQUE, NOT NULL"
        text name "NOT NULL"
        text password "bcrypt, NOT NULL"
    }

    accounts {
        int id PK
        int user_id FK "FK users.id, CASCADE"
        int user_account_id "NOT NULL"
        int balance "NOT NULL, default 0"
    }

    payments {
        uuid id PK
        int account_id FK "FK accounts.id, CASCADE"
        int amount "NOT NULL"
    }

    admins {
        int id PK
        citext email UK "UNIQUE, NOT NULL"
        text name "NOT NULL"
        text password "bcrypt, NOT NULL"
    }

    users ||--o{ accounts : "user_id"
    accounts ||--o{ payments : "account_id"
```

Отношения:

- `users` 1 — N `accounts`: один пользователь владеет множеством счетов (`user_id` → `users.id`, каскадное удаление).
- `accounts` 1 — N `payments`: один счёт содержит множество платежей (`account_id` → `accounts.id`, каскадное удаление).
- `admins` не связан с другими таблицами — это отдельная сущность для управления пользователями.

## Структура проекта

```
.
├── server.py                    # Точка входа Sanic: создаёт app и регистрирует 3 blueprint'а
├── pyproject.toml               # Метаданные проекта и зависимости (uv)
├── uv.lock                      # Зафиксированные версии зависимостей (uv)
├── .python-version              # Версия Python — 3.14
├── alembic.ini                  # Конфигурация Alembic
├── .env                         # Реальные переменные окружения (не коммитится)
├── .env_example                 # Шаблон переменных окружения
├── .gitignore / .dockerignore   # Исключения для git и docker build
├── Dockerfile                   # Сборка образа (python:3.14-slim + uv)
├── docker-compose.yml           # Сервисы db (PostgreSQL) и api
├── data/                        # Данные PostgreSQL-тома docker-compose (./data/database)
│
├── alembic/
│   ├── env.py                   # Интеграция Alembic с async-движком (DATABASE_URL из src.db)
│   ├── script.py.mako           # Шаблон генерации новых миграций
│   └── versions/
│       ├── 001_create_users.py      # Таблица users + extension citext
│       ├── 002_create_accounts.py   # Таблица accounts + FK + unique-индекс
│       ├── 003_create_payments.py   # Таблица payments + FK
│       └── 004_create_admins.py     # Таблица admins
│
├── scripts/
│   └── seed.py                  # Наполнение БД: тестовый user, account, payment, admin
│
├── tests/                       # Тесты (pytest, см. раздел «Тесты»)
│   ├── test_client.py           # Smoke-тест корневого эндпоинта GET / через Sanic TestClient
│   └── src/
│       ├── conftest.py          # Фикстура make_app: Sanic-app с подменой сервисов на фейки
│       ├── fakes.py             # Фейковые репозитории/сервисы и фабрики моделей (без БД)
│       ├── test_utils.py        # Тесты общих хелперов (bcrypt)
│       ├── users/               # Тесты модуля users: routes, services, decorators, utils
│       ├── admins/              # Тесты модуля admins: routes, services, decorators, utils
│       ├── payments/            # Тесты модуля payments: routes, services, utils
│       └── accounts/            # Тесты модуля accounts: services
│
└── src/
    ├── __init__.py
    ├── db.py                    # Async engine, session_factory, DATABASE_URL, Base
    ├── custom_types.py          # Result[T, E] = Ok[T] | Err[E]
    ├── utils.py                 # bcrypt_password() / check_password()
    │
    ├── users/                   # Пользовательский модуль
    │   ├── model.py             # ORM-модель User
    │   ├── schemas.py           # UserLogin, UserResponse, UserCreateParams, UserUpdateParams, query-параметры
    │   ├── repo.py              # SQL-запросы к таблице users
    │   ├── services.py          # Бизнес-логика: login, create/update/delete/get
    │   ├── decorators.py        # user_protected — проверка JWT пользователя
    │   ├── utils.py             # generate_jwt_token / check_jwt_token (USER_JWT_SECRET)
    │   └── routes.py            # Blueprint "users" + роуты
    │
    ├── admins/                  # Административный модуль
    │   ├── model.py             # ORM-модель Admin
    │   ├── schemas.py           # AdminLogin, AdminResponse, AdminUsersQueryParams
    │   ├── repo.py              # SQL-запросы к таблице admins
    │   ├── services.py          # Бизнес-логика: login, get_admin
    │   ├── decorators.py        # admin_protected — проверка JWT администратора
    │   ├── utils.py             # generate_jwt_token / check_jwt_token (ADMIN_JWT_SECRET)
    │   └── routes.py            # Blueprint "admins" + роуты
    │
    ├── accounts/                # Модуль счетов пользователей
    │   ├── model.py             # ORM-модель Account
    │   ├── schemas.py           # AccountResponse
    │   ├── repo.py              # SQL-запросы к таблице accounts
    │   ├── services.py          # Бизнес-логика: get_all_for_user
    │   └── __init__.py
    │
    └── payments/                # Модуль платежей
        ├── model.py             # ORM-модель Payment
        ├── schemas.py           # PaymentResponse, PaymentCreateParams
        ├── repo.py              # SQL-запросы к таблице payments (обновление баланса счёта)
        ├── services.py          # Проверка подписи, существование платежа/пользователя, создание
        ├── utils.py             # build_signature_string / check_signature (SHA-256)
        └── routes.py            # Blueprint "payments" + роут
```

Назначение слоёв (одинаково для каждого модуля):

- **model.py** — SQLAlchemy ORM-модель (маппинг на таблицу).
- **schemas.py** — Pydantic-схемы: тела запросов, query-параметры, ответы.
- **repo.py** — низкоуровневые запросы к БД через `session_factory`.
- **services.py** — бизнес-логика, возвращает `Result[T, E]` (`Ok` / `Err`).
- **decorators.py** — защита роутов (JWT).
- **utils.py** — JWT-хелперы или хелперы подписи.
- **routes.py** — Blueprint Sanic с роутами и валидацией `sanic_ext`.

## Тесты

Проект покрыт unit-тестами (pytest). Тесты не требуют запущенной БД: зависимости (репозитории)
подменяются фейками из `tests/src/fakes.py`, а приложение собирается фикстурой `make_app`
(`tests/src/conftest.py`) с подставленными фейковыми сервисами.

Структура:

- `tests/test_client.py` — smoke-тест корневого эндпоинта `GET /` через `app.test_client` (sanic-testing).
- `tests/src/conftest.py` — фикстура `make_app(*services)`: создаёт Sanic-app с blueprint'ами и
  переопределяет DI-зависимости на переданные сервисы.
- `tests/src/fakes.py` — фейковые репозитории (`FakeUserRepo`, `FakeAdminRepo`, `FakeAccountRepo`,
  `FakePaymentRepo`), фабрики моделей (`make_user`, `make_admin`, `make_account`, `make_payment`) и
  хелпер подписи платежа (`make_payment_signature`).
- `tests/src/users/`, `tests/src/admins/`, `tests/src/payments/`, `tests/src/accounts/` — тесты по
  модулям: роуты (`test_routes.py`), бизнес-логика (`test_services.py`), JWT-декораторы
  (`test_decorators.py`), утилиты (`test_utils.py`).

Запуск:

```bash
uv run pytest -v
```

Конфигурация pytest задана в `pyproject.toml` (`[tool.pytest.ini_options]`): `asyncio_mode = "auto"`,
`testpaths = ["tests"]`.

## Список всех роутов

Все маршруты обслуживаются с хоста `http://localhost:8000`.

### Root

| Метод | Путь | Защита | Описание |
|---|---|---|---|
| GET | `/` | нет | Health-чек: всегда возвращает `Ok` |

### Users — префикс `/users`

| Метод | Путь | Защита | Описание |
|---|---|---|---|
| POST | `/users/login` | нет | Вход, возвращает JWT-токен пользователя |
| GET | `/users/me` | user | Текущий пользователь |
| GET | `/users/accounts` | user | Счета текущего пользователя (`?offset=&limit=`) |
| GET | `/users/payments` | user | Платежи текущего пользователя (`?offset=&limit=`) |

### Admins — префикс `/admins`

| Метод | Путь | Защита | Описание |
|---|---|---|---|
| POST | `/admins/login` | нет | Вход, возвращает JWT-токен администратора |
| GET | `/admins/me` | admin | Текущий администратор |
| POST | `/admins/create_user` | admin | Создать пользователя |
| DELETE | `/admins/delete_user/<user_id>` | admin | Удалить пользователя |
| PATCH | `/admins/update_user/<user_id>` | admin | Обновить пользователя |
| GET | `/admins/users` | admin | Список пользователей (`?offset=&limit=`) |
| GET | `/admins/user_accounts/<user_id>` | admin | Счета пользователя (`?offset=&limit=`) |

### Payments — префикс `/payments`

| Метод | Путь | Защита | Описание |
|---|---|---|---|
| POST | `/payments/` | нет (проверка подписи) | Создать платёж |

## Запуск приложения

### Переменные окружения

Скопируйте `.env_example` в `.env` и заполните значения:

```bash
cp .env_example .env
```

| Переменная | Назначение |
|---|---|
| `POSTGRES_USER` | Пользователь PostgreSQL |
| `POSTGRES_PASSWORD` | Пароль PostgreSQL |
| `POSTGRES_HOST` | Хост PostgreSQL: `localhost` для запуска без Docker, `db` для запуска в docker-compose |
| `POSTGRES_DB` | Имя БД |
| `ADMIN_JWT_SECRET` | Секрет подписи JWT администраторов |
| `USER_JWT_SECRET` | Секрет подписи JWT пользователей |
| `PAYMENTS_SIGNATURE_SECRET` | Секрет для подписи платежей |

> **Внимание для Docker:** в `docker-compose.yml` контейнер `api` берёт переменные из `.env`.
> Чтобы API внутри сети docker-compose находил PostgreSQL, в `.env` должно быть
> `POSTGRES_HOST=db` (имя сервиса), а не `localhost`.

### Запуск с Docker

```bash
# 1. Настроить .env (POSTGRES_HOST=db)
cp .env_example .env

# 2. Собрать и запустить контейнеры db + api
docker compose up --build

# 3. Применить миграции (внутри контейнера api)
docker compose exec api uv run alembic upgrade head

# 4. Наполнить тестовыми данными (user/admin/account/payment)
docker compose exec api uv run python -m scripts.seed

# Сервер будет доступен на http://localhost:8000
```

Логи: `docker compose logs -f api`. Остановка: `docker compose down`.

### Запуск без Docker

Требуется установленный **PostgreSQL** (локально запущенный) и **uv** (Python 3.14).

```bash
# 1. Клонировать репозиторий и перейти в него

# 2. Создать БД в PostgreSQL, например:
#    CREATE DATABASE payments_demo;

# 3. Настроить .env (POSTGRES_HOST=localhost, POSTGRES_USER/PASSWORD/DB)
cp .env_example .env

# 4. Установить зависимости
uv sync

# 5. Применить миграции
uv run alembic upgrade head

# 6. (опционально) Наполнить тестовыми данными
uv run python -m scripts.seed

# 7. Запустить сервер
uv run sanic server --host=0.0.0.0 --port=8000
```

Тестовые данные после `seed.py`:

| Роль | Email | Пароль |
|---|---|---|
| Пользователь | `user@test.com` | `12345678` |
| Администратор | `admin@test.com` | `12345678` |

Также создаётся счёт с `user_account_id = 1` и один платёж на `amount = 100`.

## Авторизация

После логина (`POST /users/login`, `POST /admins/login`) в ответе приходит JWT-токен.
Его нужно передавать в заголовке:

```
Authorization: Bearer <token>
```

Токены для пользователей и администраторов подписываются разными секретами
(`USER_JWT_SECRET` и `ADMIN_JWT_SECRET`), поэтому они не взаимозаменяемы.

## Подпись платежа

Эндпоинт `POST /payments/` не требует JWT, но каждый запрос должен содержать корректную
подпись. Строка для подписи формируется конкатенацией полей без разделителей:

```
{user_account_id}{amount}{transaction_id}{user_id}{PAYMENTS_SIGNATURE_SECRET}
```

Подпись — это SHA-256 (hex) от этой строки:

```python
import hashlib

raw = f"{account_id}{amount}{transaction_id}{user_id}{secret_key}"
signature = hashlib.sha256(raw.encode("utf-8")).hexdigest()
```

Пример генерации подписи в командной строке:

```bash
python3 -c "import hashlib; \
tx='e5f7a09e-ad28-4227-8599-df5680073742'; \
raw='1' + '250' + tx + '1' + 'gfdmhghif38yrf9ew0jkf32'; \
print(hashlib.sha256(raw.encode()).hexdigest())"
# -> a3a448398c3c2c5e76e3476f901364a70d053663cb1840abbbc51886a16a6879
```

## Примеры curl-запросов

Все примеры предполагают запущенный сервер на `http://localhost:8000` и выполненный
`scripts/seed.py` (если иное не указано). Значения токенов в примерах — **заглушки**,
заменяйте их на реальные из ответа `/login`.

### 1. Root / health-чек — `GET /`

```bash
curl http://localhost:8000/
```

Заголовки: не требуются.

Ответ `200 OK` (text/plain):

```
Ok
```

### 2. Авторизация пользователя — `POST /users/login`

```bash
curl -X POST http://localhost:8000/users/login \
  -H "Content-Type: application/json" \
  -d '{"email": "user@test.com", "password": "12345678"}'
```

Заголовки: `Content-Type: application/json`.
Тело: `email` (string, email), `password` (string).

Ответ `200 OK`:

```json
{
  "token": "<USER_JWT_TOKEN>"
}
```

Ошибка (неверные email/password) — `400 Bad Request`:

```json
{
  "message": "Invalid email or password"
}
```

### 3. Текущий пользователь — `GET /users/me`

```bash
curl http://localhost:8000/users/me \
  -H "Authorization: Bearer <USER_JWT_TOKEN>"
```

Заголовки: `Authorization: Bearer <token>` (обязателен).

Ответ `200 OK`:

```json
{
  "id": 1,
  "email": "user@test.com",
  "name": "testuser"
}
```

Без токена — `401` c текстом `You are unauthorized.`.

### 4. Счета пользователя — `GET /users/accounts`

```bash
curl "http://localhost:8000/users/accounts?offset=0&limit=10" \
  -H "Authorization: Bearer <USER_JWT_TOKEN>"
```

Заголовки: `Authorization: Bearer <token>`.
Query-параметры: `offset` (int, default `0`), `limit` (int, default `100`).

Ответ `200 OK`:

```json
[
  {
    "user_account_id": 1,
    "balance": 100
  }
]
```

### 5. Платежи пользователя — `GET /users/payments`

```bash
curl "http://localhost:8000/users/payments?offset=0&limit=10" \
  -H "Authorization: Bearer <USER_JWT_TOKEN>"
```

Заголовки: `Authorization: Bearer <token>`.
Query-параметры: `offset` (int, default `0`), `limit` (int, default `100`).

Ответ `200 OK`:

```json
[
  {
    "id": "c5b9d47e-4f8e-4e7f-9a2d-2f1f9d3d0a1e",
    "amount": 100
  }
]
```

### 6. Авторизация администратора — `POST /admins/login`

```bash
curl -X POST http://localhost:8000/admins/login \
  -H "Content-Type: application/json" \
  -d '{"email": "admin@test.com", "password": "12345678"}'
```

Ответ `200 OK`:

```json
{
  "token": "<ADMIN_JWT_TOKEN>"
}
```

### 7. Текущий администратор — `GET /admins/me`

```bash
curl http://localhost:8000/admins/me \
  -H "Authorization: Bearer <ADMIN_JWT_TOKEN>"
```

Ответ `200 OK`:

```json
{
  "id": 1,
  "email": "admin@test.com",
  "name": "testadmin"
}
```

### 8. Создать пользователя — `POST /admins/create_user`

```bash
curl -X POST http://localhost:8000/admins/create_user \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer <ADMIN_JWT_TOKEN>" \
  -d '{"email": "new@test.com", "password": "qwerty123", "name": "New User"}'
```

Заголовки: `Content-Type: application/json`, `Authorization: Bearer <token>`.
Тело: `email` (email, обязателен), `password` (string, обязателен), `name` (string, обязателен).

Ответ `200 OK`:

```json
{
  "id": 2,
  "email": "new@test.com",
  "name": "New User"
}
```

Ошибка при дубликате email — `400 Bad Request`:

```json
{
  "message": "duplicate key value violates unique constraint ..."
}
```

### 9. Удалить пользователя — `DELETE /admins/delete_user/<user_id>`

```bash
curl -X DELETE http://localhost:8000/admins/delete_user/2 \
  -H "Authorization: Bearer <ADMIN_JWT_TOKEN>"
```

Параметры пути: `user_id` (int). Заголовки: `Authorization: Bearer <token>`.

Ответ `200 OK`:

```json
{
  "message": "user 2 deleted"
}
```

Ошибка (пользователь не найден) — `400 Bad Request`:

```json
{
  "message": "Invalid user"
}
```

### 10. Обновить пользователя — `PATCH /admins/update_user/<user_id>`

```bash
curl -X PATCH http://localhost:8000/admins/update_user/1 \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer <ADMIN_JWT_TOKEN>" \
  -d '{"name": "Updated Name"}'
```

Параметры пути: `user_id` (int).
Тело (все поля опциональны): `email` (email), `password` (string), `name` (string).

Ответ `200 OK`:

```json
{
  "id": 1,
  "email": "user@test.com",
  "name": "Updated Name"
}
```

### 11. Список пользователей — `GET /admins/users`

```bash
curl "http://localhost:8000/admins/users?offset=0&limit=10" \
  -H "Authorization: Bearer <ADMIN_JWT_TOKEN>"
```

Query-параметры: `offset` (int, default `0`), `limit` (int, default `100`).

Ответ `200 OK`:

```json
[
  {
    "id": 1,
    "email": "user@test.com",
    "name": "testuser"
  }
]
```

### 12. Счета пользователя (админ) — `GET /admins/user_accounts/<user_id>`

```bash
curl "http://localhost:8000/admins/user_accounts/1?offset=0&limit=10" \
  -H "Authorization: Bearer <ADMIN_JWT_TOKEN>"
```

Параметры пути: `user_id` (int). Query-параметры: `offset`, `limit`.

Ответ `200 OK`:

```json
[
  {
    "user_account_id": 1,
    "balance": 100
  }
]
```

### 13. Создать платёж — `POST /payments/`

Подпись в примере соответствует значению `PAYMENTS_SIGNATURE_SECRET` из `.env`
(см. [Подпись платежа](#подпись-платежа)).

```bash
curl -X POST http://localhost:8000/payments/ \
  -H "Content-Type: application/json" \
  -d '{
    "transaction_id": "e5f7a09e-ad28-4227-8599-df5680073742",
    "user_id": 1,
    "account_id": 1,
    "amount": 250,
    "signature": "a3a448398c3c2c5e76e3476f901364a70d053663cb1840abbbc51886a16a6879"
  }'
```

Параметры тела:

| Поле | Тип | Описание |
|---|---|---|
| `transaction_id` | UUID | Идентификатор транзакции (должен быть уникальным) |
| `user_id` | int | ID пользователя из таблицы `users` |
| `account_id` | int | `user_account_id` счёта (создаётся автоматически, если отсутствует) |
| `amount` | int | Сумма платежа (увеличивает баланс счёта) |
| `signature` | string | SHA-256 подпись (см. ниже) |

Ответ `200 OK`:

```json
{
  "id": "e5f7a09e-ad28-4227-8599-df5680073742",
  "amount": 250
}
```

Типичные ошибки — `400 Bad Request`:

```json
{
  "message": "Invalid signature: ..."
}
```

```json
{
  "message": "Payment e5f7a09e-ad28-4227-8599-df5680073742 already exists"
}
```

```json
{
  "message": "Invalid user_id: 999"
}
```

> Если вы изменили `PAYMENTS_SIGNATURE_SECRET` в `.env`, пересчитайте подпись командой из
> раздела [Подпись платежа](#подпись-платежа) и подставьте новое значение `signature`.

## Возможные ошибки при запуске

- `KeyError: 'POSTGRES_USER'` — не заполнен `.env` (или запуск вне docker-compose без локального `.env`).
- `Connection refused` на PostgreSQL — проверьте `POSTGRES_HOST` (`db` в Docker, `localhost` локально) и что БД запущена.
- Ошибки миграций — выполните `uv run alembic upgrade head` до первого запуска сервера.
