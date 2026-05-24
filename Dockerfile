# 1. The Base Image (Here is Python!)
FROM python:3.11-slim

# 2. System Settings
ENV PYTHONUNBUFFERED=1

# 3. Set the working directory inside the container
WORKDIR /app

# 4. Install System Dependencies (Needed for Machine Learning libraries)
RUN apt-get update && apt-get install -y \
    build-essential \
    libgomp1 \
    && rm -rf /var/lib/apt/lists/*

# 5. Install Python Libraries
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 6. Copy your actual code into the container
COPY . .