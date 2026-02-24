# B2B WhatsApp Campaign Manager - Backend (FastAPI)
# Python 3.12 slim image
FROM python:3.12-slim

WORKDIR /app

# Install dependencies (no dev deps)
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Application code
COPY . .

# Default: run uvicorn (overridden in compose to run migrations first)
EXPOSE 8000
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
