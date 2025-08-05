# PantryPal Docker Management Makefile
# Provides convenient commands for building, running, and managing containers

.PHONY: help build build-backend build-frontend build-dev up down logs clean test lint format

# Default target
help:
	@echo "PantryPal Docker Management Commands:"
	@echo ""
	@echo "Building:"
	@echo "  build          - Build all images (backend, frontend)"
	@echo "  build-backend  - Build only backend image"
	@echo "  build-frontend - Build only frontend image"
	@echo "  build-dev      - Build development image with dev dependencies"
	@echo ""
	@echo "Running:"
	@echo "  up             - Start all services (production)"
	@echo "  up-dev         - Start development environment"
	@echo "  down           - Stop all services"
	@echo "  restart        - Restart all services"
	@echo ""
	@echo "Monitoring:"
	@echo "  logs           - Show logs from all services"
	@echo "  logs-backend   - Show backend logs"
	@echo "  logs-frontend  - Show frontend logs"
	@echo "  logs-db        - Show database logs"
	@echo ""
	@echo "Development:"
	@echo "  test           - Run tests in development container"
	@echo "  test-coverage  - Run tests with coverage (80% minimum)"
	@echo "  lint           - Run linting in development container"
	@echo "  format         - Format code in development container"
	@echo "  format-check   - Check code formatting without fixing"
	@echo "  quality-gate   - Run full quality gate (format, lint, typecheck, test)"
	@echo ""
	@echo "Maintenance:"
	@echo "  clean          - Remove all containers, images, and volumes"
	@echo "  clean-volumes  - Remove only volumes"
	@echo "  shell-backend  - Open shell in backend container"
	@echo "  shell-frontend - Open shell in frontend container"
	@echo "  shell-dev      - Open shell in development container"

# Building images
build:
	@echo "Building all PantryPal images..."
	docker build --target backend -t pantrypal-backend:latest .
	docker build --target frontend -t pantrypal-frontend:latest .
	@echo "✅ All images built successfully!"

build-backend:
	@echo "Building backend image..."
	docker build --target backend -t pantrypal-backend:latest .
	@echo "✅ Backend image built successfully!"

build-frontend:
	@echo "Building frontend image..."
	docker build --target frontend -t pantrypal-frontend:latest .
	@echo "✅ Frontend image built successfully!"

build-dev:
	@echo "Building development image..."
	docker build --target development -t pantrypal-dev:latest .
	@echo "✅ Development image built successfully!"

# Running services
up:
	@echo "Starting PantryPal services..."
	docker-compose up -d
	@echo "✅ Services started! Access:"
	@echo "   Frontend: http://localhost:8501"
	@echo "   Backend API: http://localhost:8000"
	@echo "   Database: localhost:5432"

up-dev:
	@echo "Starting PantryPal development environment..."
	docker-compose --profile dev up -d
	@echo "✅ Development services started! Access:"
	@echo "   Frontend: http://localhost:8502"
	@echo "   Backend API: http://localhost:8001"
	@echo "   Database: localhost:5432"

down:
	@echo "Stopping PantryPal services..."
	docker-compose down
	@echo "✅ Services stopped!"

restart:
	@echo "Restarting PantryPal services..."
	docker-compose restart
	@echo "✅ Services restarted!"

# Monitoring
logs:
	@echo "Showing logs from all services..."
	docker-compose logs -f

logs-backend:
	@echo "Showing backend logs..."
	docker-compose logs -f backend

logs-frontend:
	@echo "Showing frontend logs..."
	docker-compose logs -f frontend

logs-db:
	@echo "Showing database logs..."
	docker-compose logs -f postgres

# Development tasks
test:
	@echo "Running tests in development container..."
	docker-compose --profile dev run --rm development poetry run pytest -v

test-coverage:
	@echo "Running tests with coverage (80% minimum required)..."
	docker-compose --profile dev run --rm development poetry run pytest --cov=app --cov-report=term-missing --cov-fail-under=80

