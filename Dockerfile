FROM python:3.11-slim
RUN apt-get update && apt-get install -y --no-install-recommends openmpi-bin libopenmpi-dev gcc make \
    && rm -rf /var/lib/apt/lists/*
ENV OMPI_ALLOW_RUN_AS_ROOT=1 OMPI_ALLOW_RUN_AS_ROOT_CONFIRM=1
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
