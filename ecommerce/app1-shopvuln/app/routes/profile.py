import hashlib
import os
from flask import Blueprint, render_template, request, redirect, session, flash
from app.db import get_db

profile_bp = Blueprint('profile', __name__)

@profile_bp.route('/profile')
def profile():
    if 'user_id' not in session:
        flash('Please login to view your profile.', 'warning')
        return redirect('/login')

    db = get_db()
    user = db.execute(
        "SELECT * FROM users WHERE id = ?", (session['user_id'],)
    ).fetchone()

    return render_template('profile.html', user=user)


@profile_bp.route('/profile/edit', methods=['GET', 'POST'])
def edit_profile():
    if 'user_id' not in session:
        flash('Please login.', 'warning')
        return redirect('/login')

    db = get_db()
    user = db.execute(
        "SELECT * FROM users WHERE id = ?", (session['user_id'],)
    ).fetchone()

    if request.method == 'POST':
        username = request.form.get('username')
        email = request.form.get('email')

        # Vulnerability: CSRF - no token validation
        db.execute(
            "UPDATE users SET username = ?, email = ? WHERE id = ?",
            (username, email, session['user_id'])
        )
        db.commit()
        session['username'] = username
        flash('Profile updated successfully!', 'success')
        return redirect('/profile')

    return render_template('edit_profile.html', user=user)


@profile_bp.route('/profile/avatar', methods=['POST'])
def upload_avatar():
    if 'user_id' not in session:
        return redirect('/login')

    if 'avatar' not in request.files:
        flash('No file selected.', 'danger')
        return redirect('/profile')

    file = request.files['avatar']

    # Vulnerability: Insecure file upload - no file type validation
    filename = file.filename
    upload_path = os.path.join(
        os.path.dirname(__file__), '..', 'static', 'avatars', filename
    )

    os.makedirs(os.path.dirname(upload_path), exist_ok=True)
    file.save(upload_path)

    db = get_db()
    db.execute(
        "UPDATE users SET avatar = ? WHERE id = ?",
        (filename, session['user_id'])
    )
    db.commit()
    flash('Avatar uploaded successfully!', 'success')
    return redirect('/profile')


@profile_bp.route('/orders')
def orders():
    if 'user_id' not in session:
        flash('Please login to view orders.', 'warning')
        return redirect('/login')

    db = get_db()

    # Vulnerability: IDOR - no check that order belongs to current user
    order_id = request.args.get('id')
    if order_id:
        orders = db.execute(
            "SELECT * FROM orders WHERE id = ?", (order_id,)
        ).fetchall()
    else:
        orders = db.execute(
            "SELECT * FROM orders WHERE user_id = ?", (session['user_id'],)
        ).fetchall()

    return render_template('orders.html', orders=orders)


@profile_bp.route('/invoice/<int:order_id>')
def invoice(order_id):
    if 'user_id' not in session:
        return redirect('/login')

    db = get_db()

    # Vulnerability: IDOR - any logged in user can view any invoice
    order = db.execute(
        "SELECT orders.*, users.username, users.email "
        "FROM orders JOIN users ON orders.user_id = users.id "
        "WHERE orders.id = ?", (order_id,)
    ).fetchone()

    items = db.execute(
        "SELECT order_items.*, products.name "
        "FROM order_items JOIN products ON order_items.product_id = products.id "
        "WHERE order_items.order_id = ?", (order_id,)
    ).fetchall()

    if not order:
        return "Order not found", 404

    return render_template('invoice.html', order=order, items=items)