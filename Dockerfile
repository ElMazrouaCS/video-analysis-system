# Base Image
FROM python:3.10-slim

# Environment variables (Disable .pyc files/ Logs appear immediately/ Add app folder to Python path)
ENV PYTHONDONTWRITEBYTECODE=1 
ENV PYTHONUNBUFFERED=1         
ENV PYTHONPATH=/app            

# System dependencies
RUN apt-get update && apt-get install -y \
    libgl1 \
    libglib2.0-0 \
    libsm6 \
    libxext6 \
    libxrender-dev \
    && rm -rf /var/lib/apt/lists/*

# Working directory
WORKDIR /app

# Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY app/ ./app/

# Create necessary folders
RUN mkdir -p videos outputs

# Expose port
EXPOSE 8000

# Start command
CMD ["python", "-m", "uvicorn", "app.api.main:app", "--host", "0.0.0.0", "--port", "8000"]
