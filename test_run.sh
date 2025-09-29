#!/bin/bash

set -e

echo "Running quality checks..."

echo "1. Running linter..."
docker-compose run --rm lint

echo "2. Running tests..."
docker-compose run --rm tests