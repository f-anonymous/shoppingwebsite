from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

from shop.models.user import User
from shop.models.product import Product
from shop.models.category import Category
from shop.models.cart import Cart
from shop.models.order import Order
from shop.models.order_item import OrderItem
from shop.models.favorite import Favorite
