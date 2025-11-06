from flask import Flask, jsonify, request
import psycopg2
from psycopg2.extras import RealDictCursor
import os
from datetime import datetime

app = Flask(__name__)

# Database connection
def get_db_connection():
    conn = psycopg2.connect(os.environ.get('CATALOG_DB_URL'))
    return conn

@app.route('/health', methods=['GET'])
def health():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'service': 'Data Catalog',
        'timestamp': datetime.utcnow().isoformat()
    })

@app.route('/products', methods=['GET'])
def get_data_products():
    """Get all registered data products"""
    try:
        conn = get_db_connection()
        cur = conn.cursor(cursor_factory=RealDictCursor)

        # Optional filters
        department = request.args.get('department')
        status = request.args.get('status')

        query = "SELECT * FROM data_products WHERE 1=1"
        params = []

        if department:
            query += " AND department = %s"
            params.append(department)

        if status:
            query += " AND status = %s"
            params.append(status)

        query += " ORDER BY product_name"

        cur.execute(query, params)
        products = cur.fetchall()

        cur.close()
        conn.close()

        return jsonify({
            'data': products,
            'count': len(products)
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/products/<product_name>', methods=['GET'])
def get_data_product(product_name):
    """Get a specific data product by name"""
    try:
        conn = get_db_connection()
        cur = conn.cursor(cursor_factory=RealDictCursor)

        cur.execute("SELECT * FROM data_products WHERE product_name = %s", (product_name,))
        product = cur.fetchone()

        if product:
            # Get schemas for this data product
            cur.execute("""
                SELECT * FROM data_schemas 
                WHERE product_id = %s 
                ORDER BY version DESC
            """, (product['product_id'],))
            schemas = cur.fetchall()

            result = dict(product)
            result['schemas'] = schemas

            cur.close()
            conn.close()

            return jsonify({
                'data': result
            })
        else:
            cur.close()
            conn.close()
            return jsonify({'error': 'Data product not found'}), 404
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/products', methods=['POST'])
def register_data_product():
    """Register a new data product"""
    try:
        data = request.get_json()

        required_fields = ['product_name', 'department', 'description', 'owner_team', 'api_endpoint']
        for field in required_fields:
            if field not in data:
                return jsonify({'error': f'Missing required field: {field}'}), 400

        conn = get_db_connection()
        cur = conn.cursor(cursor_factory=RealDictCursor)

        cur.execute("""
            INSERT INTO data_products 
            (product_name, department, description, owner_team, api_endpoint, status)
            VALUES (%s, %s, %s, %s, %s, %s)
            RETURNING *
        """, (
            data['product_name'],
            data['department'],
            data['description'],
            data['owner_team'],
            data['api_endpoint'],
            data.get('status', 'active')
        ))

        product = cur.fetchone()
        conn.commit()

        cur.close()
        conn.close()

        return jsonify({
            'message': 'Data product registered successfully',
            'data': product
        }), 201
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/products/<int:product_id>/schemas', methods=['POST'])
def add_schema(product_id):
    """Add a schema version for a data product"""
    try:
        data = request.get_json()

        required_fields = ['schema_name', 'schema_definition', 'version']
        for field in required_fields:
            if field not in data:
                return jsonify({'error': f'Missing required field: {field}'}), 400

        conn = get_db_connection()
        cur = conn.cursor(cursor_factory=RealDictCursor)

        cur.execute("""
            INSERT INTO data_schemas 
            (product_id, schema_name, schema_definition, version)
            VALUES (%s, %s, %s, %s)
            RETURNING *
        """, (
            product_id,
            data['schema_name'],
            data['schema_definition'],
            data['version']
        ))

        schema = cur.fetchone()
        conn.commit()

        cur.close()
        conn.close()

        return jsonify({
            'message': 'Schema added successfully',
            'data': schema
        }), 201
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/departments', methods=['GET'])
def get_departments():
    """Get all departments with their data products"""
    try:
        conn = get_db_connection()
        cur = conn.cursor(cursor_factory=RealDictCursor)

        cur.execute("""
            SELECT 
                department,
                COUNT(*) as product_count,
                STRING_AGG(product_name, ', ') as products
            FROM data_products
            WHERE status = 'active'
            GROUP BY department
            ORDER BY department
        """)
        departments = cur.fetchall()

        cur.close()
        conn.close()

        return jsonify({
            'data': departments,
            'count': len(departments)
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/search', methods=['GET'])
def search_catalog():
    """Search data products by keyword"""
    try:
        keyword = request.args.get('q', '')

        if not keyword:
            return jsonify({'error': 'Search keyword required (parameter: q)'}), 400

        conn = get_db_connection()
        cur = conn.cursor(cursor_factory=RealDictCursor)

        cur.execute("""
            SELECT * FROM data_products
            WHERE 
                product_name ILIKE %s OR
                description ILIKE %s OR
                department ILIKE %s
            ORDER BY product_name
        """, (f'%{keyword}%', f'%{keyword}%', f'%{keyword}%'))

        products = cur.fetchall()

        cur.close()
        conn.close()

        return jsonify({
            'query': keyword,
            'data': products,
            'count': len(products)
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/routes', methods=['GET'])
def get_routes():
    """Get routing information for API Gateway"""
    try:
        conn = get_db_connection()
        cur = conn.cursor(cursor_factory=RealDictCursor)

        cur.execute("""
            SELECT 
                dp.product_id,
                dp.product_name,
                dp.department,
                dp.description,
                dp.api_endpoint,
                dp.status,
                e.endpoint_key,
                e.endpoint_path,
                e.description as endpoint_description,
                e.http_method
            FROM data_products dp
            LEFT JOIN endpoints e ON dp.product_id = e.product_id
            WHERE dp.status = 'active'
            ORDER BY dp.department, dp.product_name, e.endpoint_key
        """)

        results = cur.fetchall()

        cur.close()
        conn.close()

        # Organize routes by department
        routes_by_department = {}
        for row in results:
            dept = row['department'].lower()
            if dept not in routes_by_department:
                routes_by_department[dept] = {
                    'department': row['department'],
                    'endpoints': {}
                }

            # Add endpoint if it exists
            if row['endpoint_key']:
                routes_by_department[dept]['endpoints'][row['endpoint_key']] = row['endpoint_path']

        return jsonify({
            'data': routes_by_department,
            'timestamp': datetime.utcnow().isoformat()
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5003, debug=True)

