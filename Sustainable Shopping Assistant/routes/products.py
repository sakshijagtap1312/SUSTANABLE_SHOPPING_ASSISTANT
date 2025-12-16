from flask import Blueprint, request, jsonify
import mysql.connector
from mysql.connector import Error

products_bp = Blueprint('products', __name__)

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

@products_bp.route('/products', methods=['GET'])
def get_products():
    """Get products with advanced filtering"""
    try:
        # Get filter parameters
        category = request.args.get('category')
        min_price = request.args.get('min_price')
        max_price = request.args.get('max_price')
        min_sustainability = request.args.get('min_sustainability')
        max_sustainability = request.args.get('max_sustainability')
        is_organic = request.args.get('is_organic')
        is_recyclable = request.args.get('is_recyclable')
        is_biodegradable = request.args.get('is_biodegradable')
        search = request.args.get('search')
        sort_by = request.args.get('sort_by', 'name')
        sort_order = request.args.get('sort_order', 'asc')
        
        conn = get_db_connection()
        if not conn:
            return jsonify({"error": "Database connection failed"}), 500
            
        cursor = conn.cursor(dictionary=True)
        
        # Build query with filters
        query = """
        SELECT p.*, 
               AVG(pr.rating) as average_rating,
               COUNT(pr.id) as review_count
        FROM products p
        LEFT JOIN product_reviews pr ON p.id = pr.product_id
        WHERE 1=1
        """
        params = []
        
        # Add filters
        if category:
            query += " AND p.category = %s"
            params.append(category)
            
        if min_price:
            query += " AND p.price >= %s"
            params.append(float(min_price))
            
        if max_price:
            query += " AND p.price <= %s"
            params.append(float(max_price))
            
        if min_sustainability:
            query += " AND p.sustainability_score >= %s"
            params.append(int(min_sustainability))
            
        if max_sustainability:
            query += " AND p.sustainability_score <= %s"
            params.append(int(max_sustainability))
            
        if is_organic and is_organic.lower() == 'true':
            query += " AND p.is_organic = TRUE"
            
        if is_recyclable and is_recyclable.lower() == 'true':
            query += " AND p.is_recyclable = TRUE"
            
        if is_biodegradable and is_biodegradable.lower() == 'true':
            query += " AND p.is_biodegradable = TRUE"
            
        if search:
            query += " AND (p.name LIKE %s OR p.description LIKE %s OR p.brand LIKE %s)"
            params.extend([f"%{search}%", f"%{search}%", f"%{search}%"])
        
        # Group and sort
        query += " GROUP BY p.id"
        
        # Validate sort column to prevent SQL injection
        valid_sort_columns = ['name', 'price', 'sustainability_score', 'average_rating', 'created_at']
        if sort_by in valid_sort_columns:
            query += f" ORDER BY {sort_by} {sort_order.upper()}"
        else:
            query += " ORDER BY name ASC"
        
        cursor.execute(query, params)
        products = cursor.fetchall()
        
        # Convert Decimal to float for JSON serialization
        for product in products:
            product['price'] = float(product['price']) if product['price'] else 0
            product['carbon_footprint'] = float(product['carbon_footprint']) if product['carbon_footprint'] else 0
            product['average_rating'] = float(product['average_rating']) if product['average_rating'] else 0
        
        cursor.close()
        conn.close()
        
        return jsonify({
            "success": True,
            "products": products,
            "count": len(products)
        })
        
    except Error as e:
        return jsonify({"error": str(e)}), 500

@products_bp.route('/products/categories', methods=['GET'])
def get_categories():
    """Get all product categories"""
    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        
        cursor.execute("SELECT DISTINCT category FROM products ORDER BY category")
        categories = cursor.fetchall()
        
        cursor.close()
        conn.close()
        
        return jsonify({
            "success": True,
            "categories": [cat['category'] for cat in categories]
        })
        
    except Error as e:
        return jsonify({"error": str(e)}), 500

@products_bp.route('/products/<int:product_id>', methods=['GET'])
def get_product_detail(product_id):
    """Get detailed information about a specific product"""
    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        
        cursor.execute("""
            SELECT p.*, 
                   AVG(pr.rating) as average_rating,
                   COUNT(pr.id) as review_count
            FROM products p
            LEFT JOIN product_reviews pr ON p.id = pr.product_id
            WHERE p.id = %s
            GROUP BY p.id
        """, (product_id,))
        
        product = cursor.fetchone()
        
        if not product:
            return jsonify({"error": "Product not found"}), 404
        
        # Convert Decimal to float
        product['price'] = float(product['price']) if product['price'] else 0
        product['carbon_footprint'] = float(product['carbon_footprint']) if product['carbon_footprint'] else 0
        product['average_rating'] = float(product['average_rating']) if product['average_rating'] else 0
        
        cursor.close()
        conn.close()
        
        return jsonify({
            "success": True,
            "product": product
        })
        
    except Error as e:
        return jsonify({"error": str(e)}), 500