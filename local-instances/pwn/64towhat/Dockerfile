FROM debian:bookworm-slim
RUN apt-get update && apt-get install -y --no-install-recommends gcc socat && rm -rf /var/lib/apt/lists/*
WORKDIR /app
COPY main.c flag.txt ./
RUN gcc -O0 -fno-stack-protector -no-pie -o challenge main.c
EXPOSE 11443
CMD ["socat", "TCP-LISTEN:11443,reuseaddr,fork", "EXEC:./challenge,stderr"]
