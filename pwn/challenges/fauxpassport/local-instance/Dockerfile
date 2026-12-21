FROM ubuntu:18.04
RUN apt-get update && apt-get install -y --no-install-recommends gcc socat libc6-dev && rm -rf /var/lib/apt/lists/*
WORKDIR /app
COPY main.c flag.txt ./
RUN gcc -O0 -fno-stack-protector -no-pie -o challenge main.c
EXPOSE 11405
CMD ["socat", "TCP-LISTEN:11405,reuseaddr,fork", "EXEC:./challenge,stderr"]
