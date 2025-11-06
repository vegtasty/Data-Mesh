from flask import Flask, jsonify, request
import requests
import os
from datetime import datetime
import time

app = Flask(__name__)

# Service URLs from environment variables
SALES_API_URL = os.environ.get('SALES_API_URL', 'http://sales-data-product:5001')
MARKETING_API_URL = os.environ.get('MARKETING_API_URL', 'http://marketing-data-product:5002')
CATALOG_API_URL = os.environ.get('CATALOG_API_URL', 'http://data-catalog:5003')

# Cache configuration
CACHE_TTL = 300  # 5 minutes
_routes_cache = {'data': None, 'timestamp': 0}

def get_catalog_routes():
    """Fetch routes from Data Catalog with caching"""
    current_time = time.time()

    # Return cached data if still valid
    if _routes_cache['data'] and (current_time - _routes_cache['timestamp']) < CACHE_TTL:
        return _routes_cache['data']

    # Fetch fresh data from catalog
    try:
        response = requests.get(f'{CATALOG_API_URL}/routes', timeout=5)
        if response.status_code == 200:
            _routes_cache['data'] = response.json().get('data', {})
            _routes_cache['timestamp'] = current_time
            return _routes_cache['data']
    except Exception as e:
        print(f"Error fetching routes from catalog: {e}")

    # Return cached data even if expired, or empty dict
    return _routes_cache['data'] or {}

def build_available_routes():
    """Build available routes information from catalog data"""
    catalog_routes = get_catalog_routes()

    available_routes = {}

    # Use the routes directly from catalog
    for dept_key, dept_info in catalog_routes.items():
        if 'endpoints' in dept_info:
            available_routes[dept_key] = dept_info['endpoints']

    # Always include catalog routes
    available_routes['catalog'] = {
        'products': '/catalog/products',
        'product_by_name': '/catalog/products/<name>',
        'departments': '/catalog/departments',
        'routes': '/catalog/routes',
        'search': '/catalog/search?q=<keyword>',
        'health': '/catalog/health'
    }

    return available_routes

@app.route('/', methods=['GET'])
def home():
    """API Gateway home endpoint - dynamically fetches routes from Data Catalog"""
    catalog_routes = get_catalog_routes()

    return jsonify({
        'service': 'Data Mesh API Gateway',
        'version': '1.0.0',
        'timestamp': datetime.utcnow().isoformat(),
        'registered_departments': list(catalog_routes.keys()),
        'available_routes': build_available_routes(),
        'data_products': catalog_routes
    })

@app.route('/health', methods=['GET'])
def health():
    """Gateway health check with upstream service status"""
    services_status = {}

    # Check Sales service
    try:
        response = requests.get(f'{SALES_API_URL}/health', timeout=2)
        services_status['sales'] = 'healthy' if response.status_code == 200 else 'unhealthy'
    except:
        services_status['sales'] = 'unavailable'

    # Check Marketing service
    try:
        response = requests.get(f'{MARKETING_API_URL}/health', timeout=2)
        services_status['marketing'] = 'healthy' if response.status_code == 200 else 'unhealthy'
    except:
        services_status['marketing'] = 'unavailable'

    # Check Catalog service
    try:
        response = requests.get(f'{CATALOG_API_URL}/health', timeout=2)
        services_status['catalog'] = 'healthy' if response.status_code == 200 else 'unhealthy'
    except:
        services_status['catalog'] = 'unavailable'

    overall_status = 'healthy' if all(s == 'healthy' for s in services_status.values()) else 'degraded'

    return jsonify({
        'status': overall_status,
        'service': 'API Gateway',
        'upstream_services': services_status,
        'timestamp': datetime.utcnow().isoformat()
    })

# ============= Sales Routes =============

@app.route('/sales/orders', methods=['GET'])
def get_sales_orders():
    """Proxy to Sales data product - get orders"""
    try:
        response = requests.get(f'{SALES_API_URL}/orders', params=request.args)
        return jsonify(response.json()), response.status_code
    except Exception as e:
        return jsonify({'error': str(e), 'service': 'sales'}), 503

@app.route('/sales/orders/<int:order_id>', methods=['GET'])
def get_sales_order(order_id):
    """Proxy to Sales data product - get specific order"""
    try:
        response = requests.get(f'{SALES_API_URL}/orders/{order_id}')
        return jsonify(response.json()), response.status_code
    except Exception as e:
        return jsonify({'error': str(e), 'service': 'sales'}), 503

@app.route('/sales/revenue', methods=['GET'])
def get_sales_revenue():
    """Proxy to Sales data product - get revenue metrics"""
    try:
        response = requests.get(f'{SALES_API_URL}/revenue')
        return jsonify(response.json()), response.status_code
    except Exception as e:
        return jsonify({'error': str(e), 'service': 'sales'}), 503

@app.route('/sales/customers/<int:customer_id>/orders', methods=['GET'])
def get_sales_customer_orders(customer_id):
    """Proxy to Sales data product - get customer orders"""
    try:
        response = requests.get(f'{SALES_API_URL}/customers/{customer_id}/orders')
        return jsonify(response.json()), response.status_code
    except Exception as e:
        return jsonify({'error': str(e), 'service': 'sales'}), 503

@app.route('/sales/health', methods=['GET'])
def get_sales_health():
    """Proxy to Sales data product - health check"""
    try:
        response = requests.get(f'{SALES_API_URL}/health')
        return jsonify(response.json()), response.status_code
    except Exception as e:
        return jsonify({'error': str(e), 'service': 'sales'}), 503

