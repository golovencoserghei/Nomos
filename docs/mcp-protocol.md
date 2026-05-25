# MCP Client ↔ Backend Protocol

Этот документ описывает как MCP клиент (установленный у разработчика) общается с удалённым бэкендом Brizy Memory.

---

## Аутентификация

Каждый запрос от MCP клиента к бэкенду требует JWT токен в заголовке:

```
Authorization: Bearer <access_token>
```

Токен получается один раз при первой настройке через:

```
POST /api/v1/auth/login
Content-Type: application/x-www-form-urlencoded

username=user@company.com&password=secret
```

Ответ:
```json
{ "access_token": "eyJ...", "token_type": "bearer" }
```

Токен живёт 7 дней. MCP клиент хранит его в `~/.config/brizy-memory/config.json`.

---

## Конфигурация клиента

Глобальный конфиг `~/.config/brizy-memory/config.json` хранит только данные пользователя и подключения — **не project_id**:

```json
{
  "api_url": "http://10.0.0.5:8000",
  "access_token": "eyJ...",
  "search_limit": 5,
  "search_score_threshold": 0.5
}
```

---

## Автодетект проекта

`project_id` живёт в репозитории, а не в глобальном конфиге. Каждый проект содержит файл `.brizy-memory.json` в корне репозитория (коммитится в git):

```json
{
  "project_id": "550e8400-e29b-41d4-a716-446655440000"
}
```

При старте сессии MCP клиент ищет этот файл вверх по дереву от текущей рабочей директории:

```
Claude Code открыт в: /home/user/projects/my-app/src/components
→ ищет .brizy-memory.json:
  /home/user/projects/my-app/src/components   ✗
  /home/user/projects/my-app/src              ✗
  /home/user/projects/my-app                  ✓  → project_id = "550e8400-..."
```

Если разработчик работает одновременно в 4 проектах — каждый из них имеет свой `.brizy-memory.json` и MCP автоматически переключается между контекстами в зависимости от того, в каком репозитории открыт Claude Code.

**Если `.brizy-memory.json` не найден** — MCP предупреждает один раз в начале сессии и продолжает работу без базы знаний. Это не ошибка — просто проект ещё не подключён.

Создать файл для нового проекта:
```bash
brizy-memory init
# → создаёт .brizy-memory.json с project_id из бэкенда
# → рекомендует добавить файл в git
```

---

## MCP инструменты (tools)

Во всех запросах `project_id` берётся автоматически из `.brizy-memory.json` текущего репозитория. Разработчик не передаёт его вручную.

---

### `search_knowledge`

Семантический поиск по базе знаний проекта. Вызывается Claude автоматически при каждом сообщении через хук, или напрямую по запросу.

**Входные параметры (от Claude):**
```json
{
  "query": "почему используется debounce в этом компоненте",
  "limit": 5
}
```

**HTTP запрос к бэкенду** (MCP добавляет `project_id` сам):
```
POST /api/v1/search/
Authorization: Bearer <token>

{
  "query": "почему используется debounce в этом компоненте",
  "project_id": "550e8400-...",
  "limit": 5,
  "score_threshold": 0.5
}
```

Бэкенд фильтрует vector DB по `project_id` — Claude получает только артефакты именно этого проекта, ничего лишнего.

**Ответ:**
```json
[
  {
    "artifact_id": "uuid",
    "title": "Debounce в SearchInput",
    "summary": "Объяснение почему debounce 300ms",
    "content": "Полный текст артефакта...",
    "artifact_type": "architecture",
    "tags": ["search", "performance"],
    "score": 0.87
  }
]
```

**Инжект в контекст Claude:**
```
[Knowledge base context — my-app]
---
Title: Debounce в SearchInput
Type: architecture | Score: 0.87

Полный текст артефакта...
---
```

---

### `submit_artifact`

Создаёт черновик артефакта из текущей сессии. Вызывается разработчиком через скил `/summarize-session` или вручную.

**Входные параметры (от Claude/разработчика):**
```json
{
  "title": "Почему API пагинация cursor-based",
  "summary": "Короткое объяснение в 1-2 предложения",
  "content": "Развёрнутое описание...",
  "artifact_type": "architecture",
  "tags": ["api", "pagination"]
}
```

