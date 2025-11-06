# Quick Start Guide

## Starting the Data Mesh

1. **Build and start all services:**
   ```bash
   docker-compose up --build
   ```

2. **Wait for all services to be healthy** (about 30 seconds)

3. **Test the API:**
   ```bash
   chmod +x test-api.sh
   ./test-api.sh
   ```

## Quick API Examples

### Sales Department

**Get all orders:**
```bash
curl http://localhost:8080/sales/orders
```

**Get specific order:**
```bash
curl http://localhost:8080/sales/orders/1
```

**Get revenue summary:**
```bash
curl http://localhost:8080/sales/revenue
```

**Get customer's orders:**
```bash
curl http://localhost:8080/sales/customers/1/orders
```

**Filter orders by status:**
```bash
curl http://localhost:8080/sales/orders?status=completed
```

### Marketing Department

**Get all campaigns:**
```bash
curl http://localhost:8080/marketing/campaigns
```

**Get specific campaign:**
```bash
curl http://localhost:8080/marketing/campaigns/1
```

**Get engagement metrics:**
```bash
curl http://localhost:8080/marketing/engagement
```

**Get customer engagement:**
```bash
curl http://localhost:8080/marketing/customers/1/engagement
```

**Get channel performance:**
```bash
curl http://localhost:8080/marketing/channels/performance
```

### Data Catalog

**List all data products:**
```bash
curl http://localhost:8080/catalog/products
```

**Get specific data product:**
```bash
curl "http://localhost:8080/catalog/products/Sales%20Orders"
```

**List departments:**
```bash
curl http://localhost:8080/catalog/departments
```

**Search data products:**
```bash
curl "http://localhost:8080/catalog/search?q=campaign"
```

**Get routing information:**
```bash
curl http://localhost:8080/catalog/routes
```

**Refresh cached routes:**
```bash
curl -X POST http://localhost:8080/refresh-routes
```

### Health Checks

**Gateway health:**
```bash
curl http://localhost:8080/health
```

**Individual services:**
```bash
curl http://localhost:8080/sales/health
curl http://localhost:8080/marketing/health
curl http://localhost:8080/catalog/health
```

## Stopping the Data Mesh

**Stop all services:**
```bash
docker-compose down
```

**Stop and remove all data:**
```bash
docker-compose down -v
```

## Accessing Databases Directly

**Sales Database:**
```bash
docker exec -it datamesh-sales-db-1 psql -U sales_user -d sales_db
```

**Marketing Database:**
```bash
docker exec -it datamesh-marketing-db-1 psql -U marketing_user -d marketing_db
```

**Catalog Database:**
```bash
docker exec -it datamesh-catalog-db-1 psql -U catalog_user -d catalog_db
```

## Viewing Logs

**All services:**
```bash
docker-compose logs -f
```

**Specific service:**
```bash
docker-compose logs -f sales-data-product
docker-compose logs -f marketing-data-product
docker-compose logs -f api-gateway
docker-compose logs -f data-catalog
```

## Troubleshooting

**Check running containers:**
```bash
docker-compose ps
```

**Restart a specific service:**
```bash
docker-compose restart sales-data-product
```

**Rebuild a specific service:**
```bash
docker-compose up --build sales-data-product
```

