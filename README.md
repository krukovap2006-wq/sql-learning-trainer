# SQL-тренажёр — тема 23
Восстановленная реализация по отчёту. Python 3.10+, Docker Compose.
Запуск из этой папки:
```
docker compose up -d --wait
python -m pip install -r requirements.txt
python app.py
python -m unittest test_core -v
python -m unittest test_postgres -v
python benchmark.py
```
PostgreSQL доступен на локальном порту 55423. Пароли предназначены для учебного стенда. При первом запуске `schema.sql` создаёт набор данных, а `init.sql` назначает права учебной роли.

Фактические протоколы находятся в `results/`. На PostgreSQL пройдены семь интеграционных тестов, включая проверку всех восьми упражнений. На SQLite пройдены 14 модульных тестов. Исходные измерения `benchmark_results.csv` относятся к SQLite. Фильтр ограничивает учебный диалект SQL.
