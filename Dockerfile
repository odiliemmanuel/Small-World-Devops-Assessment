FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1


WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .


RUN addgroup --system appgroup \
    && adduser --system --ingroup appgroup appuser \
    && mkdir -p /app/db \
    && chown -R appuser:appgroup /app/db

USER appuser
USER appuser


CMD ["gunicorn", "core.wsgi:application", "--bind", "0.0.0.0:8000"]