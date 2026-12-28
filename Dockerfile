# Берём только исполняемый файл Node.js. Пакетов npm у рендера нет.
FROM node:22-bookworm-slim AS node
FROM python:3.12-slim-trixie
COPY --from=node /usr/local/bin/node /usr/local/bin/node
RUN apt-get update && apt-get install -y --no-install-recommends ffmpeg libstdc++6 \
    && rm -rf /var/lib/apt/lists/* && node --version && ffprobe -version
WORKDIR /studio
COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt
COPY studio/ studio/
COPY lib/ lib/
COPY format.json NOTICE.md ./
COPY prompts/ prompts/
COPY assets/ assets/
COPY examples/ examples/
# Для записи результатов достаточно прав на два каталога.
RUN mkdir out .work && chmod 1777 out .work
ENV PYTHONDONTWRITEBYTECODE=1
USER 10001:10001
ENTRYPOINT ["python", "-m", "studio"]
CMD ["render", "examples/ru"]
