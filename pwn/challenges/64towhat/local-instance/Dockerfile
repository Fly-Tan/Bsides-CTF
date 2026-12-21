FROM debian:bookworm-slim
RUN apt-get update && apt-get install -y --no-install-recommends gcc libc6-dev socat && rm -rf /var/lib/apt/lists/*
WORKDIR /app
COPY main.c flag.txt ./
# Build as PIE: the challenge mmaps shellcode at a fixed 0x40404000 with MAP_FIXED.
# A non-PIE binary is loaded at 0x400000 and its data segment overlaps that address,
# so the mmap silently clobbers the binary's own memory. PIE keeps 0x40404000 free.
RUN gcc -O2 -fno-stack-protector -o challenge main.c
EXPOSE 11443
CMD ["socat", "TCP-LISTEN:11443,reuseaddr,fork", "EXEC:./challenge,stderr"]
