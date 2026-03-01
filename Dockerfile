# Use a lightweight Python image
FROM python:3.10-slim

# Install PHP and SQLite (required for WordPress to run)
RUN apt-get update && apt-get install -y \
    php \
    php-sqlite3 \
    php-curl \
    php-mbstring \
    php-xml \
    sqlite3 \
    && rm -rf /var/lib/apt/lists/*

# Set working directory
WORKDIR /app

# Copy project files
COPY . .

# Install Python dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Create folders for projects
RUN mkdir -p /app/projects

# Expose the port Railway provides
EXPOSE 8080

# Start the Flask App
CMD ["python", "app.py"]