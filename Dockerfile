FROM python:3.12-slim
WORKDIR /trainer
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY app.py core.py catalog_search.py test_core.py test_postgres.py schema.sql ./
CMD ["sleep", "infinity"]
