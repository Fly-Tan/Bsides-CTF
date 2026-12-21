FROM ubuntu:24.04
RUN apt-get update && apt-get install -y --no-install-recommends socat && rm -rf /var/lib/apt/lists/*
RUN useradd -m ctf
WORKDIR /home/ctf
COPY main.c ./
COPY chall ld-linux-x86-64.so.2 libc.so.6 ./
ARG FLAG=shellmates{local_test_flag}
RUN printf '%s\n' "$FLAG" > /home/ctf/flag.txt
RUN chmod +x ld-linux-x86-64.so.2; chmod 755 chall; chmod 444 flag.txt; chown -R root:ctf /home/ctf
USER 1001:1001
EXPOSE 11405
# The binary uses the bundled glibc 2.23 loader (PT_INTERP ./ld-linux-x86-64.so.2)
CMD ["socat", "TCP-LISTEN:11405,reuseaddr,fork", "EXEC:/home/ctf/ld-linux-x86-64.so.2 /home/ctf/chall,stderr"]
