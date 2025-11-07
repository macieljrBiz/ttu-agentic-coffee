"""
Contoso Coffee and Tea - Flask Web Application
Main application file with routes and business logic
"""

import json
import os
from datetime import datetime
from functools import wraps
from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify
from werkzeug.security import generate_password_hash, check_password_hash
from dotenv import load_dotenv
from azure_openai_service import get_azure_openai_service

# Load environment variables from .env file
load_dotenv()

app = Flask(__name__)
app.secret_key = 'contoso-coffee-secret-key-change-in-production'

# Data file paths
DATA_DIR = 'data'
USERS_FILE = os.path.join(DATA_DIR, 'users.json')
PRODUCTS_FILE = os.path.join(DATA_DIR, 'products.json')
ORDERS_FILE = os.path.join(DATA_DIR, 'orders.json')


# Helper functions for JSON file operations
def load_json(filepath):
    """Load data from JSON file"""
    try:
        with open(filepath, 'r') as f:
            return json.load(f)
    except FileNotFoundError:
        return []


def save_json(filepath, data):
    """Save data to JSON file"""
    with open(filepath, 'w') as f:
        json.dump(data, f, indent=2)


# Authentication decorator
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('Please log in to access this page.', 'warning')
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function


# Routes
@app.route('/')
def index():
    """Home page with AI-powered recommendations"""
    products = load_json(PRODUCTS_FILE)
    featured_products = [p for p in products if p.get('featured', False)][:3]
    
    # Generate AI recommendation if user is logged in
    ai_recommendation = None
    if 'user_id' in session:
        try:
            # Get user profile
            users = load_json(USERS_FILE)
            user = next((u for u in users if u['id'] == session['user_id']), None)
            
            # Get user's recent orders
            all_orders = load_json(ORDERS_FILE)
            user_orders = [o for o in all_orders if o['user_id'] == session['user_id']]
            user_orders.sort(key=lambda x: x.get('created_at', ''), reverse=True)
            recent_orders = user_orders[:3]  # Last 3 orders
            
            # Get Azure OpenAI service and generate recommendation
            ai_service = get_azure_openai_service()
            if ai_service and user:
                ai_recommendation = ai_service.generate_order_recommendation(
                    user_profile=user,
                    recent_orders=recent_orders,
                    available_products=products
                )
        except Exception as e:
            print(f"Error generating AI recommendation: {str(e)}")
            ai_recommendation = None
    
    return render_template(
        'index.html',
        featured_products=featured_products,
        ai_recommendation=ai_recommendation
    )


@app.route('/register', methods=['GET', 'POST'])
def register():
    """User registration"""
    if request.method == 'POST':
        username = request.form.get('username')
        email = request.form.get('email')
        password = request.form.get('password')
        
        users = load_json(USERS_FILE)
        
        # Check if user already exists
        if any(u['username'] == username for u in users):
            flash('Username already exists.', 'error')
            return redirect(url_for('register'))
        
        if any(u['email'] == email for u in users):
            flash('Email already registered.', 'error')
            return redirect(url_for('register'))
        
        # Create new user
        new_user = {
            'id': len(users) + 1,
            'username': username,
            'email': email,
            'password': generate_password_hash(password),
            'created_at': datetime.now().isoformat()
        }
        
        users.append(new_user)
        save_json(USERS_FILE, users)
        
        flash('Registration successful! Please log in.', 'success')
        return redirect(url_for('login'))
    
    return render_template('register.html')


@app.route('/login', methods=['GET', 'POST'])
def login():
    """User login"""
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        users = load_json(USERS_FILE)
        user = next((u for u in users if u['username'] == username), None)
        
        if user and check_password_hash(user['password'], password):
            session['user_id'] = user['id']
            session['username'] = user['username']
            flash(f'Welcome back, {username}!', 'success')
            return redirect(url_for('index'))
        else:
            flash('Invalid username or password.', 'error')
    
    return render_template('login.html')


@app.route('/logout')
def logout():
    """User logout"""
    session.clear()
    flash('You have been logged out.', 'info')
    return redirect(url_for('index'))


@app.route('/products')
def products():
    """Product catalog"""
    products_list = load_json(PRODUCTS_FILE)
    category = request.args.get('category', 'all')
    
    if category != 'all':
        products_list = [p for p in products_list if p['category'] == category]
    
    return render_template('products.html', products=products_list, current_category=category)


@app.route('/product/<int:product_id>')
def product_detail(product_id):
    """Product detail page"""
    products_list = load_json(PRODUCTS_FILE)
    product = next((p for p in products_list if p['id'] == product_id), None)
    
    if not product:
        flash('Product not found.', 'error')
        return redirect(url_for('products'))
    
    return render_template('product_detail.html', product=product)


@app.route('/cart')
@login_required
def cart():
    """Shopping cart"""
    cart_items = session.get('cart', [])
    products_list = load_json(PRODUCTS_FILE)
    
    # Enrich cart items with product details
    cart_with_details = []
    total = 0
    
    for item in cart_items:
        product = next((p for p in products_list if p['id'] == item['product_id']), None)
        if product:
            cart_item = {
                'product_id': item['product_id'],
                'name': product['name'],
                'price': product['price'],
                'quantity': item['quantity'],
                'subtotal': product['price'] * item['quantity']
            }
            cart_with_details.append(cart_item)
            total += cart_item['subtotal']
    
    return render_template('cart.html', cart_items=cart_with_details, total=total)


