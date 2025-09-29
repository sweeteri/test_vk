FROM python:3.9-slim

# Install system dependencies
RUN apt-get update && apt-get install -y \
    postgresql-client \
    cron \
    && rm -rf /var/lib/apt/lists/*

# Set working directory
WORKDIR /app

# Copy requirements and install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY scripts/ ./scripts/
COPY sql/ ./sql/
COPY dashboard/ ./dashboard/

# Initialize database and setup cron
COPY sql/init.sql /docker-entrypoint-initdb.d/
RUN chmod +x /docker-entrypoint-initdb.d/init.sql

# Create cron job file
RUN touch /etc/cron.d/etl-cron

# Give execution rights on the cron job
RUN chmod 0644 /etc/cron.d/etl-cron

# Create the log file to be able to run tail
RUN touch /var/log/cron.log

# Copy startup script
COPY start_cron.sh /start_cron.sh
RUN chmod +x /start_cron.sh

# Start cron and keep container running
CMD ["/start_cron.sh"]