.PHONY: help build up down restart logs clean test

help:
	@echo "Data Mesh - Available Commands:"
	@echo "  make build      - Build all Docker images"
	@echo "  make up         - Start all services"
	@echo "  make down       - Stop all services"
	@echo "  make restart    - Restart all services"
	@echo "  make logs       - View logs from all services"
	@echo "  make clean      - Stop services and remove volumes"
	@echo "  make test       - Run API tests"
	@echo "  make status     - Show status of all services"
	@echo ""
	@echo "Service-specific logs:"
	@echo "  make logs-sales      - Sales service logs"
	@echo "  make logs-marketing  - Marketing service logs"
	@echo "  make logs-catalog    - Catalog service logs"
	@echo "  make logs-gateway    - Gateway service logs"

build:
	docker-compose build

up:
	docker-compose up -d
	@echo "Waiting for services to start..."
	@sleep 10
	@echo "Services are starting. Check status with: make status"

down:
	docker-compose down

restart:
	docker-compose restart

logs:
	docker-compose logs -f

logs-sales:
	docker-compose logs -f sales-data-product

logs-marketing:
	docker-compose logs -f marketing-data-product

logs-catalog:
	docker-compose logs -f data-catalog

logs-gateway:
	docker-compose logs -f api-gateway

clean:
	docker-compose down -v
	@echo "All services stopped and volumes removed"

test:
	@chmod +x test-api.sh
	@./test-api.sh

status:
	@docker-compose ps
	@echo ""
	@echo "Gateway health check:"
	@curl -s http://localhost:8080/health | python3 -m json.tool 2>/dev/null || echo "Gateway not ready yet"

