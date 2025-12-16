from flask import Blueprint, render_template, request, jsonify
from models.product import Product
from services.catalog_service import get_products, search_products, filter_sustainable_products

catalog_bp = Blueprint('catalog', __name__)

@catalog_bp.route('/')
def index():
    """Main catalog page"""
    products = get_products()
    return render_template('catalog.html', products=products)

@catalog_bp.route('/search')
def search():
    """Search products"""
    query = request.args.get('q', '')
    category = request.args.get('category', '')
    min_score = request.args.get('min_score', 0, type=int)
    
    products = search_products(query, category, min_score)
    
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return jsonify([{
            'id': p.id,
            'name': p.name,
            'price': p.price,
            'sustainability_score': p.sustainability_score,
            'image_url': p.image_url
        } for p in products])
    
    return render_template('catalog.html', products=products, search_query=query)

@catalog_bp.route('/product/<int:product_id>')
def product_detail(product_id):
    """Product detail page"""
    product = Product.query.get_or_404(product_id)
    return render_template('product_detail.html', product=product)

@catalog_bp.route('/sustainable')
def sustainable_products():
    """Show highly sustainable products"""
    min_score = request.args.get('min_score', 80, type=int)
    products = filter_sustainable_products(min_score)
    return render_template('catalog.html', products=products, sustainable_filter=True)

# CHANGE PROJECT NAME: Link your existing product catalog routes here
# Add your previous product display and search logic