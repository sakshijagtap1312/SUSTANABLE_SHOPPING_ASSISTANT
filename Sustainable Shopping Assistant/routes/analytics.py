from flask import Blueprint, request, jsonify
import mysql.connector
from mysql.connector import Error
from datetime import datetime, timedelta

analytics_bp = Blueprint('analytics', __name__)

def get_db_connection():
    try:
        connection = mysql.connector.connect(
            host='localhost',
            user='root',
            password='Sakshi1312@',
            database='sustainable_shop'
        )
        return connection
    except Error as e:
        print(f"Error: {e}")
        return None

@analytics_bp.route('/analytics/sustainability-impact', methods=['GET'])
def get_sustainability_impact():
    """Get overall sustainability impact analytics"""
    try:
        user_id = request.args.get('user_id')
        time_range = request.args.get('time_range', 'all')  # day, week, month, year, all
        
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        
        # Calculate date filter
        date_filters = {
            'day': datetime.now() - timedelta(days=1),
            'week': datetime.now() - timedelta(weeks=1),
            'month': datetime.now() - timedelta(days=30),
            'year': datetime.now() - timedelta(days=365)
        }
        
        date_filter = ""
        params = []
        if time_range != 'all' and time_range in date_filters:
            date_filter = " AND sa.created_at >= %s"
            params.append(date_filters[time_range])
        
        if user_id:
            date_filter += " AND sa.user_id = %s"
            params.append(int(user_id))
        
        # Get total carbon saved
        cursor.execute(f"""
            SELECT 
                COALESCE(SUM(sa.carbon_saved), 0) as total_carbon_saved,
                COALESCE(SUM(sa.water_saved), 0) as total_water_saved,
                COALESCE(SUM(sa.trees_saved), 0) as total_trees_saved,
                COUNT(DISTINCT sa.user_id) as total_users_contributing,
                COUNT(*) as total_actions
            FROM sustainability_analytics sa
            WHERE 1=1 {date_filter}
        """, params)
        
        totals = cursor.fetchone()
        
        # Get carbon saved by category
        cursor.execute(f"""
            SELECT 
                p.category,
                SUM(sa.carbon_saved) as carbon_saved,
                SUM(sa.water_saved) as water_saved,
                COUNT(*) as purchase_count
            FROM sustainability_analytics sa
            JOIN products p ON sa.product_id = p.id
            WHERE sa.action_type = 'purchase' {date_filter}
            GROUP BY p.category
            ORDER BY carbon_saved DESC
        """, params)
        
        by_category = cursor.fetchall()
        
        # Get top sustainable products
        cursor.execute(f"""
            SELECT 
                p.name,
                p.sustainability_score,
                COUNT(sa.id) as times_purchased,
                SUM(sa.carbon_saved) as total_carbon_saved
            FROM sustainability_analytics sa
            JOIN products p ON sa.product_id = p.id
            WHERE sa.action_type = 'purchase' {date_filter}
            GROUP BY p.id, p.name, p.sustainability_score
            ORDER BY total_carbon_saved DESC
            LIMIT 10
        """, params)
        
        top_products = cursor.fetchall()
        
        # Convert Decimal to float
        for product in top_products:
            product['total_carbon_saved'] = float(product['total_carbon_saved']) if product['total_carbon_saved'] else 0
        
        cursor.close()
        conn.close()
        
        return jsonify({
            "success": True,
            "analytics": {
                "total_impact": {
                    "carbon_saved_kg": float(totals['total_carbon_saved']),
                    "water_saved_liters": totals['total_water_saved'],
                    "trees_saved": float(totals['total_trees_saved']),
                    "users_contributing": totals['total_users_contributing'],
                    "total_actions": totals['total_actions']
                },
                "by_category": by_category,
                "top_products": top_products
            }
        })
        
    except Error as e:
        return jsonify({"error": str(e)}), 500