**HTTP запрос к бэкенду** (MCP добавляет `project_id` сам):
```
POST /api/v1/artifacts/?project_id=550e8400-...
Authorization: Bearer <token>

{
  "title": "...",
  "summary": "...",
  "content": "...",
  "artifact_type": "architecture",
  "tags": ["api", "pagination"],
  "metadata_": {}
}
```

Артефакт создаётся со статусом `pending` и уходит в очередь на ревью. Разработчику возвращается ссылка:
```
Artifact submitted for review: http://10.0.0.5:3000/artifacts?id=<uuid>
Project: my-app | Status: pending
```

---

### `get_session_context`

Вызывается автоматически один раз при старте сессии. Подтягивает базовый контекст проекта — онбординг артефакты и overview.

**HTTP запрос к бэкенду:**
```
POST /api/v1/search/
Authorization: Bearer <token>

{
  "query": "project overview onboarding getting started",
  "project_id": "550e8400-...",
  "limit": 3,
  "score_threshold": 0.4
}
```

Результат инжектируется в system prompt один раз — разработчик сразу получает контекст проекта без каких-либо ручных действий.

---

## Хуки Claude Code

MCP клиент регистрирует хук в `~/.claude/settings.json`:

```json
{
  "hooks": {
    "UserPromptSubmit": [
      {
        "matcher": "",
        "hooks": [
          {
            "type": "command",
            "command": "brizy-memory inject-context"
          }
        ]
      }
    ]
  }
}
```

### `UserPromptSubmit` — инжект контекста

При каждом сообщении разработчика:

1. MCP читает `project_id` из `.brizy-memory.json` текущего репозитория
2. Отправляет `POST /api/v1/search/` с текстом сообщения и `project_id`
3. Если найдены релевантные артефакты (score > threshold) — добавляет их в начало сообщения в виде блока `[Knowledge base context]`
4. Передаёт обогащённое сообщение дальше в Claude

Если `.brizy-memory.json` не найден или ничего не найдено — сообщение передаётся без изменений.

---

## Изоляция данных между проектами

Бэкенд обеспечивает полную изоляцию на уровне каждого запроса:

```
search(query, project_id="my-app")      → только артефакты my-app
search(query, project_id="other-app")   → только артефакты other-app
```

Разработчик работающий в `my-app` физически не может получить артефакты `other-app` через MCP — даже если оба проекта на одном сервере. Изоляция обеспечивается фильтрацией в vector DB и в PostgreSQL по `project_id`.

---

## Безопасность

| Механизм | Детали |
|----------|--------|
| Транспорт | HTTPS (TLS) в production, HTTP только в локальной сети |
| Аутентификация | JWT HS256, срок жизни 7 дней |
| Хранение токена | Файл с правами `0600`, только владелец |
| Доступ к базе | Только через API, прямых подключений к PostgreSQL/Qdrant нет |
| Изоляция проектов | Все запросы фильтруются по `project_id` на стороне бэкенда |
| `.brizy-memory.json` | Содержит только `project_id`, не секрет — безопасно коммитить |

---

## Ошибки и retry

| HTTP код | Поведение MCP клиента |
|----------|----------------------|
| 401 | Очистить токен, попросить пользователя перелогиниться |
| 403 | Сообщить пользователю об отсутствии прав |
| 404 | Вернуть пустой результат, не прерывать сессию |
| 429 | Ждать 2 секунды, повторить один раз |
| 500 | Залогировать, вернуть пустой результат, не прерывать сессию |
| timeout | 3 секунды на search запросы, не блокировать сессию если превышено |

Главный принцип: **ошибки в MCP не должны прерывать работу разработчика**. Если база недоступна — Claude продолжает работу без дополнительного контекста.

---

## Версионирование API

Все эндпоинты под `/api/v1/`. При несовместимых изменениях появится `/api/v2/`, старая версия поддерживается минимум 3 месяца.

MCP клиент при старте проверяет совместимость:
```
GET /health
→ { "status": "ok", "api_version": "1.0.0" }
```
