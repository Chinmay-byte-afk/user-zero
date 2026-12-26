FROM python:3.12-slim
WORKDIR /app
COPY . .
RUN pip install -r requirements.txt && playwright install --with-deps chromium
CMD uvicorn main:app --host 0.0.0.0 --port ${PORT:-8000}
