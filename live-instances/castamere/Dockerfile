FROM python:3.12-slim
RUN apt-get update && apt-get install -y --no-install-recommends socat \
    && rm -rf /var/lib/apt/lists/* \
    && pip install --no-cache-dir pycryptodome
WORKDIR /app
COPY server.py ./
ARG FLAG=shellmates{local_test_flag}
RUN printf '%s\n' "$FLAG" > /app/flag.txt
ENV PYTHONUNBUFFERED=1
EXPOSE 6767
CMD ["socat", "TCP-LISTEN:6767,reuseaddr,fork", "EXEC:python3 -u /app/server.py"]
