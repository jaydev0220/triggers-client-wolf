FROM debian:trixie-slim
RUN apt-get update && apt-get install -y --no-install-recommends ppp iproute2 nftables && rm -rf /var/lib/apt/lists/*
COPY gateway /gateway
ENTRYPOINT ["sh", "/gateway"]
