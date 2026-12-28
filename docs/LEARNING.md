# Как изучать SupportDesk

## Структура

```text
SupportDesk/
├── app/
│   ├── main.py
│   ├── config.py
│   ├── database.py
│   ├── models.py
│   ├── schemas.py
│   ├── enums.py
│   ├── time.py
│   ├── create_admin.py
│   ├── auth/
│   │   ├── models.py
│   │   ├── schemas.py
│   │   ├── security.py
│   │   ├── dependencies.py
│   │   ├── service.py
│   │   └── router.py
│   ├── users/
│   │   ├── models.py
│   │   ├── schemas.py
│   │   ├── crud.py
│   │   ├── service.py
│   │   └── router.py
│   ├── tickets/
│   │   ├── models.py
│   │   ├── schemas.py
│   │   ├── crud.py
│   │   ├── service.py
│   │   └── router.py
│   ├── comments/
│   │   ├── models.py
│   │   ├── schemas.py
│   │   ├── crud.py
│   │   ├── service.py
│   │   └── router.py
│   └── history/
│       ├── models.py
│       └── schemas.py
├── alembic/
│   ├── env.py
│   ├── script.py.mako
│   └── versions/
├── tests/
│   ├── conftest.py
│   ├── test_auth.py
│   ├── test_users.py
│   ├── test_tickets.py
│   ├── test_comments.py
│   ├── test_app.py
│   └── test_postgres.py
├── docs/
├── .github/workflows/tests.yml
├── .env.example
├── .dockerignore
├── .gitignore
├── Dockerfile
├── compose.yaml
├── alembic.ini
├── requirements.txt
├── requirements-dev.txt
├── pyproject.toml
├── create_table.py
├── index.html
├── rolefiles.txt
└── README.md
```

Пустые __init__.py обозначают пакеты и опущены в схеме.

## Назначение файлов

| Файл/группа | Что разбирать |
|---|---|
| main.py | Сборка приложения, роутеры, CORS, startup, логи и обработчики ошибок |
| config.py | Переменные окружения, значения по умолчанию, проверка секрета |
| database.py | Engine, SessionLocal, DeclarativeBase, yield и закрытие сессии |
| models.py в корне app | Импорт всех таблиц для Alembic и единой metadata |
| schemas.py в корне app | Запрет неизвестных полей, проверка null в PATCH |
| enums.py | Разрешённые значения ролей, статусов и приоритетов |
| time.py | UTC-время без повторяющихся lambda |
| */models.py | Таблицы, типы, ограничения, внешние ключи |
| */schemas.py | Что API принимает и что возвращает |
| */router.py | HTTP-маршруты, Depends, коды ответов |
| */service.py | Бизнес-правила и права доступа |
| */crud.py | SQL-запросы и работа с ORM |
| auth/security.py | Вызовы библиотек хеширования и JWT |
| auth/dependencies.py | JWT → сессия → пользователь → проверка роли |
| auth/service.py | Вход, ротация, отзыв сессий |
| create_admin.py | Создание первого администратора из терминала |
| alembic/env.py | Подключение миграций к metadata и БД |
| tests/conftest.py | Изолированная БД, override Depends и тестовые аккаунты |
| test_postgres.py | Миграции, сохранение данных, конкурентные запросы |

## Пример: создание тикета

1. Клиент отправляет POST /tickets с JSON и Bearer-токеном.
2. FastAPI вызывает get_db и зависимости авторизации.
3. get_current_session проверяет JWT, срок и отзыв сессии в БД.
4. get_current_user загружает пользователя, проверяет is_active.
5. TicketCreate проверяет длины, приоритет и запрещённые поля.
6. Router передаёт данные и пользователя в service.create_ticket.
7. Crud добавляет Ticket; flush выполняет INSERT и получает id, ещё не фиксируя транзакцию.
8. Service добавляет TicketHistory с событием created.
9. commit сохраняет обе записи; refresh получает актуальные значения.
10. TicketRead превращает ORM-объект в JSON. Хеши и секреты не попадают в ответ.
11. get_db закрывает сессию. При исключении выполняет rollback.

## Пример: refresh

1. Клиент отправляет случайный refresh token в JSON.
2. Сервер вычисляет его SHA-256 хеш и ищет действующую сессию.
3. SELECT FOR UPDATE блокирует найденную строку до завершения транзакции.
4. Проверяется существование и активность пользователя.
5. Генерируется новый случайный refresh, его хеш заменяет старый.
6. После commit клиент получает новый JWT и refresh. Старый refresh уже не находится.
7. Конкурентный запрос с тем же refresh ждёт блокировку и затем получает 401.

