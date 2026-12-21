FROM python:3.12-slim
RUN apt-get update && apt-get install -y --no-install-recommends socat && rm -rf /var/lib/apt/lists/*
WORKDIR /app
COPY server.py .
ENV FLAG=shellmates{local_test_four_of_a_kind_flag}
EXPOSE 11337
CMD ["socat", "TCP-LISTEN:11337,reuseaddr,fork", "EXEC:python3 -u server.py,stderr"]
