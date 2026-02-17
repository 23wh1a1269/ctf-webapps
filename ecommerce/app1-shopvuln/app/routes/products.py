from flask import Blueprint, render_template, request, session, flash, redirect
from app.db import get_db

products_bp = Blueprint('products', __name__)

@products_bp.route('/')
def index():
    db = get_db()
    products = db.execute(
        "SELECT * FROM products LIMIT 8"
    ).fetchall()
    return render_template('index.html', products=products)


@products_bp.route('/products')
def products():
    db = get_db()
    category = request.args.get('category', '')
    sort = request.args.get('sort', '')
    min_price = request.args.get('min_price', '')
    max_price = request.args.get('max_price', '')

    query = "SELECT * FROM products WHERE 1=1"

    if category:
        query += f" AND category = '{category}'"
    if min_price:
        query += f" AND price >= {min_price}"
    if max_price:
        query += f" AND price <= {max_price}"
    if sort == 'price_asc':
        query += " ORDER BY price ASC"
    elif sort == 'price_desc':
        query += " ORDER BY price DESC"

    products = db.execute(query).fetchall()
    return render_template('products.html', products=products)


@products_bp.route('/products/<int:product_id>')
def product_detail(product_id):
    db = get_db()
    product = db.execute(
        "SELECT * FROM products WHERE id = ?", (product_id,)
    ).fetchone()

    reviews = db.execute(
        "SELECT reviews.*, users.username FROM reviews "
        "JOIN users ON reviews.user_id = users.id "
        "WHERE reviews.product_id = ?", (product_id,)
    ).fetchall()

    if not product:
        return "Product not found", 404

    return render_template('product_detail.html', product=product, reviews=reviews)


@products_bp.route('/search')
def search():
    db = get_db()
    query = request.args.get('q', '')
    results = []

    if query:
        # Vulnerability: SQL Injection in search
        sql = f"SELECT * FROM products WHERE name LIKE '%{query}%' OR description LIKE '%{query}%'"
        results = db.execute(sql).fetchall()

    return render_template('search.html', query=query, results=results)

@products_bp.route('/products/<int:product_id>/review', methods=['POST'])
def add_review(product_id):
    if 'user_id' not in session:
        flash('Please login to leave a review.', 'warning')
        return redirect('/login')

    comment = request.form.get('comment')
    rating = request.form.get('rating', 5)

    db = get_db()
    # Vulnerability: Stored XSS - comment stored without sanitization
    db.execute(
        "INSERT INTO reviews (user_id, product_id, comment, rating) VALUES (?, ?, ?, ?)",
        (session['user_id'], product_id, comment, rating)
    )
    db.commit()
    flash('Review submitted!', 'success')
    return redirect(f'/products/{product_id}')