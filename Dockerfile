FROM python:3.11-slim
WORKDIR /srv
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
CMD ["sh", "-c", "python scripts/seed.py && python -c 'from app.tools import index; index()' && uvicorn app.main:app --host 0.0.0.0"]
