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
        'service': 'Marketing Data Product',
        'timestamp': datetime.utcnow().isoformat()
    })

@app.route('/campaigns', methods=['GET'])
def get_campaigns():
    """Get all marketing campaigns"""
    try:
        conn = get_db_connection()
        cur = conn.cursor(cursor_factory=RealDictCursor)

        # Optional filters
        status = request.args.get('status')
        channel = request.args.get('channel')

        query = "SELECT * FROM campaigns WHERE 1=1"
        params = []

        if status:
            query += " AND status = %s"
            params.append(status)

        if channel:
            query += " AND channel = %s"
            params.append(channel)

        query += " ORDER BY start_date DESC"

        cur.execute(query, params)
        campaigns = cur.fetchall()

        cur.close()
        conn.close()

        return jsonify({
            'data': campaigns,
            'count': len(campaigns),
            'department': 'Marketing'
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/campaigns/<int:campaign_id>', methods=['GET'])
def get_campaign(campaign_id):
    """Get a specific campaign by ID"""
    try:
        conn = get_db_connection()
        cur = conn.cursor(cursor_factory=RealDictCursor)

        cur.execute("SELECT * FROM campaigns WHERE campaign_id = %s", (campaign_id,))
        campaign = cur.fetchone()

        if campaign:
            # Get engagement data for this campaign
            cur.execute("""
                SELECT * FROM customer_engagement 
                WHERE campaign_id = %s 
                ORDER BY engagement_date DESC
            """, (campaign_id,))
            engagement = cur.fetchall()

            result = dict(campaign)
            result['engagement_data'] = engagement

            cur.close()
            conn.close()

            return jsonify({
                'data': result,
                'department': 'Marketing'
            })
        else:
            cur.close()
            conn.close()
            return jsonify({'error': 'Campaign not found'}), 404
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/engagement', methods=['GET'])
def get_engagement():
    """Get customer engagement metrics"""
    try:
        conn = get_db_connection()
        cur = conn.cursor(cursor_factory=RealDictCursor)

        # Total engagement stats
        cur.execute("""
            SELECT 
                COUNT(*) as total_interactions,
                COUNT(DISTINCT customer_id) as unique_customers,
                SUM(CASE WHEN action_type = 'click' THEN 1 ELSE 0 END) as total_clicks,
                SUM(CASE WHEN action_type = 'open' THEN 1 ELSE 0 END) as total_opens,
                SUM(CASE WHEN action_type = 'conversion' THEN 1 ELSE 0 END) as total_conversions
            FROM customer_engagement
        """)
        totals = cur.fetchone()

        # Engagement by campaign
        cur.execute("""
            SELECT 
                c.campaign_id,
                c.campaign_name,
                c.channel,
                COUNT(e.engagement_id) as interactions,
                COUNT(DISTINCT e.customer_id) as unique_customers,
                SUM(CASE WHEN e.action_type = 'conversion' THEN 1 ELSE 0 END) as conversions
            FROM campaigns c
            LEFT JOIN customer_engagement e ON c.campaign_id = e.campaign_id
            GROUP BY c.campaign_id, c.campaign_name, c.channel
            ORDER BY interactions DESC
        """)
        by_campaign = cur.fetchall()

        # Top engaged customers
        cur.execute("""
            SELECT 
                customer_id,
                COUNT(*) as total_interactions,
                COUNT(DISTINCT campaign_id) as campaigns_engaged
            FROM customer_engagement
            GROUP BY customer_id
            ORDER BY total_interactions DESC
            LIMIT 10
        """)
        top_customers = cur.fetchall()

        cur.close()
        conn.close()

        return jsonify({
            'totals': totals,
            'by_campaign': by_campaign,
            'top_customers': top_customers,
            'department': 'Marketing'
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/customers/<int:customer_id>/engagement', methods=['GET'])
def get_customer_engagement(customer_id):
    """Get all engagement data for a specific customer"""
    try:
        conn = get_db_connection()
        cur = conn.cursor(cursor_factory=RealDictCursor)

        cur.execute("""
            SELECT e.*, c.campaign_name, c.channel
            FROM customer_engagement e
            JOIN campaigns c ON e.campaign_id = c.campaign_id
            WHERE e.customer_id = %s
            ORDER BY e.engagement_date DESC
        """, (customer_id,))
        engagement = cur.fetchall()

        cur.close()
        conn.close()

        return jsonify({
            'customer_id': customer_id,
            'data': engagement,
            'count': len(engagement),
            'department': 'Marketing'
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/channels/performance', methods=['GET'])
def get_channel_performance():
    """Get performance metrics by marketing channel"""
    try:
        conn = get_db_connection()
        cur = conn.cursor(cursor_factory=RealDictCursor)

        cur.execute("""
            SELECT 
                c.channel,
                COUNT(DISTINCT c.campaign_id) as campaign_count,
                SUM(c.budget) as total_budget,
                COUNT(e.engagement_id) as total_interactions,
                SUM(CASE WHEN e.action_type = 'conversion' THEN 1 ELSE 0 END) as conversions,
                ROUND(
                    SUM(CASE WHEN e.action_type = 'conversion' THEN 1 ELSE 0 END)::numeric / 
                    NULLIF(COUNT(e.engagement_id), 0) * 100, 2
                ) as conversion_rate
            FROM campaigns c
            LEFT JOIN customer_engagement e ON c.campaign_id = e.campaign_id
            GROUP BY c.channel
            ORDER BY conversions DESC
        """)
        performance = cur.fetchall()

        cur.close()
        conn.close()

        return jsonify({
            'data': performance,
            'department': 'Marketing'
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5002, debug=True)

