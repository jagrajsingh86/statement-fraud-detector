FROM python:3.11-slim

# System libs needed by PyMuPDF, opencv-python-headless, and pyzbar
RUN apt-get update && apt-get install -y --no-install-recommends \
      libzbar0 \
      libgl1 \
      libglib2.0-0 \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Install Python deps first for layer caching
COPY backend/requirements.txt ./requirements.txt
RUN pip install --no-cache-dir -r requirements.txt

# Copy backend source only
COPY backend/ ./

# Persistent volume mount target on Railway
ENV DATA_DIR=/data
RUN mkdir -p /data/uploads

EXPOSE 8000

# Railway provides $PORT
CMD ["sh", "-c", "uvicorn main:app --host 0.0.0.0 --port ${PORT:-8000}"]
