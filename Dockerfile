FROM python:3.12-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY calculator_service ./calculator_service

USER 10001
EXPOSE 8000

CMD ["uvicorn", "calculator_service.main:app", "--host", "0.0.0.0", "--port", "8000"]