@app.route('/add_to_cart/<int:product_id>', methods=['POST'])
@login_required
def add_to_cart(product_id):
    """Add product to cart"""
    quantity = int(request.form.get('quantity', 1))
    
    cart = session.get('cart', [])
    
    # Check if product already in cart
    existing_item = next((item for item in cart if item['product_id'] == product_id), None)
    
    if existing_item:
        existing_item['quantity'] += quantity
    else:
        cart.append({'product_id': product_id, 'quantity': quantity})
    
    session['cart'] = cart
    flash('Product added to cart!', 'success')
    
    return redirect(url_for('products'))


@app.route('/update_cart/<int:product_id>', methods=['POST'])
@login_required
def update_cart(product_id):
    """Update cart item quantity"""
    quantity = int(request.form.get('quantity', 0))
    cart = session.get('cart', [])
    
    if quantity <= 0:
        cart = [item for item in cart if item['product_id'] != product_id]
    else:
        item = next((item for item in cart if item['product_id'] == product_id), None)
        if item:
            item['quantity'] = quantity
    
    session['cart'] = cart
    flash('Cart updated!', 'success')
    
    return redirect(url_for('cart'))


@app.route('/remove_from_cart/<int:product_id>')
@login_required
def remove_from_cart(product_id):
    """Remove product from cart"""
    cart = session.get('cart', [])
    cart = [item for item in cart if item['product_id'] != product_id]
    session['cart'] = cart
    
    flash('Product removed from cart.', 'info')
    return redirect(url_for('cart'))


@app.route('/checkout', methods=['GET', 'POST'])
@login_required
def checkout():
    """Checkout process"""
    cart = session.get('cart', [])
    
    if not cart:
        flash('Your cart is empty.', 'warning')
        return redirect(url_for('products'))
    
    if request.method == 'POST':
        # Process order
        products_list = load_json(PRODUCTS_FILE)
        orders = load_json(ORDERS_FILE)
        
        # Calculate total and prepare order items
        order_items = []
        total = 0
        
        for item in cart:
            product = next((p for p in products_list if p['id'] == item['product_id']), None)
            if product:
                order_items.append({
                    'product_id': item['product_id'],
                    'name': product['name'],
                    'price': product['price'],
                    'quantity': item['quantity'],
                    'subtotal': product['price'] * item['quantity']
                })
                total += product['price'] * item['quantity']
        
        # Create order
        new_order = {
            'id': len(orders) + 1,
            'user_id': session['user_id'],
            'items': order_items,
            'total': total,
            'shipping_address': request.form.get('address'),
            'status': 'pending',
            'created_at': datetime.now().isoformat()
        }
        
        orders.append(new_order)
        save_json(ORDERS_FILE, orders)
        
        # Clear cart
        session['cart'] = []
        
        flash(f'Order #{new_order["id"]} placed successfully!', 'success')
        return redirect(url_for('order_confirmation', order_id=new_order['id']))
    
    # Calculate cart total for display
    products_list = load_json(PRODUCTS_FILE)
    total = 0
    for item in cart:
        product = next((p for p in products_list if p['id'] == item['product_id']), None)
        if product:
            total += product['price'] * item['quantity']
    
    return render_template('checkout.html', total=total)


@app.route('/order_confirmation/<int:order_id>')
@login_required
def order_confirmation(order_id):
    """Order confirmation page"""
    orders = load_json(ORDERS_FILE)
    order = next((o for o in orders if o['id'] == order_id and o['user_id'] == session['user_id']), None)
    
    if not order:
        flash('Order not found.', 'error')
        return redirect(url_for('index'))
    
    return render_template('order_confirmation.html', order=order)


@app.route('/orders')
@login_required
def orders():
    """User's order history"""
    all_orders = load_json(ORDERS_FILE)
    user_orders = [o for o in all_orders if o['user_id'] == session['user_id']]
    user_orders.sort(key=lambda x: x['created_at'], reverse=True)
    
    return render_template('orders.html', orders=user_orders)


@app.route('/service', methods=['GET', 'POST'])
def service():
    """Pre-order service for in-store pickup"""
    if request.method == 'POST':
        if 'user_id' not in session:
            flash('Please log in to place a pre-order.', 'warning')
            return redirect(url_for('login'))
        
        # Process pre-order
        orders = load_json(ORDERS_FILE)
        
        beverage = request.form.get('beverage')
        size = request.form.get('size')
        pickup_time = request.form.get('pickup_time')
        special_instructions = request.form.get('special_instructions', '')
        
        # Price mapping
        size_prices = {'small': 3.99, 'medium': 4.99, 'large': 5.99}
        
        new_order = {
            'id': len(orders) + 1,
            'user_id': session['user_id'],
            'type': 'pre-order',
            'items': [{
                'name': f'{size.capitalize()} {beverage}',
                'price': size_prices.get(size, 4.99),
                'quantity': 1
            }],
            'total': size_prices.get(size, 4.99),
            'pickup_time': pickup_time,
            'special_instructions': special_instructions,
            'status': 'pending',
            'created_at': datetime.now().isoformat()
        }
        
        orders.append(new_order)
        save_json(ORDERS_FILE, orders)
        
        flash(f'Pre-order #{new_order["id"]} placed! Pick up at {pickup_time}.', 'success')
        return redirect(url_for('orders'))
    
    return render_template('service.html')


if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
