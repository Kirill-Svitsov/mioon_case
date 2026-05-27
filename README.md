# MIOON Задача-API-дизайн

API сервис для каталога объявлений с поддержкой категорий, фильтрации, гео-поиска, пагинации, мультиязычности и Redis
кеширования.

## Технологии

- Python 3.11
- FastAPI
- PostgreSQL + PostGIS
- Redis
- SQLAlchemy 2.0 (async)
- Alembic
- Docker / Docker Compose
- Pytest

## Функциональность

- 4 категории: real_estate, cars, jobs, electronics
- 12 фильтров (общие + категорийные)
- 3 варианта сортировки (created_at, price, relevance)
- Гео-фильтрация по точке + радиус
- Пагинация (page/per_page)
- Мультиязычность (ru/en/pl) через заголовок Accept-Language
- Redis кеширование (TTL 300 секунд)
- Асинхронная обработка запросов

## Структура проекта

```
mioon_case/
├── app/
│ ├── api/routes/ # API эндпоинты
│ ├── core/ # Конфигурация, исключения
│ ├── db/ # Подключение к БД
│ ├── models/ # SQLAlchemy модели
│ ├── schemas/ # Pydantic схемы
│ ├── services/ # Бизнес-логика, кеш
│ ├── constants.py # Константы
│ └── main.py # Точка входа
├── migrations/ # Alembic миграции
├── tests/ # Тесты
├── docker-compose.yml
├── Dockerfile
├── .env.example
└── Makefile
```

## Быстрый старт

### 1. Клонирование и настройка

```bash
git clone <repository>
cd mioon_case
cp .env.example .env
# Отредактируйте .env при необходимости
```

### 2. Запуск через Docker

```
# Сборка и запуск всех сервисов
docker compose up -d

# Просмотр логов
docker compose logs -f app

# Остановка
docker compose down
```

### 3. Миграции и тестовые данные

##### Применение миграций

```
docker compose exec app alembic upgrade head
```

```
# Заполнение тестовыми данными
docker compose exec app python /app/seed_db.py
```

### 4. Проверка работы

#### Health check

```
curl http://localhost:9191/health
```

#### Поиск объявлений

```
curl "http://localhost:9191/api/v1/search?category=real_estate&page=1&per_page=10" -H "Accept-Language: ru-RU"
```

## API Endpoints

## GET /api/v1/search

Основной эндпоинт поиска.

### Query параметры

| Параметр             | Тип    | Описание                                           |
|----------------------|--------|----------------------------------------------------|
| category             | string | Обязательный. real_estate, cars, jobs, electronics |
| price_min            | float  | Минимальная цена                                   |
| price_max            | float  | Максимальная цена                                  |
| is_negotiable        | bool   | Торг уместен                                       |
| created_from         | string | Дата создания от (ISO 8601)                        |
| created_to           | string | Дата создания до (ISO 8601)                        |
| property_type        | string | Тип недвижимости (apartment, house, land)          |
| rooms_min            | int    | Минимальное количество комнат                      |
| area_m2_min          | float  | Минимальная площадь                                |
| brand                | string | Марка (авто/электроника)                           |
| year_from            | int    | Год выпуска от                                     |
| mileage_km_max       | int    | Максимальный пробег                                |
| experience_years_min | int    | Минимальный опыт работы                            |
| remote               | bool   | Удаленная работа                                   |
| salary_type          | string | Тип оплаты (hourly, monthly)                       |
| condition            | string | Состояние (new, used, refurbished)                 |
| lat                  | float  | Широта для гео-поиска                              |
| lng                  | float  | Долгота для гео-поиска                             |
| radius_km            | float  | Радиус поиска в км (max 500)                       |
| sort_by              | string | Сортировка: created_at, price, relevance           |
| sort_order           | string | asc или desc                                       |
| page                 | int    | Номер страницы (default 1)                         |
| per_page             | int    | Записей на странице (default 20, max 100)          |

#### Пример запроса:

```
curl "http://localhost:9191/api/v1/search?category=real_estate&property_type=apartment&price_max=150000&lat=55.751244&lng=37.618423&radius_km=5&sort_by=price&sort_order=asc&page=1&per_page=20" -H "Accept-Language: ru-RU"
```

#### Пример ответа (200 OK):

```
{
  "success": true,
  "data": [
    {
      "id": "000001",
      "category": "real_estate",
      "title": "Квартира в центре",
      "description": "Просторная квартира с видом на парк",
      "price": 135478.43,
      "currency": "USD",
      "is_negotiable": true,
      "address": "Moscow, Tverskaya str.",
      "created_at": "2026-05-23T16:40:09.304100",
      "updated_at": "2026-05-27T16:40:09.304104",
      "extra_fields": {
        "property_type": "apartment",
        "rooms_min": 3,
        "area_m2_min": 85.5
      }
    }
  ],
  "pagination": {
    "page": 1,
    "per_page": 20,
    "total_items": 50,
    "total_pages": 3,
    "has_next": true,
    "has_prev": false
  },
  "applied_filters": {
    "category": "real_estate",
    "price_max": 150000,
    "property_type": "apartment"
  }
}
```
#### Ошибки (RFC 9457):
```
{
  "type": "/errors/validation-error",
  "title": "Validation Error",
  "status": 400,
  "detail": "radius_km must be between 1 and 500",
  "instance": "/api/v1/search?radius_km=1000"
}
```
## Кеширование

API использует Redis для кеширования результатов поиска.

- TTL кеша: 300 секунд (5 минут)
- Ключ кеша формируется на основе всех параметров запроса и языка
- При одинаковых запросах ответ возвращается из кеша, что ускоряет ответ в 3-5 раз

### Проверка кеша

```bash
# Просмотр ключей в Redis
docker compose exec redis redis-cli -a redis keys "search:*"

# Просмотр TTL конкретного ключа
docker compose exec redis redis-cli -a redis ttl "search:3dd0ceb2116361d9:ru-RU"

# Очистка кеша по категории
docker compose exec redis redis-cli -a redis del "search:*"
```
## Тестирование
```
# Запуск всех тестов
make test-all

# Интеграционные тесты
make test-integration

# Тесты кеша
make test-cache

# Тесты с покрытием
make test-coverage

# Запуск тестов в Docker
make test-docker
```

## Переменные окружения
Создайте файл .env на основе .env.example:
```
# API Configuration
API_V1_STR=/api/v1
PROJECT_NAME=Mioon Catalog API

# PostgreSQL Configuration
POSTGRES_HOST=postgres
POSTGRES_PORT=5432
POSTGRES_USER=postgres
POSTGRES_PASSWORD=postgres
POSTGRES_DB=catalog

# Redis Configuration
REDIS_HOST=redis
REDIS_PORT=6379
REDIS_PASSWORD=redis
REDIS_DB=0

# Cache TTL (seconds)
CACHE_TTL_SEARCH=300
CACHE_TTL_LISTING=600

# Pagination
DEFAULT_PAGE_SIZE=20
MAX_PAGE_SIZE=100

# Security
SECRET_KEY=your-super-secret-key-change-this-in-production-please-12345
ALGORITHM=HS256
```
