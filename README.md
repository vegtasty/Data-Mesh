# Data Mesh Architecture

This project implements a data mesh architecture with two departments (Sales and Marketing), each owning their own data products.

## Architecture Overview

```
┌─────────────────┐
│  API Gateway    │ :8080
└────────┬────────┘
         │
    ┌────┴────┬─────────────┬──────────────┐
    │         │             │              │
┌───▼────┐ ┌─▼──────┐ ┌───▼────────┐ ┌──▼─────────┐
│ Sales  │ │Marketing│ │   Data     │ │  Catalog   │
│  API   │ │   API   │ │  Catalog   │ │     DB     │
│ :5001  │ │  :5002  │ │   :5003    │ │            │
└───┬────┘ └─┬───────┘ └────────────┘ └────────────┘
    │        │
┌───▼────┐ ┌─▼──────┐
│Sales DB│ │Marketing│
│ :5432  │ │   DB    │
└────────┘ │  :5433  │
           └─────────┘
```

## Components

### 1. Sales Department Data Product
- **Database**: PostgreSQL with customer orders and revenue data
- **API**: REST API for querying sales metrics
- **Port**: 5001

### 2. Marketing Department Data Product
- **Database**: PostgreSQL with campaign and customer engagement data
- **API**: REST API for querying marketing metrics
- **Port**: 5002

### 3. Data Catalog
- Central registry of all data products
- Metadata management
- **Port**: 5003

### 4. API Gateway
- Single entry point for all data mesh services
- Request routing
- Dynamic route discovery from Data Catalog
- Route caching for performance (5-minute TTL)
- **Port**: 8080

## Getting Started

### Prerequisites
- Docker
- Docker Compose

### Running the Data Mesh

1. **Start all services**:
   ```bash
   docker-compose up --build
   ```

2. **Stop all services**:
   ```bash
   docker-compose down
   ```

3. **Stop and remove volumes** (clean slate):
   ```bash
   docker-compose down -v
   ```

## API Endpoints

### Via API Gateway (port 8080)

#### Sales Data Product
- `GET /sales/orders` - Get all orders
- `GET /sales/orders/{id}` - Get specific order
- `GET /sales/revenue` - Get revenue summary
- `GET /sales/health` - Health check

#### Marketing Data Product
- `GET /marketing/campaigns` - Get all campaigns
- `GET /marketing/campaigns/{id}` - Get specific campaign
- `GET /marketing/engagement` - Get engagement metrics
- `GET /marketing/health` - Health check

#### Data Catalog
- `GET /catalog/products` - List all data products
- `GET /catalog/products/{name}` - Get specific data product details
- `POST /catalog/products` - Register a new data product
- `GET /catalog/routes` - Get routing information for gateway
- `GET /catalog/departments` - List all departments
- `GET /catalog/search?q={keyword}` - Search data products

#### Gateway Management
- `POST /refresh-routes` - Force refresh of cached routes from catalog

## Direct Access (Development)

- Sales API: http://localhost:5001
- Marketing API: http://localhost:5002
- Data Catalog: http://localhost:5003
- Sales DB: localhost:5432
- Marketing DB: localhost:5433
- Catalog DB: localhost:5434

## Data Mesh Principles Implemented

1. **Domain-Oriented Decentralized Data Ownership**: Each department owns and manages their data
2. **Data as a Product**: Each data product has its own API, database, and lifecycle
3. **Self-Serve Data Infrastructure**: Standardized Docker containers and APIs
4. **Federated Computational Governance**: Central catalog tracks all data products

## Sample Queries

### Get Sales Orders
```bash
curl http://localhost:8080/sales/orders
```

### Get Marketing Campaigns
```bash
curl http://localhost:8080/marketing/campaigns
```

### List All Data Products
```bash
curl http://localhost:8080/catalog/products
```

## Development

Each data product can be developed independently. The structure follows:
- `departments/{dept}/data-product/` - API code
- `departments/{dept}/init-db/` - Database initialization scripts

## Technology Stack

- **Databases**: PostgreSQL 15
- **APIs**: Python Flask
- **Containerization**: Docker & Docker Compose
- **API Gateway**: Python Flask

