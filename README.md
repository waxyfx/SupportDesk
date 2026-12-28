# SupportDesk

Модульный FastAPI backend для службы поддержки. Проект продолжает исходный репозиторий waxyfx/SupportDesk, а не заменяет его новым приложением. Python 3.12, синхронный SQLAlchemy 2.x, PostgreSQL 16. Интерфейс index.html оставлен как простой клиент для проверки API.

## Возможности

- Регистрация через `/auth/register` и совместимый `/users/register`, нормализация email, Argon2id, обработка повторного email, включая одновременные запросы.
- Login, JWT access token на 15 минут, случайный refresh token, ротация refresh, logout с немедленным отзывом сессии. Срок сессии — 7 дней с момента входа, refresh его не продлевает.
- Роли client, agent, admin. Текущая роль и активность проверяются по БД при каждом запросе.
- Чтение, обновление и удаление пользователей. Изменение профиля отзывает все его сессии; пароль и хеш не выдаются в API.
- CRUD тикетов, приоритеты, переходы статусов, назначение и снятие исполнителя, фильтры и пагинация.
- CRUD комментариев с проверкой доступа к тикету и авторства.
- История создания и изменений тикета: автор, поле, старое и новое значение, время. Изменение и история записываются одной транзакцией.
- Alembic, ограничения и внешние ключи PostgreSQL, базовые HTTP-логи без тел запросов и токенов.
- Автоматические API-тесты, PostgreSQL-тесты миграций и конкурентных запросов, workflow GitHub Actions.

## Технологии

| Технология | Назначение |
|---|---|
| Python 3.12 | Язык приложения |
| FastAPI / Uvicorn | Маршруты, зависимости, OpenAPI / ASGI-сервер |
| Pydantic 2 | Проверка входных данных и схемы ответов |
| SQLAlchemy 2 / psycopg 3 | ORM и подключение к PostgreSQL |
| PostgreSQL 16 | Данные, транзакции, ограничения, блокировки строк |
| Alembic | Версионирование схемы БД |
| pwdlib / Argon2id | Хеширование и проверка паролей |
| PyJWT | Подпись и проверка access-токенов |
| pytest / HTTPX | Автоматические API-тесты |
| Ruff | Проверка импортов и форматирования |
| Docker Compose | Запуск БД, миграций и API |

Версии прямых зависимостей зафиксированы в requirements.txt и requirements-dev.txt. Обновляйте зависимости с повторным запуском тестов.

## Быстрый запуск через Docker Compose

Нужен Docker Engine / Docker Desktop с Compose v2.

```bash
git clone https://github.com/waxyfx/SupportDesk.git
cd SupportDesk
cp .env.example .env
python -c "import secrets; print(secrets.token_hex(32))"
```

В PowerShell используйте `Copy-Item .env.example .env` вместо `cp`.

В `.env`:

1. Задайте собственный POSTGRES_PASSWORD. Для простого URL в Compose используйте случайный пароль из букв и цифр, например результат `secrets.token_hex(24)`.
2. Вставьте отдельно сгенерированный секрет в JWT_SECRET.
3. Для локального запуска Python обновите пароль и порт в DATABASE_URL. В контейнерах Compose сам использует имя хоста `db`.

```bash
docker compose up --build -d --wait
docker compose logs api migrate
```

Compose сначала ждёт PostgreSQL, затем выполняет `alembic upgrade head`, затем запускает API. Приложение само таблицы не создаёт.

- API: http://127.0.0.1:8000
- Swagger: http://127.0.0.1:8000/docs
- OpenAPI: http://127.0.0.1:8000/openapi.json
- Проверка БД: http://127.0.0.1:8000/health

Создайте первого администратора:

```bash
docker compose exec api python -m app.create_admin admin@example.com
```

Пароль вводится скрыто и повторяется. Команда создаёт новую учётную запись; существующего пользователя она не повышает автоматически. Обычная регистрация всегда создаёт client. Администратор меняет роли остальных через PATCH /users/{id}.

```bash
docker compose down
```

Эта команда сохраняет данные в volume. `docker compose down -v` удаляет volume и данные: используйте только для ненужной тестовой базы.

## Локальный запуск Python

```bash
python -m venv .venv
```

PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

Linux/macOS:

```bash
source .venv/bin/activate
```

```bash
pip install -r requirements-dev.txt
docker compose up -d db
alembic upgrade head
python -m app.create_admin admin@example.com
uvicorn app.main:app --reload --no-access-log
```

`create_table.py` сохранён для совместимости, но теперь тоже вызывает Alembic, а не create_all.

## Существующая база

Перед обновлением сделайте резервную копию. Посмотрите `alembic current` и схему таблиц.

