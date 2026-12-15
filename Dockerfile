FROM ubuntu:22.04

RUN apt-get update && \
    apt-get install -y --no-install-recommends \
    python3 fortune-mod fortunes-min cowsay && \
    rm -rf /var/lib/apt/lists/*

ENV PATH="/usr/games:${PATH}"

WORKDIR /app

COPY wisecow.sh server.py /app/

EXPOSE 4499

CMD ["python3", "/app/server.py"]
