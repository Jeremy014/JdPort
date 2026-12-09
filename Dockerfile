FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
ENV PYTHONUNBUFFERED=1
CMD gunicorn -w 1 --worker-class gthread --threads 8 -b 0.0.0.0:${PORT:-7860} app:app
