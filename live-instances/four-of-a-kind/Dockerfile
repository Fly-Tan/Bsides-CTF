FROM python:3.12-slim
RUN apt-get update && apt-get install -y --no-install-recommends socat \
    && rm -rf /var/lib/apt/lists/*
WORKDIR /app
COPY server.py ./
ENV FLAG=shellmates{local_test_flag}
ENV PYTHONUNBUFFERED=1
EXPOSE 11103
CMD ["socat", "TCP-LISTEN:11103,reuseaddr,fork", "EXEC:python3 -u /app/server.py"]
