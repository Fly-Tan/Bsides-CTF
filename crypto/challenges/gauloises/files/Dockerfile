FROM python:3.12-slim

RUN apt-get update && apt-get install -y --no-install-recommends socat \
    && rm -rf /var/lib/apt/lists/* \
    && pip install --no-cache-dir pycryptodome

WORKDIR /app
COPY server.py flag.txt ./

EXPOSE 1337
CMD ["socat", "TCP-LISTEN:1732,reuseaddr,fork", "EXEC:python3 -u server.py,stderr"]
