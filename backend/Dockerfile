FROM python:3.13-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 UV_NO_CACHE=1
WORKDIR /app
RUN pip install --no-cache-dir uv==0.14.0
COPY pyproject.toml uv.lock ./
RUN uv sync --locked --no-dev
COPY codesentinel_api ./codesentinel_api
COPY migrations ./migrations
COPY alembic.ini ./
RUN useradd --uid 10001 --create-home codesentinel
USER codesentinel
ENV PATH="/app/.venv/bin:$PATH"
CMD ["uvicorn", "codesentinel_api.main:app", "--host", "0.0.0.0", "--port", "8000", "--no-access-log"]
