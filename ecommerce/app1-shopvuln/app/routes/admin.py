from flask import Blueprint, render_template, request, redirect, session, flash
from app.db import get_db

admin_bp = Blueprint('admin', __name__)

@admin_bp.route('/admin')
def admin_panel():
    # Vulnerability: Broken Access Control - only checks if logged in, not if admin
    if 'user_id' not in session:
        flash('Please login.', 'warning')
        return redirect('/login')

    db = get_db()
    users = db.execute("SELECT * FROM users").fetchall()
    orders = db.execute(
        "SELECT orders.*, users.username FROM orders "
        "JOIN users ON orders.user_id = users.id "
        "ORDER BY created_at DESC"
    ).fetchall()
    products = db.execute("SELECT * FROM products").fetchall()

    # Flag revealed in admin panel
    flag = db.execute(
        "SELECT value FROM flags WHERE name = 'admin_panel'"
    ).fetchone()

    return render_template('admin.html',
                           users=users,
                           orders=orders,
                           products=products,
                           flag=flag['value'] if flag else '')


@admin_bp.route('/admin/delete_user/<int:user_id>', methods=['POST'])
def delete_user(user_id):
    if 'user_id' not in session:
        return redirect('/login')

    db = get_db()
    db.execute("DELETE FROM users WHERE id = ?", (user_id,))
    db.commit()
    flash('User deleted.', 'success')
    return redirect('/admin')


@admin_bp.route('/admin/add_product', methods=['GET', 'POST'])
def add_product():
    if 'user_id' not in session:
        return redirect('/login')

    if request.method == 'POST':
        name = request.form.get('name')
        description = request.form.get('description')
        price = request.form.get('price')
        stock = request.form.get('stock')
        category = request.form.get('category')

        db = get_db()
        db.execute(
            "INSERT INTO products (name, description, price, stock, category) "
            "VALUES (?, ?, ?, ?, ?)",
            (name, description, price, stock, category)
        )
        db.commit()
        flash('Product added successfully!', 'success')
        return redirect('/admin')

    return render_template('add_product.html')