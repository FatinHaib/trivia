FROM python:3.10-slim

WORKDIR /app

COPY telegram-bot/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY telegram-bot/app ./app
COPY shared ./shared

CMD ["python", "-u", "app/main.py"]