- Для БД, созданной существующими миграциями, выполните `alembic upgrade head`.
- Ошибка старой миграции priority исправлена: существующие записи получают `medium`, после чего временный server default снимается.
- Новая миграция переименовывает `users.password` в `hashed_password`, сохраняя значение. Она также допускает уже существующее `hashed_password`, если колонки `password` нет.
- Если встречаются email, отличающиеся только регистром, миграция остановится: сначала вручную решите, какую учётную запись сохранить.
- Если старые значения password являются открытыми паролями, переименование их не защитит. Через администратора задайте новые пароли; открытые значения не используются для входа. Не публикуйте дамп с такими данными.
- Для БД, созданной `create_all` без alembic_version, сначала сравните реальную схему с миграциями. Не делайте `stamp head` вслепую. Новую тестовую БД можно создать отдельно; данные старой базы автоматически не удаляются.

```bash
alembic current
alembic history
alembic check
```

Откат удаляет добавленные таблицы сессий и истории. Используйте downgrade только на тестовой БД или с подготовленным планом восстановления.

## Права доступа

| Действие | client | agent | admin |
|---|---|---|---|
| Просмотр профиля | Свой | Свой | Любой |
| Список пользователей | Нет | Нет | Да |
| Изменение email/пароля, удаление | Своего профиля | Своего профиля | Любого; собственное удаление запрещено |
| Роль / активность | Нет | Нет | Других пользователей |
| Создание тикета | От своего имени | От своего имени | От своего имени |
| Просмотр / редактирование тикета | Свой | Свой или назначенный | Любой |
| Смена статуса | Нет | Доступный тикет | Любой |
| Назначение исполнителя | Нет | Нет | Активный agent/admin или null |
| Удаление тикета | Свой | Свой | Любой |
| Создание / просмотр комментариев и истории | Доступный тикет | Доступный тикет | Любой |
| Изменение / удаление комментария | Свой в доступном тикете | Свой в доступном тикете | Любой |

Чужие тикеты возвращают 404, чтобы не раскрывать их существование. Запрещённые операции над доступным объектом возвращают 403. Автор и владелец берутся из access-токена; owner_id/author_id во входных данных запрещены.

Статусы: open → in_progress или closed; in_progress → open, resolved или closed; resolved → in_progress или closed; closed → open. Повторная установка текущего статуса допустима и не создаёт лишнюю историю.

Приоритеты: low, medium, high, urgent. По умолчанию medium.

## API

Все тела запросов — JSON. Для защищённых запросов нужен `Authorization: Bearer ACCESS_TOKEN`.

| Метод | Endpoint | Назначение |
|---|---|---|
| GET | / | Информация о приложении |
| GET | /health | Проверка подключения к БД |
| POST | /auth/register | Регистрация |
| POST | /users/register | Совместимый адрес регистрации |
| POST | /auth/login | Получение пары токенов |
| POST | /auth/refresh | Обновление пары, старый refresh становится недействительным |
| POST | /auth/logout | Отзыв текущей сессии |
| GET | /users/me | Текущий пользователь |
| GET | /users | Список пользователей для admin |
| GET, PATCH, DELETE | /users/{user_id} | Операции с пользователем |
| GET, POST | /tickets | Список / создание тикета |
| GET, PATCH, DELETE | /tickets/{ticket_id} | Операции с тикетом |
| PATCH | /tickets/{ticket_id}/status | Смена статуса |
| PATCH | /tickets/{ticket_id}/assignee | Назначение исполнителя |
| GET | /tickets/{ticket_id}/history | История |
| GET, POST | /tickets/{ticket_id}/comments | Список / создание комментария |
| GET, PATCH, DELETE | /comments/{comment_id} | Операции с комментарием |

Списки принимают `limit` (1–100, по умолчанию 50) и `offset` (от 0). Тикеты также принимают `status`, `priority`, `owner_id`, `assignee_id`. Фильтры не расширяют доступ.

HTTP-коды: 201 — создано, 204 — удалено/выход, 401 — нет действующей авторизации, 403 — нет права на действие, 404 — объект не найден/недоступен, 409 — конфликт, 422 — неверные данные, 503 — ошибка БД.

## Примеры запросов

Ниже Bash/curl. В PowerShell используйте `curl.exe`; синтаксис кавычек может отличаться.

```bash
curl -X POST http://localhost:8000/auth/register -H 'Content-Type: application/json' -d '{"email":"client@example.com","password":"ExamplePassword123!"}'
curl -X POST http://localhost:8000/auth/login -H 'Content-Type: application/json' -d '{"email":"client@example.com","password":"ExamplePassword123!"}'
```

Подставьте полученные токены:

```bash
curl http://localhost:8000/users/me -H 'Authorization: Bearer ACCESS_TOKEN'
curl -X POST http://localhost:8000/tickets -H 'Authorization: Bearer ACCESS_TOKEN' -H 'Content-Type: application/json' -d '{"title":"Не работает вход","description":"Получаю ошибку","priority":"high"}'
curl 'http://localhost:8000/tickets?status=open&limit=20' -H 'Authorization: Bearer ACCESS_TOKEN'
curl -X POST http://localhost:8000/tickets/1/comments -H 'Authorization: Bearer ACCESS_TOKEN' -H 'Content-Type: application/json' -d '{"body":"Добавляю подробности"}'
curl -X PATCH http://localhost:8000/tickets/1 -H 'Authorization: Bearer ACCESS_TOKEN' -H 'Content-Type: application/json' -d '{"title":"Обновлённое название"}'
curl http://localhost:8000/tickets/1/history -H 'Authorization: Bearer ACCESS_TOKEN'
curl -X POST http://localhost:8000/auth/refresh -H 'Content-Type: application/json' -d '{"refresh_token":"REFRESH_TOKEN"}'
curl -X POST http://localhost:8000/auth/logout -H 'Authorization: Bearer NEW_ACCESS_TOKEN'
```

