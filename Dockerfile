FROM node:22-alpine AS css
WORKDIR /build
COPY package.json package-lock.json tailwind.config.cjs ./
RUN npm ci --ignore-scripts --no-audit --no-fund
COPY frontend.html.html ./
COPY frontend ./frontend
RUN npm run build:css

FROM python:3.12-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 PYTHONPATH=/app/backend ENVIRONMENT=production
WORKDIR /app
COPY backend/requirements-linux-py312.lock /tmp/requirements.lock
RUN pip install --no-cache-dir --require-hashes -r /tmp/requirements.lock && rm /tmp/requirements.lock \
    && useradd --create-home --uid 10001 appuser
COPY backend/app ./backend/app
COPY backend/alembic ./backend/alembic
COPY backend/alembic.ini ./backend/alembic.ini
COPY frontend.html.html ./
COPY frontend ./frontend
COPY --from=css /build/frontend/assets/udyam.css ./frontend/assets/udyam.css
COPY deploy/start-production.sh ./deploy/start-production.sh
USER appuser
CMD ["sh", "deploy/start-production.sh"]
