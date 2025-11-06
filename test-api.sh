#!/bin/bash

# Data Mesh Testing Script
# This script tests all endpoints in the data mesh architecture

BASE_URL="http://localhost:8080"

echo "=================================="
echo "Data Mesh API Testing Suite"
echo "=================================="
echo ""

# Colors for output
GREEN='\033[0;32m'
RED='\033[0;31m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Function to test endpoint
test_endpoint() {
    local method=$1
    local endpoint=$2
    local description=$3

    echo -e "${BLUE}Testing:${NC} $description"
    echo -e "  ${method} ${BASE_URL}${endpoint}"

    response=$(curl -s -w "\n%{http_code}" -X ${method} "${BASE_URL}${endpoint}")
    http_code=$(echo "$response" | tail -n1)
    body=$(echo "$response" | sed '$d')

    if [ "$http_code" -ge 200 ] && [ "$http_code" -lt 300 ]; then
        echo -e "  ${GREEN}✓ Success (${http_code})${NC}"
        echo "$body" | python3 -m json.tool 2>/dev/null || echo "$body"
    else
        echo -e "  ${RED}✗ Failed (${http_code})${NC}"
        echo "$body"
    fi
    echo ""
}

# Wait for services to be ready
echo "Waiting for services to start..."
sleep 5

# Test API Gateway
echo -e "${BLUE}========== API Gateway ==========${NC}"
test_endpoint "GET" "/" "API Gateway Home"
test_endpoint "GET" "/health" "Gateway Health Check"
echo ""

# Test Sales Data Product
echo -e "${BLUE}========== Sales Department ==========${NC}"
test_endpoint "GET" "/sales/health" "Sales Health Check"
test_endpoint "GET" "/sales/orders" "Get All Orders"
test_endpoint "GET" "/sales/orders/1" "Get Order by ID"
test_endpoint "GET" "/sales/revenue" "Get Revenue Summary"
test_endpoint "GET" "/sales/customers/1/orders" "Get Customer Orders"
test_endpoint "GET" "/sales/orders?status=completed" "Filter Orders by Status"
echo ""

# Test Marketing Data Product
echo -e "${BLUE}========== Marketing Department ==========${NC}"
test_endpoint "GET" "/marketing/health" "Marketing Health Check"
test_endpoint "GET" "/marketing/campaigns" "Get All Campaigns"
test_endpoint "GET" "/marketing/campaigns/1" "Get Campaign by ID"
test_endpoint "GET" "/marketing/engagement" "Get Engagement Metrics"
test_endpoint "GET" "/marketing/customers/1/engagement" "Get Customer Engagement"
test_endpoint "GET" "/marketing/channels/performance" "Get Channel Performance"
test_endpoint "GET" "/marketing/campaigns?status=completed" "Filter Campaigns by Status"
echo ""

# Test Data Catalog
echo -e "${BLUE}========== Data Catalog ==========${NC}"
test_endpoint "GET" "/catalog/health" "Catalog Health Check"
test_endpoint "GET" "/catalog/products" "Get All Data Products"
test_endpoint "GET" "/catalog/products/Sales%20Orders" "Get Specific Data Product"
test_endpoint "GET" "/catalog/departments" "Get All Departments"
test_endpoint "GET" "/catalog/routes" "Get Routing Information"
test_endpoint "GET" "/catalog/search?q=sales" "Search Data Products"
echo ""

# Test Gateway Management
echo -e "${BLUE}========== Gateway Management ==========${NC}"
test_endpoint "POST" "/refresh-routes" "Refresh Routes Cache"
echo ""

echo "=================================="
echo "Testing Complete!"
echo "=================================="