Старый access действует до своего exp, пока сессия не отозвана. Ротация refresh сама по себе не является logout. ID сессии в JWT позволяет немедленно отозвать все access-токены этой сессии.

## План изучения

1. HTTP: методы, JSON, заголовки, 201/204/401/403/404/409/422/503. Проверьте примеры в Swagger.
2. Pydantic: BaseModel, Field, ConfigDict, Enum, model_dump(exclude_unset=True), отличие отсутствующего поля от null.
3. SQLAlchemy: Mapped, mapped_column, select, scalar/scalars, Session, identity map.
4. Транзакции: flush против commit, rollback при ошибках, блокировки и уникальные ограничения.
5. Связи: ForeignKey, CASCADE, SET NULL; проверьте удаление пользователя на отдельной БД.
6. FastAPI Depends: зависимости на запрос, get_db с yield, переиспользование одной сессии.
7. Пароли и токены: Argon2, случайные refresh, назначение подписи JWT, срок жизни и отзыв.
8. Авторизация: роли и владение объектом, отличие аутентификации от разрешения операции.
9. Alembic: revision, upgrade, downgrade, current, check; миграция заполненной таблицы.
10. Тестирование: fixtures, TestClient, parameterize, позитивные/негативные сценарии, гонки запросов.
11. Docker: image/container/volume, localhost и db, healthcheck, порядок запуска.
12. Синхронность: почему def подходит синхронному ORM, зачем при переходе на async нужен другой стек доступа к БД.

## Вопросы на собеседовании и направления ответов

| Вопрос | Что объяснить на коде |
|---|---|
| Как проходит запрос через приложение? | Показать router, schema, Depends, service, crud, commit |
| Зачем разные модели SQLAlchemy и Pydantic? | Таблица БД против контракта API и безопасного ответа |
| Почему нельзя хранить пароль в открытом виде? | Использование Argon2id и проверки хеша библиотекой |
| Чем access отличается от refresh? | Короткий JWT против случайного токена обновления |
| Как logout отзывает JWT до exp? | sid, auth_sessions.revoked и проверка на каждый запрос |
| JWT у вас полностью stateless? | Нет: проверка БД даёт немедленный отзыв, ценой запроса к БД |
| Почему роли нет в JWT? | Изменение роли должно применяться по актуальному состоянию БД |
| Почему нельзя передавать owner_id в POST /tickets? | Защита от создания объектов от имени другого пользователя |
| Чем 401 отличается от 403? | Нет действующих credentials против недостаточных прав |
| Почему для чужого тикета 404? | Не раскрывать факт существования объекта |
| Что произойдёт при двух регистрациях одного email? | Unique index, IntegrityError, rollback, 409 |
| Что произойдёт при двух refresh одновременно? | FOR UPDATE, ротация, один успех и один отказ |
| Почему история сохраняется вместе с тикетом? | Одна транзакция не оставляет частично выполненное изменение |
| Чем flush отличается от commit? | SQL и получение id без окончательной фиксации |
| Что случится при удалении пользователя? | Разобрать каждый FK и последствия CASCADE/SET NULL |
| Чем ORM default отличается от server_default? | Python INSERT против значения на стороне БД при миграции |
| Почему create_all не заменяет Alembic? | Не описывает эволюцию схемы и преобразование данных |
| Почему SQLite-тестов недостаточно? | Различия блокировок, ALTER TABLE, типов и конкуренции |
| Почему нет AsyncSession? | Сохранён понятный синхронный стек; def исполняется вне event loop |
| Как предотвращается SQL injection? | SQLAlchemy строит параметризованные запросы; поля ограничены схемами |
| Что будет при недоступной БД? | 503 без деталей SQL/паролей, health становится неуспешным |
| Что ещё нужно для production? | HTTPS, ограничение попыток входа, recovery/MFA по требованиям, бэкапы, мониторинг |
| Какие ограничения у истории? | Нет истории комментариев, история удаляется вместе с тикетом; это не immutable audit |

Хорошая защита проекта — показать один успешный сценарий и несколько запрещённых действий, затем объяснить соответствующие тесты. Не называйте функцию реализованной, если её нет: например, подтверждение email и восстановление пароля здесь отсутствуют.
