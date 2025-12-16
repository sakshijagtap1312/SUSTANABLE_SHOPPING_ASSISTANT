from flask import Blueprint, request, jsonify
import mysql.connector
from mysql.connector import Error
from datetime import datetime

reviews_bp = Blueprint('reviews', __name__)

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

@reviews_bp.route('/reviews/product/<int:product_id>', methods=['GET'])
def get_product_reviews(product_id):
    """Get all reviews for a specific product"""
    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        
        cursor.execute("""
            SELECT pr.*, u.username 
            FROM product_reviews pr
            JOIN users u ON pr.user_id = u.id
            WHERE pr.product_id = %s
            ORDER BY pr.created_at DESC
        """, (product_id,))
        
        reviews = cursor.fetchall()
        
        # Calculate average rating
        cursor.execute("""
            SELECT AVG(rating) as avg_rating, COUNT(*) as total_reviews
            FROM product_reviews 
            WHERE product_id = %s
        """, (product_id,))
        
        stats = cursor.fetchone()
        
        cursor.close()
        conn.close()
        
        return jsonify({
            "success": True,
            "reviews": reviews,
            "average_rating": float(stats['avg_rating']) if stats['avg_rating'] else 0,
            "total_reviews": stats['total_reviews']
        })
        
    except Error as e:
        return jsonify({"error": str(e)}), 500

@reviews_bp.route('/reviews', methods=['POST'])
def add_review():
    """Add a new product review"""
    try:
        data = request.get_json()
        
        required_fields = ['product_id', 'user_id', 'rating', 'review_text']
        for field in required_fields:
            if field not in data:
                return jsonify({"error": f"Missing required field: {field}"}), 400
        
        # Validate rating
        if not (1 <= data['rating'] <= 5):
            return jsonify({"error": "Rating must be between 1 and 5"}), 400
        
        conn = get_db_connection()
        cursor = conn.cursor()
        
        # Check if user already reviewed this product
        cursor.execute("""
            SELECT id FROM product_reviews 
            WHERE product_id = %s AND user_id = %s
        """, (data['product_id'], data['user_id']))
        
        existing_review = cursor.fetchone()
        if existing_review:
            return jsonify({"error": "You have already reviewed this product"}), 400
        
        # Insert new review
        cursor.execute("""
            INSERT INTO product_reviews (product_id, user_id, rating, review_text, is_verified_purchase)
            VALUES (%s, %s, %s, %s, %s)
        """, (
            data['product_id'], 
            data['user_id'], 
            data['rating'], 
            data['review_text'],
            data.get('is_verified_purchase', False)
        ))
        
        conn.commit()
        review_id = cursor.lastrowid
        
        cursor.close()
        conn.close()
        
        return jsonify({
            "success": True,
            "message": "Review added successfully",
            "review_id": review_id
        })
        
    except Error as e:
        return jsonify({"error": str(e)}), 500

@reviews_bp.route('/reviews/<int:review_id>', methods=['DELETE'])
def delete_review(review_id):
    """Delete a review"""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        cursor.execute("DELETE FROM product_reviews WHERE id = %s", (review_id,))
        conn.commit()
        
        affected_rows = cursor.rowcount
        
        cursor.close()
        conn.close()
        
        if affected_rows == 0:
            return jsonify({"error": "Review not found"}), 404
        
        return jsonify({
            "success": True,
            "message": "Review deleted successfully"
        })
        
    except Error as e:
        return jsonify({"error": str(e)}), 500

@reviews_bp.route('/reviews/user/<int:user_id>', methods=['GET'])
def get_user_reviews(user_id):
    """Get all reviews by a specific user"""
    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        
        cursor.execute("""
            SELECT pr.*, p.name as product_name, p.image_url
            FROM product_reviews pr
            JOIN products p ON pr.product_id = p.id
            WHERE pr.user_id = %s
            ORDER BY pr.created_at DESC
        """, (user_id,))
        
        reviews = cursor.fetchall()
        
        cursor.close()
        conn.close()
        
        return jsonify({
            "success": True,
            "reviews": reviews
        })
        
    except Error as e:
        return jsonify({"error": str(e)}), 500