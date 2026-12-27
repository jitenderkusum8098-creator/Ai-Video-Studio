FROM python:3.11-slim
RUN apt-get update && apt-get install -y --no-install-recommends ffmpeg blender fonts-dejavu-core fonts-noto-core && rm -rf /var/lib/apt/lists/*
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
RUN mkdir -p /tmp/jx_uploads /tmp/jx_outputs
ENV PORT=10000
CMD ["sh", "-c", "uvicorn studio_v2:app --host 0.0.0.0 --port ${PORT:-10000}"]