lint:
	@echo "Running linting in development container..."
	docker-compose --profile dev run --rm development poetry run flake8 app/ tests/ --max-line-length=88 --extend-ignore=E203,W503
	docker-compose --profile dev run --rm development poetry run mypy app/ --ignore-missing-imports --disallow-untyped-defs

format:
	@echo "Formatting code in development container..."
	docker-compose --profile dev run --rm development poetry run black app/ tests/

format-check:
	@echo "Checking code formatting..."
	docker-compose --profile dev run --rm development poetry run black app/ tests/ --check

quality-gate:
	@echo "🔍 Running Python Quality Gate..."
	@echo "1. Formatting with Black..."
	docker-compose --profile dev run --rm development poetry run black app/ tests/ --check || (docker-compose --profile dev run --rm development poetry run black app/ tests/ && echo "✅ Fixed formatting")
	@echo "2. Linting with flake8..."
	docker-compose --profile dev run --rm development poetry run flake8 app/ tests/ --max-line-length=88 --extend-ignore=E203,W503
	@echo "3. Type checking with MyPy..."
	docker-compose --profile dev run --rm development poetry run mypy app/ --ignore-missing-imports --disallow-untyped-defs
	@echo "4. Running tests with coverage..."
	docker-compose --profile dev run --rm development poetry run pytest --cov=app --cov-report=term-missing --cov-fail-under=80
	@echo "✅ Quality gate passed!"

# Maintenance
clean:
	@echo "Cleaning up all Docker resources..."
	docker-compose down -v --rmi all
	docker system prune -f
	@echo "✅ Cleanup completed!"

clean-volumes:
	@echo "Removing volumes..."
	docker-compose down -v
	@echo "✅ Volumes removed!"

# Shell access
shell-backend:
	@echo "Opening shell in backend container..."
	docker-compose exec backend /bin/bash

shell-frontend:
	@echo "Opening shell in frontend container..."
	docker-compose exec frontend /bin/bash

shell-dev:
	@echo "Opening shell in development container..."
	docker-compose --profile dev exec development /bin/bash

# Health checks
health:
	@echo "Checking service health..."
	@echo "Backend:"
	@curl -f http://localhost:8000/health || echo "❌ Backend not healthy"
	@echo "Frontend:"
	@curl -f http://localhost:8501/_stcore/health || echo "❌ Frontend not healthy"
	@echo "Database:"
	@docker-compose exec postgres pg_isready -U pantrypal || echo "❌ Database not healthy"

# Database management
db-migrate:
	@echo "Running database migrations..."
	docker-compose exec backend poetry run alembic upgrade head

db-reset:
	@echo "Resetting database..."
	docker-compose down -v
	docker-compose up -d postgres
	@echo "Waiting for database to be ready..."
	@sleep 10
	@echo "✅ Database reset completed!"

# Production deployment
deploy:
	@echo "Deploying PantryPal to production..."
	@echo "Building production images..."
	$(MAKE) build
	@echo "Starting production services..."
	docker-compose -f docker-compose.yml -f docker-compose.prod.yml up -d
	@echo "✅ Production deployment completed!"

deploy-prod:
	@echo "Deploying PantryPal to production with Nginx..."
	@echo "Building production images..."
	$(MAKE) build
	@echo "Starting production services with Nginx..."
	docker-compose -f docker-compose.yml -f docker-compose.prod.yml up -d
	@echo "✅ Production deployment with Nginx completed!"

# SSL certificate management
ssl-self-signed:
	@echo "Generating self-signed SSL certificates..."
	mkdir -p nginx/ssl
	openssl req -x509 -nodes -days 365 -newkey rsa:2048 \
		-keyout nginx/ssl/key.pem \
		-out nginx/ssl/cert.pem \
		-subj "/C=US/ST=State/L=City/O=Organization/CN=localhost"
	@echo "✅ Self-signed SSL certificates generated!"

ssl-letsencrypt:
	@echo "Setting up Let's Encrypt certificates..."
	@echo "Please ensure your domain is configured and DNS is pointing to this server"
	@echo "Then run: certbot certonly --standalone -d yourdomain.com"
	@echo "Copy certificates to nginx/ssl/ directory" 