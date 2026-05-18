# API организационной структуры

Тестовый проект на FastAPI для управления подразделениями и сотрудниками.

## Стек

- FastAPI
- SQLAlchemy 2 async
- PostgreSQL
- Alembic
- Docker Compose
- pytest

## Возможности

- Создание подразделений.
- Создание сотрудников в подразделениях.
- Получение подразделения с сотрудниками и вложенным деревом.
- Переименование и перенос подразделений.
- Защита от циклов в дереве подразделений.
- Удаление подразделений в режимах `cascade` и `reassign`.
- Миграции БД через Alembic.
- Интеграционные тесты API.

## Локальный запуск

Полный запуск API и PostgreSQL:

```powershell
docker compose up --build
```

API:

- Swagger UI: `http://127.0.0.1:8000/docs`
- Healthcheck: `http://127.0.0.1:8000/health`

Остановить контейнеры:

```powershell
docker compose down
```

## Локальный запуск только PostgreSQL

```powershell
docker compose up -d db
```

Подключение к базе:

- host: `localhost`
- port: `5432`
- database: `org_structure`
- user: `postgres`
- password: `postgres`

## Подключение к PostgreSQL

Подключение к PostgreSQL:

- Host: `localhost`
- Port: `5432`
- User: `postgres`
- Password: `postgres`
- Database: `org_structure`

Таблицы находятся в схеме `public`.

## API

Основные endpoint-ы:

- `POST /departments/`
- `POST /departments/{department_id}/employees/`
- `GET /departments/{department_id}?depth=1&include_employees=true`
- `PATCH /departments/{department_id}`
- `DELETE /departments/{department_id}?mode=cascade`
- `DELETE /departments/{department_id}?mode=reassign&reassign_to_department_id=2`

Полное OpenAPI-описание доступно в Swagger UI:

```text
http://127.0.0.1:8000/docs
```

## Тесты

Перед запуском тестов должен быть поднят PostgreSQL:

```powershell
docker compose up -d db
```

Запуск тестов:

```powershell
.\.venv\Scripts\python.exe -m pytest
```

Тесты используют отдельную базу `org_structure_test`.

## Линтер

```powershell
.\.venv\Scripts\python.exe -m ruff check .
```

## Миграции

Применить миграции локально:

```powershell
.\.venv\Scripts\python.exe -m alembic upgrade head
```

Текущая версия миграций хранится в таблице `alembic_version`.
