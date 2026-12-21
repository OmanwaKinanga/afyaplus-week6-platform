# Slim base keeps the image small
FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

# Dependencies first: this layer is cached until requirements.txt changes
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# App code last, so code edits do not reinstall dependencies
COPY api/ api/
COPY agent/ agent/
COPY mcp_server/ mcp_server/
COPY clinics.json .

# Run as a normal user, not root
RUN useradd --create-home afya && mkdir -p logs && chown -R afya /app
USER afya

EXPOSE 8000
HEALTHCHECK --interval=30s --timeout=3s CMD python -c "import urllib.request;urllib.request.urlopen('http://localhost:8000/health')"

# Secrets (OPENAI_API_KEY, JWT_SECRET) are NOT baked in. Pass them at run time with --env-file .env
CMD ["uvicorn", "api.main:app", "--host", "0.0.0.0", "--port", "8000"]
