FROM python:3.10-slim

RUN apt-get update && apt-get install -y \
    ffmpeg \
    curl \
    git \
    espeak-ng \
    && rm -rf /var/lib/apt/lists/*

RUN pip install piper-tts

COPY requirements.txt /app/requirements.txt

RUN pip install --no-cache-dir -r /app/requirements.txt

WORKDIR /app

COPY server.py /app/server.py
COPY voices /app/voices
COPY static /app/static

EXPOSE 5000

CMD ["python", "server.py"]
