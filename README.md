# Notification Service

Асинхронный REST API сервис для отправки уведомлений. 

## Архитектура и принятые решения

При проектировании сервиса пришлось отойти от стека Celery + Redis в пользу более легковесного и надежного для MVP решения.

1. Database-backed Queue (очередь на базе БД):
   Вместо использования внешнего брокера сообщений (Redis/RabbitMQ), роль очереди выполняет сама реляционная база данных. Воркер работает по паттерну Polling (периодический опрос БД). Такое решение гарантирует, что задачи не потеряются при падении процесса воркера (в отличие от in-memory очередей). При росте нагрузки и появлении нескольких воркеров для предотвращения дублирования отправки в SQL-запрос выборки задачи достаточно добавить конструкцию `SELECT ... FOR UPDATE SKIP LOCKED`.
2. В качестве первичного ключа (`id`) используется UUID. Это защищает API от уязвимости, когда злоумышленник может просто перебирать ID (`/1`, `/2`), чтобы спарсить чужие уведомления.
3. Для локальной разработки используется SQLite, что позволяет запустить проект и прогнать тесты одной командой без поднятия контейнеров. Для production-среды в `docker-compose.yml` настроен полноценный PostgreSQL.

## Структура проекта

```text
notification-service/
├── app/                   # Основной код приложения (Flask)
│   ├── api/               # Эндпоинты (Blueprints)
│   ├── utils/             # Валидаторы и хелперы
│   ├── models.py          # SQLAlchemy модели
│   └── extensions.py      # Инициализация db
├── tests/                 # Pytest юнит-тесты
├── worker.py              # Скрипт запуска фонового воркера
├── run.py                 # Скрипт запуска Flask API
├── docker-compose.yml     # Контейнеризация
├── Dockerfile
└── requirements.txt
```

## Запуск
Вариант 1: Локально (используется SQLite, база данных создастся автоматически при первом запуске).

1. Установить зависимости
``` bash
pip install -r requirements.txt
```

2. Запустить API-сервер (в первом терминале):
``` bash
python run.py
```

3. Запустить воркера для обработки очереди (во втором терминале):
``` bash
python worker.py
```

Вариант 2: Docker Compose
``` bash
docker-compose up --build
```
Сервис будет доступен на http://localhost:5007

## Тестирование
Были сделаны юнит-тесты (валидация, API эндпоинты, логика воркера).
Для запуска:

``` bash
pytest tests/ -v
```

## Примеры с curl:
1. Создание уведомления

POST /notifications
#### Пример для Email:
``` bash
curl -X POST http://127.0.0.1:5000/api/v1/notifications \
     -H "Content-Type: application/json" \
     -d '{
           "type": "email",
           "recipient": "intern@company.com",
           "subject": "Тестовое задание",
           "message": "Привет, это тест!"
         }'
```

#### Пример для SMS
``` bash
curl -X POST http://127.0.0.1:5000/api/v1/notifications \
     -H "Content-Type: application/json" \
     -d '{
           "type": "sms",
           "recipient": "+79991234567",
           "message": "Ваш код: 1234"
         }'
```

#### Ответ (201 Created):
``` json
{
  "id": "8cc0a67e-a043-49fd-86d8-4b1afb4f6fc7",
  "status": "queued"
}
```

2. Получение статуса уведомления

#### GET /notifications/<id>
``` bash
curl http://127.0.0.1:5000/api/v1/notifications/8cc0a67e-a043-49fd-86d8-4b1afb4f6fc7
```

#### Ответ (200 OK):
``` json
{
  "id": "8cc0a67e-a043-49fd-86d8-4b1afb4f6fc7",
  "status": "sent",
  "error": null
}
```

3. Список уведомлений (с пагинацией и фильтрами)

#### GET /notifications?status=sent&limit=10&offset=0
``` bash
curl "http://127.0.0.1:5000/api/v1/notifications?status=sent&limit=10&offset=0"
```

#### Ответ (200 OK):
``` json
{
  "items": [
    {
      "created_at": "2026-05-24T10:50:04.638136",
      "error_text": null,
      "id": "8cc0a67e-a043-49fd-86d8-4b1afb4f6fc7",
      "message": "Hello",
      "recipient": "test@example.com",
      "status": "sent",
      "subject": "Test",
      "type": "email",
      "updated_at": "2026-05-24T10:55:07.719228"
    }
  ],
  "limit": 10,
  "offset": 0,
  "total": 1
}
```

## Переменные окружения
Пример конфигурации находится в файле .env.example.
Основные параметры:
* `SECRET_KEY` — ключ для сессий Flask.
* `DATABASE_URL` — строка подключения к БД (по умолчанию sqlite:///notifications.db для локальной разработки).

