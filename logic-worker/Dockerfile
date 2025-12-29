FROM python:3.10-slim

WORKDIR /app

# Install Python packages
COPY logic-worker/requirements.txt /app/
RUN pip install --no-cache-dir -r requirements.txt

# Copy worker application files (THIS is the important part)
COPY logic-worker/app/ /app/
COPY shared/ /app/shared/

CMD ["python", "-u", "main.py"]
