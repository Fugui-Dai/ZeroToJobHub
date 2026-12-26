FROM python:3.14-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    LANG=C.UTF-8

RUN groupadd -r app && useradd -r -g app -u 10001 app

WORKDIR /app
COPY --chown=app:app app.py .

USER app
EXPOSE 8000

HEALTHCHECK --interval=10s --timeout=3s --retries=3 \
  CMD ["python", "-c", "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/health', timeout=2)"]

# Exec 数组格式确保 python 为 PID 1，直接响应 SIGTERM 优雅停机！
CMD ["python", "app.py"]
