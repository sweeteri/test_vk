@echo off
echo Checking Docker...
docker version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Docker is not running!
    echo Please start Docker Desktop and try again.
    pause
    exit /b 1
)

echo Building and starting ETL project...
docker-compose down
docker-compose build
docker-compose up -d

echo Waiting for services to start...
timeout /t 15 /nobreak

echo Running initial extract...
docker-compose exec etl python scripts/extract.py

echo Running initial transform...
docker-compose exec etl python scripts/transform.py

echo Running linting...
docker-compose run --rm lint

echo Running tests...
docker-compose run --rm tests

echo Setup complete!
echo.
echo Dashboard available at: http://localhost:5000
echo To view logs: docker-compose logs -f
echo.
pause