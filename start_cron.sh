#!/bin/bash

EXTRACT_SCHEDULE=${EXTRACT_SCHEDULE:-"*/5 * * * *"}
TRANSFORM_SCHEDULE=${TRANSFORM_SCHEDULE:-"*/10 * * * *"}

echo "$EXTRACT_SCHEDULE cd /app && python scripts/extract.py >> /var/log/cron.log 2>&1" > /etc/cron.d/etl-cron
echo "$TRANSFORM_SCHEDULE cd /app && python scripts/transform.py >> /var/log/cron.log 2>&1" >> /etc/cron.d/etl-cron

echo "Configured cron jobs:"
cat /etc/cron.d/etl-cron

cron

tail -f /var/log/cron.log