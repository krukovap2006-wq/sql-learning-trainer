# SQL-тренажёр — тема 23
Восстановленная реализация по отчёту. Python 3.10+, Docker Compose.
Запуск из этой папки:
```
docker compose up -d --wait
docker compose exec app python app.py
docker compose exec -T app python -m unittest test_core test_postgres -v
docker compose exec -T app python catalog_search.py студентов --compare
docker compose logs backup
```
PostgreSQL доступен на локальном порту 55423. Пароли предназначены для учебного стенда. При первом запуске `schema.sql` создаёт набор данных, а `init.sql` назначает права учебной роли.

## Задания № 9 и № 13

`search.sql` создаёт каталог и индекс GIN по русскому лексическому вектору. Поиск ранжирует выдачу по `ts_rank`. Режим `--compare` сравнивает поиск с `ILIKE`.
Compose запускает PostgreSQL, приложение с проверкой подключения и отдельный контейнер `backup`. Данные базы и готовые архивы находятся в разных постоянных томах. Интервал копирования задаётся переменной `BACKUP_INTERVAL_SECONDS`.
Для параллельной проверки на чистой базе используйте отдельное имя проекта и свободный порт, например `TRAINER_PORT=55424 docker compose -p trainer-demo up -d --build --wait`.

## Задание № 4. Импорт подсказок

Установите зависимости и запустите `python import_hints.py data/hints_valid.csv` на свежем стенде.
Утилита проверяет формат файла, существование упражнения и дубликаты подсказок.
Команда `python import_hints.py data/hints_invalid.csv` после первого импорта должна вернуть код 2 и JSON с причинами.
При нестандартном порте задайте `TRAINER_ADMIN_DSN`. Доступ нужен только к выделенной учебной базе.

Фактические протоколы находятся в `results/`. На PostgreSQL пройдены семь интеграционных тестов, включая проверку всех восьми упражнений. На SQLite пройдены 14 модульных тестов. Исходные измерения `benchmark_results.csv` относятся к SQLite. Фильтр ограничивает учебный диалект SQL.