@analytics_bp.route('/analytics/track-action', methods=['POST'])
def track_sustainability_action():
    """Track a sustainability action (view, purchase, etc.)"""
    try:
        data = request.get_json()
        
        required_fields = ['user_id', 'product_id', 'action_type']
        for field in required_fields:
            if field not in data:
                return jsonify({"error": f"Missing required field: {field}"}), 400
        
        # Validate action type
        valid_actions = ['view', 'purchase', 'wishlist']
        if data['action_type'] not in valid_actions:
            return jsonify({"error": f"Invalid action type. Must be one of: {valid_actions}"}), 400
        
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        
        # Get product sustainability data
        cursor.execute("""
            SELECT carbon_footprint, water_usage, sustainability_score 
            FROM products WHERE id = %s
        """, (data['product_id'],))
        
        product = cursor.fetchone()
        if not product:
            return jsonify({"error": "Product not found"}), 404
        
        # Calculate sustainability impact
        # For purchase actions, we save the equivalent of the product's footprint
        if data['action_type'] == 'purchase':
            carbon_saved = product['carbon_footprint'] or 0
            water_saved = product['water_usage'] or 0
            trees_saved = (carbon_saved * 0.001)  # Simplified conversion
        else:
            # For views/wishlist, we track interest but no direct saving
            carbon_saved = 0
            water_saved = 0
            trees_saved = 0
        
        # Insert analytics record
        cursor.execute("""
            INSERT INTO sustainability_analytics 
            (user_id, product_id, action_type, carbon_saved, water_saved, trees_saved)
            VALUES (%s, %s, %s, %s, %s, %s)
        """, (
            data['user_id'],
            data['product_id'],
            data['action_type'],
            carbon_saved,
            water_saved,
            trees_saved
        ))
        
        conn.commit()
        cursor.close()
        conn.close()
        
        return jsonify({
            "success": True,
            "message": "Action tracked successfully",
            "impact": {
                "carbon_saved_kg": float(carbon_saved),
                "water_saved_liters": water_saved,
                "trees_saved": float(trees_saved)
            }
        })
        
    except Error as e:
        return jsonify({"error": str(e)}), 500

@analytics_bp.route('/analytics/user/<int:user_id>', methods=['GET'])
def get_user_analytics(user_id):
    """Get sustainability analytics for a specific user"""
    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        
        # Get user's total impact
        cursor.execute("""
            SELECT 
                COALESCE(SUM(carbon_saved), 0) as total_carbon_saved,
                COALESCE(SUM(water_saved), 0) as total_water_saved,
                COALESCE(SUM(trees_saved), 0) as total_trees_saved,
                COUNT(*) as total_actions
            FROM sustainability_analytics 
            WHERE user_id = %s AND action_type = 'purchase'
        """, (user_id,))
        
        user_totals = cursor.fetchone()
        
        # Get user's impact over time (last 30 days)
        cursor.execute("""
            SELECT 
                DATE(created_at) as date,
                SUM(carbon_saved) as daily_carbon_saved,
                SUM(water_saved) as daily_water_saved
            FROM sustainability_analytics 
            WHERE user_id = %s AND created_at >= DATE_SUB(NOW(), INTERVAL 30 DAY)
            GROUP BY DATE(created_at)
            ORDER BY date
        """, (user_id,))
        
        daily_impact = cursor.fetchall()
        
        # Get user's favorite categories
        cursor.execute("""
            SELECT 
                p.category,
                COUNT(*) as purchase_count,
                SUM(sa.carbon_saved) as carbon_saved
            FROM sustainability_analytics sa
            JOIN products p ON sa.product_id = p.id
            WHERE sa.user_id = %s AND sa.action_type = 'purchase'
            GROUP BY p.category
            ORDER BY purchase_count DESC
        """, (user_id,))
        
        favorite_categories = cursor.fetchall()
        
        cursor.close()
        conn.close()
        
        return jsonify({
            "success": True,
            "user_analytics": {
                "total_impact": {
                    "carbon_saved_kg": float(user_totals['total_carbon_saved']),
                    "water_saved_liters": user_totals['total_water_saved'],
                    "trees_saved": float(user_totals['total_trees_saved']),
                    "total_actions": user_totals['total_actions']
                },
                "daily_impact": daily_impact,
                "favorite_categories": favorite_categories
            }
        })
        
    except Error as e:
        return jsonify({"error": str(e)}), 500