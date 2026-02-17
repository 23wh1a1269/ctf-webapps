from flask import Blueprint, render_template, request, redirect, session, flash
from app.db import get_db

cart_bp = Blueprint('cart', __name__)

@cart_bp.route('/cart')
def cart():
    if 'user_id' not in session:
        flash('Please login to view your cart.', 'warning')
        return redirect('/login')

    db = get_db()
    items = db.execute(
        "SELECT cart.*, products.name, products.price "
        "FROM cart JOIN products ON cart.product_id = products.id "
        "WHERE cart.user_id = ?", (session['user_id'],)
    ).fetchall()

    total = sum(item['price'] * item['quantity'] for item in items)
    return render_template('cart.html', items=items, total=total)


@cart_bp.route('/cart/add', methods=['POST'])
def add_to_cart():
    if 'user_id' not in session:
        flash('Please login to add items to cart.', 'warning')
        return redirect('/login')

    product_id = request.form.get('product_id')
    # Vulnerability: Business Logic - no validation on quantity
    # User can send negative quantity to reduce total price
    quantity = int(request.form.get('quantity', 1))

    db = get_db()
    existing = db.execute(
        "SELECT * FROM cart WHERE user_id = ? AND product_id = ?",
        (session['user_id'], product_id)
    ).fetchone()

    if existing:
        db.execute(
            "UPDATE cart SET quantity = quantity + ? WHERE user_id = ? AND product_id = ?",
            (quantity, session['user_id'], product_id)
        )
    else:
        db.execute(
            "INSERT INTO cart (user_id, product_id, quantity) VALUES (?, ?, ?)",
            (session['user_id'], product_id, quantity)
        )

    db.commit()
    flash('Item added to cart!', 'success')
    return redirect('/cart')


@cart_bp.route('/cart/remove/<int:item_id>', methods=['POST'])
def remove_from_cart(item_id):
    if 'user_id' not in session:
        return redirect('/login')

    db = get_db()
    db.execute("DELETE FROM cart WHERE id = ?", (item_id,))
    db.commit()
    flash('Item removed from cart.', 'info')
    return redirect('/cart')


@cart_bp.route('/checkout', methods=['GET', 'POST'])
def checkout():
    if 'user_id' not in session:
        flash('Please login to checkout.', 'warning')
        return redirect('/login')

    db = get_db()
    items = db.execute(
        "SELECT cart.*, products.name, products.price "
        "FROM cart JOIN products ON cart.product_id = products.id "
        "WHERE cart.user_id = ?", (session['user_id'],)
    ).fetchall()

    if not items:
        flash('Your cart is empty.', 'warning')
        return redirect('/cart')

    total = sum(item['price'] * item['quantity'] for item in items)
    discount = 0

    if request.method == 'POST':
        code = request.form.get('discount_code', '').strip()

        if code:
            # Vulnerability: discount code reuse - no proper check
            discount_row = db.execute(
                "SELECT * FROM discount_codes WHERE code = ?", (code,)
            ).fetchone()

            if discount_row:
                discount = (discount_row['discount_percent'] / 100) * total
                flash(f'Discount applied! You saved ${discount:.2f}', 'success')
            else:
                flash('Invalid discount code.', 'danger')

        final_total = total - discount

        # Create order
        db.execute(
            "INSERT INTO orders (user_id, total, status) VALUES (?, ?, ?)",
            (session['user_id'], final_total, 'completed')
        )
        order = db.execute("SELECT last_insert_rowid()").fetchone()[0]

        for item in items:
            db.execute(
                "INSERT INTO order_items (order_id, product_id, quantity, price) "
                "VALUES (?, ?, ?, ?)",
                (order, item['product_id'], item['quantity'], item['price'])
            )

        # Clear cart
        db.execute("DELETE FROM cart WHERE user_id = ?", (session['user_id'],))
        db.commit()

        flash(f'Order placed successfully! Total: ${final_total:.2f}', 'success')
        return redirect('/orders')

    return render_template('checkout.html', items=items, total=total)