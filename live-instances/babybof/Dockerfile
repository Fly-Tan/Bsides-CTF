FROM ubuntu:24.04
RUN apt-get update && apt-get install -y --no-install-recommends socat && rm -rf /var/lib/apt/lists/*
RUN useradd -m ctf
WORKDIR /home/ctf
COPY main.c ./
COPY chall .
ARG FLAG=shellmates{local_test_flag}
RUN printf '%s\n' "$FLAG" > /home/ctf/flag.txt
RUN chmod 555 chall 2>/dev/null || true; chmod 444 flag.txt; chown -R root:ctf /home/ctf
USER 1001:1001
EXPOSE 12002
CMD ["socat", "TCP-LISTEN:12002,reuseaddr,fork", "EXEC:/home/ctf/chall,stderr"]