# ============= Marketing Routes =============

@app.route('/marketing/campaigns', methods=['GET'])
def get_marketing_campaigns():
    """Proxy to Marketing data product - get campaigns"""
    try:
        response = requests.get(f'{MARKETING_API_URL}/campaigns', params=request.args)
        return jsonify(response.json()), response.status_code
    except Exception as e:
        return jsonify({'error': str(e), 'service': 'marketing'}), 503

@app.route('/marketing/campaigns/<int:campaign_id>', methods=['GET'])
def get_marketing_campaign(campaign_id):
    """Proxy to Marketing data product - get specific campaign"""
    try:
        response = requests.get(f'{MARKETING_API_URL}/campaigns/{campaign_id}')
        return jsonify(response.json()), response.status_code
    except Exception as e:
        return jsonify({'error': str(e), 'service': 'marketing'}), 503

@app.route('/marketing/engagement', methods=['GET'])
def get_marketing_engagement():
    """Proxy to Marketing data product - get engagement metrics"""
    try:
        response = requests.get(f'{MARKETING_API_URL}/engagement')
        return jsonify(response.json()), response.status_code
    except Exception as e:
        return jsonify({'error': str(e), 'service': 'marketing'}), 503

@app.route('/marketing/customers/<int:customer_id>/engagement', methods=['GET'])
def get_marketing_customer_engagement(customer_id):
    """Proxy to Marketing data product - get customer engagement"""
    try:
        response = requests.get(f'{MARKETING_API_URL}/customers/{customer_id}/engagement')
        return jsonify(response.json()), response.status_code
    except Exception as e:
        return jsonify({'error': str(e), 'service': 'marketing'}), 503

@app.route('/marketing/channels/performance', methods=['GET'])
def get_marketing_channel_performance():
    """Proxy to Marketing data product - get channel performance"""
    try:
        response = requests.get(f'{MARKETING_API_URL}/channels/performance')
        return jsonify(response.json()), response.status_code
    except Exception as e:
        return jsonify({'error': str(e), 'service': 'marketing'}), 503

@app.route('/marketing/health', methods=['GET'])
def get_marketing_health():
    """Proxy to Marketing data product - health check"""
    try:
        response = requests.get(f'{MARKETING_API_URL}/health')
        return jsonify(response.json()), response.status_code
    except Exception as e:
        return jsonify({'error': str(e), 'service': 'marketing'}), 503

# ============= Data Catalog Routes =============

@app.route('/catalog/products', methods=['GET', 'POST'])
def catalog_products():
    """Proxy to Data Catalog - get or register data products"""
    try:
        if request.method == 'GET':
            response = requests.get(f'{CATALOG_API_URL}/products', params=request.args)
        else:  # POST
            response = requests.post(f'{CATALOG_API_URL}/products', json=request.get_json())
        return jsonify(response.json()), response.status_code
    except Exception as e:
        return jsonify({'error': str(e), 'service': 'catalog'}), 503

@app.route('/catalog/products/<product_name>', methods=['GET'])
def get_catalog_product(product_name):
    """Proxy to Data Catalog - get specific data product"""
    try:
        response = requests.get(f'{CATALOG_API_URL}/products/{product_name}')
        return jsonify(response.json()), response.status_code
    except Exception as e:
        return jsonify({'error': str(e), 'service': 'catalog'}), 503

@app.route('/catalog/departments', methods=['GET'])
def get_catalog_departments():
    """Proxy to Data Catalog - get departments"""
    try:
        response = requests.get(f'{CATALOG_API_URL}/departments')
        return jsonify(response.json()), response.status_code
    except Exception as e:
        return jsonify({'error': str(e), 'service': 'catalog'}), 503

@app.route('/catalog/search', methods=['GET'])
def search_catalog():
    """Proxy to Data Catalog - search data products"""
    try:
        response = requests.get(f'{CATALOG_API_URL}/search', params=request.args)
        return jsonify(response.json()), response.status_code
    except Exception as e:
        return jsonify({'error': str(e), 'service': 'catalog'}), 503

@app.route('/catalog/health', methods=['GET'])
def get_catalog_health():
    """Proxy to Data Catalog - health check"""
    try:
        response = requests.get(f'{CATALOG_API_URL}/health')
        return jsonify(response.json()), response.status_code
    except Exception as e:
        return jsonify({'error': str(e), 'service': 'catalog'}), 503

@app.route('/catalog/routes', methods=['GET'])
def get_catalog_routes_endpoint():
    """Proxy to Data Catalog - get routing information"""
    try:
        response = requests.get(f'{CATALOG_API_URL}/routes')
        return jsonify(response.json()), response.status_code
    except Exception as e:
        return jsonify({'error': str(e), 'service': 'catalog'}), 503

@app.route('/refresh-routes', methods=['POST'])
def refresh_routes():
    """Force refresh of cached routes from Data Catalog"""
    global _routes_cache
    _routes_cache = {'data': None, 'timestamp': 0}

    # Fetch fresh routes
    catalog_routes = get_catalog_routes()

    return jsonify({
        'message': 'Routes cache refreshed successfully',
        'timestamp': datetime.utcnow().isoformat(),
        'registered_departments': list(catalog_routes.keys())
    })

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8080, debug=True)
