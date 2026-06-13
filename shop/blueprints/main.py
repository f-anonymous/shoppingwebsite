from flask import Blueprint, jsonify, request, render_template
from shop.models.product import Product
from shop.models.category import Category

main_bp = Blueprint('main', __name__)


@main_bp.route('/', methods=['GET'])
def home():
    products = Product.query.all()
    return render_template('home.html', products=products)


@main_bp.route('/products', methods=['GET'])
def products():
    category_id = request.args.get('category_id')
    search = request.args.get('search')

    query = Product.query
    if category_id:
        query = query.filter_by(category_id=int(category_id))
    if search:
        query = query.filter(Product.name.ilike(f'%{search}%'))

    products = query.all()
    categories = Category.query.all()
    return render_template('products.html', products=products, categories=categories)


@main_bp.route('/product/<int:id>', methods=['GET'])
def product_detail(id):
    product = Product.query.get_or_404(id)
    return render_template('product_detail.html', product=product)
