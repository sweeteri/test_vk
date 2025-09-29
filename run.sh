#!/bin/bash

set -e

echo "Building and starting ETL project..."

if ! docker info > /dev/null 2>&1; then
    echo "ERROR: Docker is not running!"
    echo "Please start Docker Desktop and try again."
    exit 1
fi

echo "Stopping existing containers..."
docker-compose down

echo "Building images..."
docker-compose build

echo "Starting services..."
docker-compose up -d

echo "Waiting for services to start..."
sleep 15

echo "Running initial extract..."
docker-compose exec etl python scripts/extract.py

echo "Running initial transform..."
docker-compose exec etl python scripts/transform.py

echo "Running linting..."
docker-compose run --rm lint

echo "Running tests..."
docker-compose run --rm tests

echo ""
echo "Setup complete!"
echo ""
echo "Dashboard available at: http://localhost:5000"
echo "To view logs: docker-compose logs -f"
echo "To stop: docker-compose down"