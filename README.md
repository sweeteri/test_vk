# ETL Project: Top Users by Posts

Этот проект реализует ETL пайплайн для получения данных о постах из JSONPlaceholder API и создания витрины топ пользователей по количеству постов.

## Архитектура

- **PostgreSQL** - хранение данных
- **Python скрипты** - ETL процессы
- **Cron** - автоматическое выполнение
- **Flask** - веб-дашборд
- **Docker** - контейнеризация
- **Pytest** - юнит-тестирование
- **Ruff** - линтинг кода

## Конфигурация через переменные окружения

Все настройки проекта можно изменить через переменные окружения:

### Использование файла .env

1. Скопируйте пример конфигурации `example.env` в файл `.env`
2. Отредактируйте `.env` файл под ваши нужды

#### Основные настройки:

**База данных:**
- `DATABASE_URL` - подключение к PostgreSQL
- `POSTGRES_DB` - имя базы данных
- `POSTGRES_USER` - пользователь БД
- `POSTGRES_PASSWORD` - пароль БД

**API:**
- `API_URL` - URL источника данных

**Расписание cron:**
- `EXTRACT_SCHEDULE` - расписание extract скрипта (по умолчанию: каждые 5 минут)
- `TRANSFORM_SCHEDULE` - расписание transform скрипта (по умолчанию: каждые 10 минут)

**Дополнительные настройки:**
- `LOG_LEVEL` - уровень логирования (DEBUG, INFO, WARNING, ERROR)
- `MAX_RETRIES` - количество повторных попыток при ошибках API
- `RETRY_DELAY` - задержка между повторными попытками (в секундах)

## Быстрый старт

### Для Windows:
#### Способ 1: Автоматический запуск
```cmd
run.bat
```
#### Способ 2: Ручной запуск
```cmd
docker-compose up -d
docker-compose exec etl python scripts/extract.py
docker-compose exec etl python scripts/transform.py
```
### Для Linux/mac
#### Способ 1: Автоматический запуск
```bash
chmod +x run.sh test_run.sh

./run.sh
```
#### Способ 2: Ручной запуск
```bash
docker-compose up -d
docker-compose exec etl python scripts/extract.py
docker-compose exec etl python scripts/transform.py
```
### Просмотр результатов
1. Веб-дашборд
Откройте в браузере: http://localhost:5000

Доступные эндпоинты:

- / - главная страница с ссылками

- /top - HTML таблица с топом пользователей

- /top/json - JSON API с данными
2. Прямой доступ к БД
```cmd
docker-compose exec db psql -U etl_user -d etl_db 
```
3. Полезные SQL-запросы:
```sql
-- Топ-5 пользователей по количеству постов
SELECT user_id, posts_cnt, calculated_at 
FROM top_users_by_posts 
ORDER BY posts_cnt DESC 
LIMIT 5;

-- Общее количество загруженных постов
SELECT COUNT(*) as total_posts FROM raw_users_by_posts;
```
###  Структура проекта
```html
etl-project/
├── scripts/           # ETL скрипты
│   ├── extract.py    # Загрузка данных из API
│   └── transform.py  # Преобразование данных
├── sql/              # SQL схемы
│   └── init.sql      # Инициализация БД
├── tests/            # Юнит-тесты
│   └── test_etl.py   # Тесты ETL процессов
├── dashboard/        # Веб-дашборд
│   └── app.py        # Flask приложение
├── docker-compose.yml # Оркестрация сервисов
├── Dockerfile        # Образ для ETL сервиса
├── Dockerfile.dashboard # Образ для дашборда
├── run.bat           # Скрипт запуска для Windows
├── run.sh            # Скрипт запуска для Linux/Mac
├── test_run.bat      # Скрипт тестирования для Windows
└── test_run.sh       # Скрипт тестирования для Linux/Mac
```

### Расписание выполнения
- Extract: каждые 5 минут (загрузка данных из API) - настраивается через EXTRACT_SCHEDULE
- Transform: каждые 10 минут (обновление витрины) - настраивается через TRANSFORM_SCHEDULE

### Тестирование и качество кода
**Для Windows**
```cmd
test_run.bat
```
**Для Linux/Mac**
```bash
./test_run.sh
```
**Отдельные команды (все платформы):**
```bash
# Только линтинг
docker-compose run --rm lint

# Только тесты
docker-compose run --rm tests
```
### Управление сервисами
```cmd
# Просмотр статуса
docker-compose ps

# Просмотр логов
docker-compose logs -f etl
docker-compose logs -f dashboard

# Остановка
docker-compose down

# Перезапуск
docker-compose restart
```
### ETL Процесс
1. Extract (scripts/extract.py)
- Получает данные из JSONPlaceholder API

- Сохраняет в таблицу raw_users_by_posts

- Обработка сетевых ошибок с retry логикой

- Идемпотентность через ON CONFLICT

2. Transform (scripts/transform.py)
- Агрегирует данные по пользователям

- Создает витрину top_users_by_posts

- Сортировка по убыванию количества постов

- Обновление временной метки calculated_at
### Структура данных
#### Исходная таблица: raw_users_by_posts
```sql
user_id     INTEGER
post_id     INTEGER PRIMARY KEY  
title       TEXT
body        TEXT
extracted_at TIMESTAMP
```
#### Выходная витрина: top_users_by_posts
```sql
user_id     INTEGER PRIMARY KEY
posts_cnt   INTEGER
calculated_at TIMESTAMP
```