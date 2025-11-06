# Data Mesh Architecture Diagram

## High-Level Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                         API GATEWAY                              │
│                      (Port 8080)                                 │
│                                                                  │
│  Single entry point for all data mesh services                  │
│  - Request routing                                               │
│  - Service discovery                                             │
│  - Health monitoring                                             │
└──────────────┬────────────────┬───────────────┬─────────────────┘
               │                │               │
               ▼                ▼               ▼
    ┌──────────────┐ ┌──────────────┐ ┌──────────────┐
    │   SALES      │ │  MARKETING   │ │    DATA      │
    │ DEPARTMENT   │ │  DEPARTMENT  │ │   CATALOG    │
    │              │ │              │ │              │
    │ Data Product │ │ Data Product │ │   Service    │
    └──────┬───────┘ └──────┬───────┘ └──────┬───────┘
           │                │                │
           ▼                ▼                ▼
    ┌──────────┐     ┌──────────┐     ┌──────────┐
    │ Sales DB │     │Marketing │     │ Catalog  │
    │          │     │   DB     │     │    DB    │
    │PostgreSQL│     │PostgreSQL│     │PostgreSQL│
    └──────────┘     └──────────┘     └──────────┘
```

## Detailed Component View

### API Gateway (Port 8080)

The API Gateway serves as the single entry point for all Data Mesh services and implements dynamic service discovery:

```
┌────────────────────────────────────────────┐
│        API Gateway                          │
│                                            │
│  Dynamic Route Discovery:                  │
│  • Fetches routes from Data Catalog       │
│  • Caches routes (5-minute TTL)           │
│  • Auto-discovers new services            │
│                                            │
│  Core Functions:                           │
│  • Request routing                         │
│  • Health monitoring                       │
│  • Service aggregation                     │
│  • Cache management                        │
│                                            │
│  Special Endpoints:                        │
│  • GET  /                                  │
│  • GET  /health                            │
│  • POST /refresh-routes                    │
└─────────────┬──────────────────────────────┘
              │
              ▼
    ┌─────────────────┐
    │  Data Catalog   │
    │  /routes API    │
    └─────────────────┘
```

### Sales Department Data Product (Port 5001)
```
┌────────────────────────────────────────────┐
│        Sales Data Product API               │
│                                            │
│  Endpoints:                                │
│  • GET  /orders                            │
│  • GET  /orders/{id}                       │
│  • GET  /revenue                           │
│  • GET  /customers/{id}/orders             │
│  • GET  /health                            │
│                                            │
│  Technologies:                             │
│  • Python Flask                            │
│  • PostgreSQL                              │
│                                            │
│  Data Schema:                              │
│  • orders (customer_id, order_date,        │
│    status, total_amount, product_name)     │
└─────────────┬──────────────────────────────┘
              │
              ▼
┌────────────────────────────────────────────┐
│         Sales Database                      │
│                                            │
│  • 20+ sample orders                       │
│  • Customer transaction history            │
│  • Revenue metrics                         │
│  • Order status tracking                   │
└────────────────────────────────────────────┘
```

### Marketing Department Data Product (Port 5002)
```
┌────────────────────────────────────────────┐
│     Marketing Data Product API              │
│                                            │
│  Endpoints:                                │
│  • GET  /campaigns                         │
│  • GET  /campaigns/{id}                    │
│  • GET  /engagement                        │
│  • GET  /customers/{id}/engagement         │
│  • GET  /channels/performance              │
│  • GET  /health                            │
│                                            │
│  Technologies:                             │
│  • Python Flask                            │
│  • PostgreSQL                              │
│                                            │
│  Data Schema:                              │
│  • campaigns (name, channel, budget,       │
│    start_date, end_date, status)           │
│  • customer_engagement (campaign_id,       │
│    customer_id, action_type, date)         │
└─────────────┬──────────────────────────────┘
              │
              ▼
┌────────────────────────────────────────────┐
│       Marketing Database                    │
│                                            │
│  • 10 marketing campaigns                  │
│  • Customer engagement tracking            │
│  • Multi-channel performance data          │
│  • Conversion metrics                      │
└────────────────────────────────────────────┘
```

### Data Catalog Service (Port 5003)
```
┌────────────────────────────────────────────┐
│        Data Catalog API                     │
│                                            │
│  Endpoints:                                │
│  • GET  /products                          │
│  • GET  /products/{name}                   │
│  • POST /products                          │
│  • GET  /departments                       │
│  • GET  /search?q={keyword}                │
│  • GET  /routes                            │
│  • GET  /health                            │
│                                            │
│  Purpose:                                  │
│  • Data product registry                   │
│  • Metadata management                     │
│  • Schema versioning                       │
│  • Discovery service                       │
│  • Dynamic routing information             │
└─────────────┬──────────────────────────────┘
              │
              ▼
