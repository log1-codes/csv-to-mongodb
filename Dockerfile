FROM python:3.11-slim

WORKDIR /app

# Copy requirements and install dependencies
COPY code/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY code/ ./code/
COPY text.txt .

# Data folder will be mounted as volume
RUN mkdir -p Data

CMD ["python", "code/main.py"]
