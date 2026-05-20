# Organizational Structure API

API для управления подразделениями (дерево) и сотрудниками.

## Стек

- Python 3.12, Django 5, DRF
- PostgreSQL 16
- drf-spectacular (OpenAPI / Swagger)
- pytest + pytest-django
- Docker, docker-compose

## Запуск

```bash
cp .env.example .env   # значения по умолчанию рабочие, можно ничего не менять
docker compose up --build
```

После старта:

- API: http://localhost:8000/
- Swagger UI: http://localhost:8000/api/docs/
- OpenAPI JSON: http://localhost:8000/api/schema/

Миграции применяются автоматически при старте контейнера (см. `entrypoint.sh`).

В старых версиях Docker команда называется `docker-compose` (через дефис), тогда используйте её вместо `docker compose`.

## Тесты

```bash
docker compose exec api pytest
```

## Структура

```
config/                  # Django: settings, urls, wsgi, asgi
apps/
  departments/           # подразделения: модель, сериалайзеры, сервис, view, urls
  employees/             # сотрудники: то же самое
common/                  # доменные ошибки и кастомный exception handler
tests/                   # интеграционные тесты
Dockerfile
docker-compose.yml
entrypoint.sh            # ждёт postgres, прогоняет миграции, стартует gunicorn
```

Бизнес-логика вынесена в `services.py`, views только парсят запрос, вызывают сервис и сериализуют ответ.

## Эндпоинты

### POST /departments/

Создать подразделение.

```json
{ "name": "Engineering", "parent_id": null }
```

- `name`: 1..200 символов, пробелы по краям триммятся, не может быть пустым.
- `parent_id`: id существующего подразделения или `null`.
- Имя должно быть уникальным в пределах одного родителя.

Ответ: `201 Created` с объектом подразделения.

### POST /departments/{id}/employees/

Создать сотрудника в подразделении.

```json
{ "full_name": "Ivan Ivanov", "position": "Engineer", "hired_at": "2024-01-15" }
```

- `full_name`, `position`: 1..200 символов, не пустые.
- `hired_at`: ISO-дата либо `null`.
- Если подразделения нет, вернётся `404`.

### GET /departments/{id}

Получить подразделение со списком сотрудников и поддеревом.

Query:
- `depth`: 0..5, по умолчанию 1.
- `include_employees`: `true`/`false`, по умолчанию `true`.

Ответ:

```json
{
  "id": 1,
  "name": "Engineering",
  "parent_id": null,
  "created_at": "...",
  "employees": [ ... ],
  "children": [
    { "id": 2, "name": "Backend", "employees": [...], "children": [...] }
  ]
}
```

Сотрудники сортируются по `full_name`, при равенстве по `created_at`.

### PATCH /departments/{id}

Переименовать и/или переместить подразделение.

```json
{ "name": "R&D", "parent_id": 5 }
```

Оба поля опциональны, но нужно передать хотя бы одно.

Что проверяется:
- нельзя сделать подразделение собственным родителем (`409`),
- нельзя переместить подразделение внутрь его же поддерева (`409`),
- имя должно быть уникальным в пределах нового родителя (`409`).

### DELETE /departments/{id}

Query:
- `mode`: `cascade` или `reassign`.
- `reassign_to_department_id`: обязателен при `mode=reassign`.

**cascade**: удаляет подразделение со всеми сотрудниками и всем поддеревом (через `ON DELETE CASCADE`).

**reassign**:
- сотрудники переезжают в `reassign_to_department_id`,
- прямые дочерние подразделения поднимаются на уровень выше (становятся детьми родителя удаляемого подразделения), чтобы дерево осталось связным,
- цель reassign не может находиться внутри удаляемого поддерева (иначе `409`).

Ответ: `204 No Content`.

## Формат ошибок

```json
{
  "error": {
    "code": "conflict",
    "message": "Department with this name already exists under the same parent.",
    "details": null
  }
}
```

## Локально без Docker

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
export POSTGRES_HOST=localhost
python manage.py migrate
python manage.py runserver
```
