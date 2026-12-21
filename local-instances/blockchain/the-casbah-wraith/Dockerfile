FROM ghcr.io/foundry-rs/foundry:latest
WORKDIR /app
COPY foundry.toml .
COPY src ./src
COPY run.sh ./run.sh
RUN chmod +x run.sh && forge build
EXPOSE 8545
CMD ["./run.sh"]
