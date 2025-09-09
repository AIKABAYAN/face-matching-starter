FROM python:3.9-slim

RUN apt-get update && apt-get install -y \
    libglib2.0-0 libsm6 libxext6 libxrender-dev libgomp1 libgtk-3-0 \
    build-essential cmake && rm -rf /var/lib/apt/lists/*

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY src ./src
COPY api ./api
COPY logging_config.json ./

# runtime dirs
RUN mkdir -p /app/data /app/matched /app/logs /app/progress /app/exports /app/thumbnails \
             /app/face_crops /app/annotated /app/comparisons /app/query_images /app/charts

EXPOSE 8000
CMD ["uvicorn", "api.main:app", "--host", "0.0.0.0", "--port", "8000"]
