# PantryPal Docker Setup

This document describes the Docker setup for PantryPal, an AI-powered meal planning assistant.

## 🏗️ Architecture Overview

The Docker setup uses a multi-stage build approach with optimized layers:

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Base Image    │    │   Backend       │    │   Frontend      │
│   (Dependencies)│    │   (FastAPI)     │    │   (Streamlit)   │
└─────────────────┘    └─────────────────┘    └─────────────────┘
         │                       │                       │
         └───────────────────────┼───────────────────────┘
                                 │
                    ┌─────────────────┐
                    │   Development   │
                    │   (Dev Tools)   │
                    └─────────────────┘
```

## 📁 File Structure

```
pantrypal/
├── Dockerfile              # Multi-stage build for all services
├── Dockerfile.base         # Base image with common dependencies
├── Dockerfile.backend      # Backend-specific build
├── Dockerfile.frontend     # Frontend-specific build
├── docker-compose.yml      # Service orchestration
├── .dockerignore          # Files to exclude from build context
├── Makefile               # Convenient management commands
├── scripts/
│   └── init_db.sql       # Database initialization
└── README-Docker.md      # This file
```

## 🚀 Quick Start

### Prerequisites

- Docker and Docker Compose installed
- Environment variables configured (see `.env.example`)

### Basic Usage

1. **Start all services:**
   ```bash
   make up
   ```

2. **Access the application:**
   - Frontend: http://localhost:8501
   - Backend API: http://localhost:8000
   - Database: localhost:5432

3. **Stop services:**
   ```bash
   make down
   ```

## 🛠️ Build Options

### Production Builds

```bash
# Build all images
make build

# Build specific services
make build-backend
make build-frontend
```

### Development Build

```bash
# Build development image with dev dependencies
make build-dev
```

## 🏃‍♂️ Running Services

### Production Mode

```bash
# Start all services
make up

# View logs
make logs

# Check health
make health
```

### Development Mode

```bash
# Start development environment
make up-dev

# Access development services:
# - Frontend: http://localhost:8502
# - Backend: http://localhost:8001
```

## 🔧 Development Workflow

### Running Tests

```bash
# Run all tests
make test

# Run linting
make lint

# Format code
make format
```

### Shell Access

```bash
# Access backend container
make shell-backend

# Access frontend container
make shell-frontend

# Access development container
make shell-dev
```

## 🗄️ Database Management

### Initialize Database

The database is automatically initialized when the PostgreSQL container starts up using `scripts/init_db.sql`.

### Database Operations

```bash
# Run migrations
make db-migrate

# Reset database
make db-reset
```

## 🔒 Security Features

### Non-Root User

All containers run as non-root user (`pantrypal` with UID/GID 1000):

```dockerfile
RUN groupadd --gid 1000 pantrypal && \
    useradd --uid 1000 --gid pantrypal --shell /bin/bash --create-home pantrypal
```

### Security Best Practices

1. **Non-root execution:** All services run as non-root user
2. **Minimal base image:** Uses `python:3.12-slim` for smaller attack surface
3. **Health checks:** All services have health checks configured
4. **Network isolation:** Services communicate through internal Docker network
5. **Volume permissions:** Proper file permissions for mounted volumes

## 📊 Layer Optimization

### Layer Ordering Strategy

The Dockerfile follows the principle of keeping things that change less frequently in earlier layers:

1. **Base system packages** (apt-get install)
2. **Python dependencies** (poetry install)
3. **Application code** (COPY app/)

### Benefits

- **Faster rebuilds:** Dependencies are cached in separate layers
- **Smaller images:** Multi-stage builds reduce final image size
- **Better caching:** Docker layer cache is utilized effectively

## 🔍 Monitoring and Logs

### Health Checks

All services include health checks:

```dockerfile
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD curl -f http://localhost:8000/health || exit 1
```

### Logging

```bash
# View all logs
make logs

# View specific service logs
make logs-backend
make logs-frontend
make logs-db
```

## 🧹 Maintenance

### Cleanup Commands

```bash
# Remove all containers, images, and volumes
make clean

# Remove only volumes
make clean-volumes
```

### Resource Monitoring

```bash
# Check service health
make health

# View resource usage
docker stats
```

## 🔧 Configuration

### Environment Variables

Create a `.env` file based on `.env.example`:

```bash
cp env.example .env
```

Key environment variables:

- `DATABASE_URL`: PostgreSQL connection string
- `OPENAI_API_KEY`: OpenAI API key for AI features
- `SECRET_KEY`: Application secret key
- `DEBUG`: Enable debug mode
- `ENVIRONMENT`: Environment (development/production)

### Service Configuration

Services can be configured in `docker-compose.yml`:

- **Ports:** Modify exposed ports as needed
- **Volumes:** Adjust volume mounts for data persistence
- **Environment:** Add service-specific environment variables
- **Resources:** Set memory and CPU limits

## 🚀 Production Deployment

### Deployment Steps

1. **Build production images:**
   ```bash
   make build
   ```

2. **Set production environment variables:**
   ```bash
   export ENVIRONMENT=production
   export DEBUG=False
   ```

3. **Deploy:**
   ```bash
   make deploy
   ```

### Production Considerations

- **SSL/TLS:** Use reverse proxy (nginx) for HTTPS
- **Load balancing:** Consider multiple backend instances
- **Monitoring:** Add application monitoring (Prometheus, Grafana)
- **Backup:** Implement database backup strategy
- **Secrets:** Use Docker secrets or external secret management

## 🐛 Troubleshooting

### Common Issues

1. **Port conflicts:**
   ```bash
   # Check what's using the ports
   lsof -i :8000
   lsof -i :8501
   ```

2. **Permission issues:**
   ```bash
   # Fix volume permissions
   sudo chown -R 1000:1000 ./logs ./data
   ```

3. **Database connection issues:**
   ```bash
   # Check database health
   make health
   ```

4. **Build failures:**
   ```bash
   # Clean and rebuild
   make clean
   make build
   ```

### Debug Commands

```bash
# Inspect container
docker-compose exec backend /bin/bash

# View container logs
docker-compose logs backend

# Check container status
docker-compose ps
```

## 📚 Additional Resources

- [Docker Best Practices](https://docs.docker.com/develop/dev-best-practices/)
- [Docker Compose Documentation](https://docs.docker.com/compose/)
- [Multi-stage Builds](https://docs.docker.com/develop/dev-best-practices/multistage-build/)

## 🤝 Contributing

When contributing to the Docker setup:

1. **Test changes:** Run `make test` after modifications
2. **Update documentation:** Keep this README current
3. **Follow security:** Maintain security best practices
4. **Optimize layers:** Keep layer optimization in mind

---

For questions or issues with the Docker setup, please refer to the main project documentation or create an issue in the repository. 