┌────────────────────────────────────────────┐
│        Catalog Database                     │
│                                            │
│  • Data product metadata                   │
│  • Schema definitions (JSON)               │
│  • Department information                  │
│  • API endpoint registry                   │
└────────────────────────────────────────────┘
```

## Data Mesh Principles

### 1. Domain-Oriented Decentralized Data Ownership
- **Sales Department** owns and manages sales data
- **Marketing Department** owns and manages marketing data
- Each department has full autonomy over their data

### 2. Data as a Product
Each data product provides:
- **API Interface**: RESTful endpoints
- **Data Quality**: Sample data with referential integrity
- **Documentation**: Schema definitions in catalog
- **SLA**: Health check endpoints for monitoring

### 3. Self-Serve Data Infrastructure
- **Standardized Stack**: All services use Python Flask + PostgreSQL
- **Docker Containers**: Easy deployment and scaling
- **API Gateway**: Unified access point
- **Data Catalog**: Self-service discovery

### 4. Federated Computational Governance
- **Central Catalog**: Tracks all data products
- **Consistent Patterns**: Standardized API design
- **Health Monitoring**: Centralized health checks
- **Schema Management**: Version-controlled schemas

## Network Architecture

```
┌───────────────────────────────────────────────────────────┐
│                   Docker Bridge Network                    │
│                   (datamesh-network)                       │
│                                                           │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐ │
│  │ Gateway  │  │  Sales   │  │Marketing │  │ Catalog  │ │
│  │  :8080   │  │  :5001   │  │  :5002   │  │  :5003   │ │
│  └──────────┘  └──────────┘  └──────────┘  └──────────┘ │
│                                                           │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐               │
│  │Sales DB  │  │Marketing │  │ Catalog  │               │
│  │  :5432   │  │DB :5432  │  │DB :5432  │               │
│  └──────────┘  └──────────┘  └──────────┘               │
└───────────────────────────────────────────────────────────┘

External Access:
- API Gateway: localhost:8080
- Sales API: localhost:5001 (optional direct access)
- Marketing API: localhost:5002 (optional direct access)
- Data Catalog: localhost:5003 (optional direct access)
```

## Data Flow Example

### Dynamic Route Discovery Flow

```
API Gateway Startup/Request
    │
    ▼
Check Route Cache
    │
    ├─── Cache Valid (< 5 min) ──► Use Cached Routes
    │
    └─── Cache Expired/Missing
         │
         ▼
    GET /routes from Data Catalog
         │
         ▼
    Data Catalog Queries Database
         │
         ▼
    Returns Department & Endpoint Info
         │
         ▼
    API Gateway Caches Routes
         │
         ▼
    Routes Available for Requests
```

### Query: Get Sales Revenue

```
User Request
    │
    ▼
API Gateway (:8080)
    │ GET /sales/revenue
    ▼
Sales Data Product (:5001)
    │ Query aggregation
    ▼
Sales Database (:5432)
    │ Calculate SUM, GROUP BY
    ▼
Sales Data Product
    │ Format response
    ▼
API Gateway
    │ Return JSON
    ▼
User Response
```

### Cross-Department Analysis

```
Analytics Tool
    │
    ├─── GET /sales/orders ──────► Sales API
    │                                  │
    │                                  ▼
    │                             Sales Database
    │
    └─── GET /marketing/engagement ─► Marketing API
                                        │
                                        ▼
                                   Marketing Database

Combined in Application Layer (not in Data Mesh)
```

## Storage Volumes

```
sales-data volume       ──► Sales PostgreSQL database
marketing-data volume   ──► Marketing PostgreSQL database
catalog-data volume     ──► Catalog PostgreSQL database
```

All volumes persist data across container restarts.

## Command Reference

### Make Commands

The project includes a Makefile with helpful commands:

```bash
make build      # Build all Docker images
make up         # Start all services
make down       # Stop all services
make restart    # Restart all services
make logs       # View logs from all services
make clean      # Stop services and remove volumes
make test       # Run API tests
make status     # Show status of all services
```

### Service-Specific Log Commands

```bash
make logs-sales      # Sales service logs
make logs-marketing  # Marketing service logs
make logs-catalog    # Catalog service logs
make logs-gateway    # Gateway service logs
```

