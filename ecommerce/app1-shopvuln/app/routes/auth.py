import hashlib
from flask import Blueprint, render_template, request, redirect, session, flash
from app.db import get_db

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        db = get_db()

        # Vulnerability: SQL Injection - raw string formatting, no hashing
        query = f"SELECT * FROM users WHERE username = '{username}' AND password = '{password}'"

        try:
            user = db.execute(query).fetchone()
        except Exception as e:
            flash(f'Database error: {str(e)}', 'danger')
            return render_template('login.html')

        if user:
            session['user_id'] = user['id']
            session['username'] = user['username']
            session['role'] = user['role']
            flash('Login successful!', 'success')
            return redirect('/')
        else:
            flash('Invalid username or password.', 'danger')

    return render_template('login.html')


@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        email = request.form['email']
        password = request.form['password']
        confirm = request.form['confirm_password']

        # Vulnerability: Mass Assignment - role taken directly from form
        role = request.form.get('role', 'user')

        if password != confirm:
            flash('Passwords do not match.', 'danger')
            return redirect('/register')

        # Vulnerability: MD5 weak hashing
        hashed = hashlib.md5(password.encode()).hexdigest()

        db = get_db()
        try:
            db.execute(
                "INSERT INTO users (username, email, password, role) VALUES (?, ?, ?, ?)",
                (username, email, hashed, role)
            )
            db.commit()
            flash('Account created! Please login.', 'success')
            return redirect('/login')
        except Exception as e:
            flash('Username or email already exists.', 'danger')

    return render_template('register.html')


@auth_bp.route('/logout')
def logout():
    session.clear()
    flash('You have been logged out.', 'info')
    return redirect('/login')