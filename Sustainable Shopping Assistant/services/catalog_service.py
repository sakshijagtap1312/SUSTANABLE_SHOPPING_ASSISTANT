from models.product import Product
from sqlalchemy import or_

def get_products(limit=None, category=None):
    """Get products with optional filtering"""
    query = Product.query
    
    if category:
        query = query.filter_by(category=category)
    
    if limit:
        query = query.limit(limit)
    
    return query.all()

def search_products(query, category=None, min_score=0):
    """Search products by name, description, or category"""
    search_query = Product.query.filter(Product.sustainability_score >= min_score)
    
    if query:
        search_query = search_query.filter(
            or_(
                Product.name.ilike(f'%{query}%'),
                Product.description.ilike(f'%{query}%'),
                Product.brand.ilike(f'%{query}%')
            )
        )
    
    if category:
        search_query = search_query.filter_by(category=category)
    
    return search_query.all()

def filter_sustainable_products(min_score=80):
    """Filter products by sustainability score"""
    return Product.query.filter(Product.sustainability_score >= min_score)\
                       .order_by(Product.sustainability_score.desc())\
                       .all()

def get_product_recommendations(user_id, limit=5):
    """Get personalized sustainable product recommendations"""
    # Placeholder - implement your recommendation logic here
    # This could be based on user's past purchases, preferences, etc.
    return Product.query.filter(Product.sustainability_score >= 75)\
                       .limit(limit)\
                       .all()

# CHANGE PROJECT NAME: Link your existing product service functions here
# Copy your previous catalog and search business logic