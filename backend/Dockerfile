FROM python:3.11-slim

# System libs needed by pyzbar and opencv-python-headless.
# We intentionally do NOT install libgl1 — opencv-python-headless skips libGL,
# which avoids pulling in ~100MB of mesa/libdrm/libllvm drivers.
RUN apt-get update && apt-get install -y --no-install-recommends \
      libzbar0 \
      libglib2.0-0 \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Install Python deps first for layer caching
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy backend source
COPY . .

# Persistent volume mount target on Railway
ENV DATA_DIR=/data
RUN mkdir -p /data/uploads

EXPOSE 8000

# Railway provides $PORT
CMD ["sh", "-c", "uvicorn main:app --host 0.0.0.0 --port ${PORT:-8000}"]
