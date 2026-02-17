import sqlite3
import os
import hashlib

DATABASE = os.path.join(os.path.dirname(__file__), 'instance', 'shop.db')

def seed():
    db = sqlite3.connect(DATABASE)
    cursor = db.cursor()

    # Users — password stored as MD5 (vulnerability: weak hashing)
    users = [
        ('admin', 'admin@shopvuln.com', hashlib.md5(b'admin123').hexdigest(), 'admin'),
        ('alice', 'alice@email.com', hashlib.md5(b'alice123').hexdigest(), 'user'),
        ('bob', 'bob@email.com', hashlib.md5(b'bob123').hexdigest(), 'user'),
        ('charlie', 'charlie@email.com', hashlib.md5(b'charlie123').hexdigest(), 'user'),
    ]
    cursor.executemany(
        "INSERT OR IGNORE INTO users (username, email, password, role) VALUES (?,?,?,?)",
        users
    )

    # Products
    products = [
        ('Laptop Pro X', 'High performance laptop', 999.99, 50, 'Electronics'),
        ('Wireless Mouse', 'Ergonomic wireless mouse', 29.99, 200, 'Electronics'),
        ('USB-C Hub', '7-in-1 USB-C Hub', 49.99, 150, 'Electronics'),
        ('Mechanical Keyboard', 'RGB mechanical keyboard', 89.99, 75, 'Electronics'),
        ('Monitor 27"', '4K IPS Monitor', 399.99, 30, 'Electronics'),
        ('Headphones', 'Noise cancelling headphones', 149.99, 60, 'Electronics'),
        ('Webcam HD', '1080p webcam', 69.99, 100, 'Electronics'),
        ('Desk Lamp', 'LED desk lamp with USB', 34.99, 120, 'Accessories'),
    ]
    cursor.executemany(
        "INSERT OR IGNORE INTO products (name, description, price, stock, category) VALUES (?,?,?,?,?)",
        products
    )

    # Discount codes
    codes = [
        ('SAVE10', 10, 0),
        ('HALFOFF', 50, 0),
        ('FREESHIP', 5, 0),
    ]
    cursor.executemany(
        "INSERT OR IGNORE INTO discount_codes (code, discount_percent, used) VALUES (?,?,?)",
        codes
    )

    # CTF Flags
    flags = [
        ('sqli_login', os.environ.get('FLAG_SQLI_LOGIN', 'CTF{sql1_byp4ss_l0g1n}')),
        ('sqli_search', os.environ.get('FLAG_SQLI_SEARCH', 'CTF{s3arch_1nj3ct10n}')),
        ('xss_stored', os.environ.get('FLAG_XSS_STORED', 'CTF{st0r3d_xss_r3v34l}')),
        ('idor_orders', os.environ.get('FLAG_IDOR_ORDERS', 'CTF{1d0r_0rd3r_acc3ss}')),
        ('admin_panel', os.environ.get('FLAG_ADMIN_PANEL', 'CTF{4dm1n_p4n3l_unl0ck3d}')),
    ]
    cursor.executemany(
        "INSERT OR IGNORE INTO flags (name, value) VALUES (?,?)",
        flags
    )

    db.commit()
    db.close()
    print("✅ Database seeded successfully!")

if __name__ == "__main__":
    seed()