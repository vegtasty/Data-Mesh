from flask import Flask, jsonify, request
import psycopg2
from psycopg2.extras import RealDictCursor
import os
from datetime import datetime

app = Flask(__name__)

# Database connection
def get_db_connection():
    conn = psycopg2.connect(os.environ.get('DATABASE_URL'))
    return conn

@app.route('/health', methods=['GET'])
def health():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'service': 'Sales Data Product',
        'timestamp': datetime.utcnow().isoformat()
    })

@app.route('/orders', methods=['GET'])
def get_orders():
    """Get all orders"""
    try:
        conn = get_db_connection()
        cur = conn.cursor(cursor_factory=RealDictCursor)

        # Optional filters
        customer_id = request.args.get('customer_id')
        status = request.args.get('status')

        query = "SELECT * FROM orders WHERE 1=1"
        params = []

        if customer_id:
            query += " AND customer_id = %s"
            params.append(customer_id)

        if status:
            query += " AND status = %s"
            params.append(status)

        query += " ORDER BY order_date DESC"

        cur.execute(query, params)
        orders = cur.fetchall()

        cur.close()
        conn.close()

        return jsonify({
            'data': orders,
            'count': len(orders),
            'department': 'Sales'
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/orders/<int:order_id>', methods=['GET'])
def get_order(order_id):
    """Get a specific order by ID"""
    try:
        conn = get_db_connection()
        cur = conn.cursor(cursor_factory=RealDictCursor)

        cur.execute("SELECT * FROM orders WHERE order_id = %s", (order_id,))
        order = cur.fetchone()

        cur.close()
        conn.close()

        if order:
            return jsonify({
                'data': order,
                'department': 'Sales'
            })
        else:
            return jsonify({'error': 'Order not found'}), 404
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/revenue', methods=['GET'])
def get_revenue():
    """Get revenue summary"""
    try:
        conn = get_db_connection()
        cur = conn.cursor(cursor_factory=RealDictCursor)

        # Total revenue
        cur.execute("SELECT SUM(total_amount) as total_revenue FROM orders WHERE status = 'completed'")
        total = cur.fetchone()

        # Revenue by status
        cur.execute("""
            SELECT status, COUNT(*) as order_count, SUM(total_amount) as revenue
            FROM orders
            GROUP BY status
        """)
        by_status = cur.fetchall()

        # Revenue by customer
        cur.execute("""
            SELECT customer_id, COUNT(*) as order_count, SUM(total_amount) as total_spent
            FROM orders
            WHERE status = 'completed'
            GROUP BY customer_id
            ORDER BY total_spent DESC
            LIMIT 10
        """)
        top_customers = cur.fetchall()

        cur.close()
        conn.close()

        return jsonify({
            'total_revenue': float(total['total_revenue'] or 0),
            'revenue_by_status': by_status,
            'top_customers': top_customers,
            'department': 'Sales'
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/customers/<int:customer_id>/orders', methods=['GET'])
def get_customer_orders(customer_id):
    """Get all orders for a specific customer"""
    try:
        conn = get_db_connection()
        cur = conn.cursor(cursor_factory=RealDictCursor)

        cur.execute("""
            SELECT * FROM orders 
            WHERE customer_id = %s 
            ORDER BY order_date DESC
        """, (customer_id,))
        orders = cur.fetchall()

        cur.close()
        conn.close()

        return jsonify({
            'customer_id': customer_id,
            'data': orders,
            'count': len(orders),
            'department': 'Sales'
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5001, debug=True)

