import re
from typing import List, Dict
from models.product import Product

def advanced_product_search(search_terms: str, filters: Dict = None) -> List[Product]:
    """
    Advanced search with multiple criteria
    Link your existing search functionality here
    """
    if filters is None:
        filters = {}
    
    query = Product.query
    
    # Text search
    if search_terms:
        terms = re.split(r'\s+', search_terms)
        for term in terms:
            query = query.filter(
                Product.name.ilike(f'%{term}%') |
                Product.description.ilike(f'%{term}%') |
                Product.brand.ilike(f'%{term}%')
            )
    
    # Sustainability filters
    if 'min_sustainability' in filters:
        query = query.filter(Product.sustainability_score >= filters['min_sustainability'])
    
    if 'max_carbon' in filters:
        query = query.filter(Product.carbon_footprint <= filters['max_carbon'])
    
    if 'category' in filters:
        query = query.filter(Product.category == filters['category'])
    
    # Price range
    if 'min_price' in filters:
        query = query.filter(Product.price >= filters['min_price'])
    
    if 'max_price' in filters:
        query = query.filter(Product.price <= filters['max_price'])
    
    return query.all()

def build_sustainability_filters(products: List[Product]) -> Dict:
    """Build filter options based on available products"""
    categories = set()
    min_score = 100
    max_score = 0
    
    for product in products:
        categories.add(product.category)
        min_score = min(min_score, product.sustainability_score or 0)
        max_score = max(max_score, product.sustainability_score or 0)
    
    return {
        'categories': sorted(list(categories)),
        'sustainability_range': (min_score, max_score),
        'price_range': (
            min(p.price for p in products),
            max(p.price for p in products)
        )
    }

# CHANGE PROJECT NAME: Link your existing search utility functions here
# Copy your previous search and filtering logic