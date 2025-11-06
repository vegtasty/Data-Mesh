-- Create data products table
CREATE TABLE IF NOT EXISTS data_products (
    product_id SERIAL PRIMARY KEY,
    product_name VARCHAR(255) UNIQUE NOT NULL,
    department VARCHAR(100) NOT NULL,
    description TEXT,
    owner_team VARCHAR(255),
    api_endpoint VARCHAR(500),
    status VARCHAR(50) DEFAULT 'active',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Create endpoints table for storing available routes
CREATE TABLE IF NOT EXISTS endpoints (
    endpoint_id SERIAL PRIMARY KEY,
    product_id INTEGER REFERENCES data_products(product_id),
    endpoint_key VARCHAR(100) NOT NULL,
    endpoint_path VARCHAR(500) NOT NULL,
    description TEXT,
    http_method VARCHAR(20) DEFAULT 'GET',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Create data schemas table
CREATE TABLE IF NOT EXISTS data_schemas (
    schema_id SERIAL PRIMARY KEY,
    product_id INTEGER REFERENCES data_products(product_id),
    schema_name VARCHAR(255) NOT NULL,
    schema_definition JSONB,
    version VARCHAR(50),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Insert sample data products
INSERT INTO data_products (product_name, department, description, owner_team, api_endpoint, status) VALUES
('Sales Orders', 'Sales', 'Customer orders and transaction data including order details, customer information, and order status', 'Sales Analytics Team', 'http://sales-data-product:5001', 'active'),
('Sales Revenue', 'Sales', 'Revenue metrics and financial performance data for sales operations', 'Sales Analytics Team', 'http://sales-data-product:5001/revenue', 'active'),
('Marketing Campaigns', 'Marketing', 'Marketing campaign data including channel information, budget, and campaign performance', 'Marketing Operations Team', 'http://marketing-data-product:5002', 'active'),
('Customer Engagement', 'Marketing', 'Customer interaction and engagement metrics across all marketing channels', 'Marketing Analytics Team', 'http://marketing-data-product:5002/engagement', 'active');

-- Insert sample schemas
INSERT INTO data_schemas (product_id, schema_name, schema_definition, version) VALUES
(1, 'orders_schema', '{
    "type": "object",
    "properties": {
        "order_id": {"type": "integer"},
        "customer_id": {"type": "integer"},
        "order_date": {"type": "string", "format": "date-time"},
        "status": {"type": "string", "enum": ["pending", "processing", "shipped", "completed", "cancelled"]},
        "total_amount": {"type": "number"},
        "product_name": {"type": "string"},
        "quantity": {"type": "integer"}
    }
}', 'v1.0'),

(2, 'revenue_schema', '{
    "type": "object",
    "properties": {
        "total_revenue": {"type": "number"},
        "revenue_by_status": {"type": "array"},
        "top_customers": {"type": "array"}
    }
}', 'v1.0'),

(3, 'campaigns_schema', '{
    "type": "object",
    "properties": {
        "campaign_id": {"type": "integer"},
        "campaign_name": {"type": "string"},
        "channel": {"type": "string", "enum": ["email", "social", "search", "event"]},
        "start_date": {"type": "string", "format": "date"},
        "end_date": {"type": "string", "format": "date"},
        "budget": {"type": "number"},
        "status": {"type": "string", "enum": ["planned", "active", "completed", "cancelled"]}
    }
}', 'v1.0'),

(4, 'engagement_schema', '{
    "type": "object",
    "properties": {
        "engagement_id": {"type": "integer"},
        "campaign_id": {"type": "integer"},
        "customer_id": {"type": "integer"},
        "action_type": {"type": "string", "enum": ["open", "click", "conversion"]},
        "engagement_date": {"type": "string", "format": "date-time"}
    }
}', 'v1.0');

-- Insert sample endpoints for Sales
INSERT INTO endpoints (product_id, endpoint_key, endpoint_path, description, http_method) VALUES
(1, 'orders', '/sales/orders', 'Get all sales orders', 'GET'),
(1, 'order_by_id', '/sales/orders/<id>', 'Get specific order by ID', 'GET'),
(2, 'revenue', '/sales/revenue', 'Get revenue metrics', 'GET'),
(1, 'customer_orders', '/sales/customers/<id>/orders', 'Get customer orders', 'GET'),
(1, 'health', '/sales/health', 'Sales service health check', 'GET');

-- Insert sample endpoints for Marketing
INSERT INTO endpoints (product_id, endpoint_key, endpoint_path, description, http_method) VALUES
(3, 'campaigns', '/marketing/campaigns', 'Get all campaigns', 'GET'),
(3, 'campaign_by_id', '/marketing/campaigns/<id>', 'Get specific campaign by ID', 'GET'),
(4, 'engagement', '/marketing/engagement', 'Get engagement metrics', 'GET'),
(4, 'customer_engagement', '/marketing/customers/<id>/engagement', 'Get customer engagement', 'GET'),
(3, 'channel_performance', '/marketing/channels/performance', 'Get channel performance', 'GET'),
(3, 'health', '/marketing/health', 'Marketing service health check', 'GET');

-- Create indexes
CREATE INDEX idx_data_products_department ON data_products(department);
CREATE INDEX idx_data_products_status ON data_products(status);
CREATE INDEX idx_data_schemas_product_id ON data_schemas(product_id);
CREATE INDEX idx_endpoints_product_id ON endpoints(product_id);