Операции администратора:

```bash
curl -X PATCH http://localhost:8000/users/2 -H 'Authorization: Bearer ADMIN_TOKEN' -H 'Content-Type: application/json' -d '{"role":"agent"}'
curl -X PATCH http://localhost:8000/tickets/1/assignee -H 'Authorization: Bearer ADMIN_TOKEN' -H 'Content-Type: application/json' -d '{"assignee_id":2}'
curl -X PATCH http://localhost:8000/tickets/1/status -H 'Authorization: Bearer ADMIN_TOKEN' -H 'Content-Type: application/json' -d '{"status":"in_progress"}'
```

Для Swagger сначала вызовите login, скопируйте access_token в Authorize (без префикса Bearer).

## Простой интерфейс

```bash
python -m http.server 5500 --bind 127.0.0.1
```

Откройте http://127.0.0.1:5500/index.html. Клиент поддерживает вход, регистрацию, тикеты, комментарии и серверный logout. Токен хранится только в памяти; после обновления страницы нужен новый вход. Автоматическое обновление токенов в этом демонстрационном интерфейсе не реализовано, refresh проверяется через API.

## Проверки

```bash
pytest -q
ruff check .
ruff format --check .
python -m compileall -q app alembic tests
```

Без TEST_DATABASE_URL тесты используют SQLite с включёнными внешними ключами. PostgreSQL-проверки будут пропущены. Для полного набора:

```bash
export TEST_DATABASE_URL='postgresql+psycopg://supportdesk:PASSWORD@localhost:5432/supportdesk_test'
pytest -q
```

PowerShell:

```powershell
$env:TEST_DATABASE_URL = 'postgresql+psycopg://supportdesk:PASSWORD@localhost:5432/supportdesk_test'
pytest -q
```

Базу supportdesk_test создайте отдельно. Тесты создают и удаляют только свои случайно названные схемы, поэтому пользователь БД должен иметь право CREATE SCHEMA. Не используйте production credentials.

GitHub Actions запускает тесты с PostgreSQL 16, проверяет Alembic и выполняет Compose smoke test. Наличие workflow не означает, что удалённый CI уже прошёл. Фактически выполненные проверки перечислены в docs/VERIFICATION.md.

## Архитектура и ограничения

Путь запроса: router → service → crud → PostgreSQL. FastAPI Depends получает сессию БД и текущего пользователя. Pydantic проверяет запрос до бизнес-логики. Service проверяет права, Crud выполняет SQL. В тикетах commit находится в service, чтобы изменение и история сохранялись вместе. В простых CRUD пользователей и комментариев сохранён исходный commit внутри crud; для обновления пользователя отзыв сессий входит в ту же транзакцию.

SQLAlchemy используется синхронно. Обычные `def` endpoints FastAPI исполняет в пуле потоков, поэтому здесь не требуется AsyncSession. Не добавляйте async к функциям с блокирующими SQL-запросами без изменения драйвера и сессий.

Связи определены ForeignKey; лишние ORM relationship и автоматическая загрузка коллекций не добавлены. Удаление владельца удаляет его тикеты и комментарии; удаление тикета удаляет комментарии и историю; удаление исполнителя снимает назначение. Удаление автора истории оставляет actor_id=null. Это физическое удаление, не неизменяемый аудит. История старых тикетов начинается с первого изменения после обновления.

JWT проверяется библиотекой PyJWT: подпись HS256, exp, iat, iss, aud, sub, тип и ID сессии. Access-токен не содержит пароль или роль. Refresh — случайная строка из secrets; в БД только SHA-256 хеш, поиск и блокировка строки FOR UPDATE. SHA-256 подходит для случайного высокоэнтропийного токена, но не заменяет Argon2 для паролей. Повторный refresh отклоняется; автоматическое определение кражи семейства токенов не реализовано.

Logout отзывает одну сессию. Изменение профиля отзывает все сессии пользователя. При истёкшем access сначала обновите токены либо снова войдите. JWT_SECRET обязан содержать хотя бы 32 байта и не быть шаблоном из .env.example.

Это портфолио-проект, а не полностью подготовленный публичный SaaS: нет почтового подтверждения, восстановления пароля по email, MFA, автоматического ограничения попыток входа и управления сессиями через UI. Для публичного размещения нужны HTTPS, защита от перебора на входе, резервные копии и политика хранения/удаления сессий. Эти возможности не замаскированы фиктивными реализациями.

## Дополнительная документация

- docs/AUDIT.md — исходные проблемы и внесённые изменения.
- docs/LEARNING.md — структура файлов, разбор движения данных, темы и вопросы собеседования.
- docs/VERIFICATION.md — фактические проверки и ограничения среды.
