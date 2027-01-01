FROM python:3.12-slim
ENV PYTHONDONTWRITEBYTECODE=1\
    PYTHONNUNBUFFERED=1\
    PIP_NO_CACHE_DIR=1
WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

RUN chmod +x /app/entrypoint.sh \
    && useradd -m appuser \
    && mkdir -p /app/uploads/pfp /app/uploads/items \
    && chown -R appuser:appuser /app

COPY default.png /app/uploads/pfp/default.png
USER appuser

EXPOSE 8000


CMD ["./entrypoint.sh"]
