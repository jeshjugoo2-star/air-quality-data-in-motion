FROM python:3.13-slim
WORKDIR /app

COPY requirements-services.txt .
RUN pip install --no-cache-dir -r requirements-services.txt

COPY api_service.py analysis_service.py ./
EXPOSE 8000 8001