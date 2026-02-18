# ShopVuln - Components & Schema Documentation

## Application Modules

### 1. Authentication Module (`routes/auth.py`)
**Purpose:** Handles user registration, login, and logout

**Routes:**
- `GET/POST /login` - User login (vulnerable to SQLi)
- `GET/POST /register` - User registration (mass assignment vulnerability)
- `GET /logout` - Session termination

**Key Functions:**
- `login()` - Authenticates users with SQL injection vulnerability
- `register()` - Creates new user accounts, accepts role parameter from form
- `logout()` - Clears session

---

### 2. Products Module (`routes/products.py`)
**Purpose:** Product catalog, search, and reviews

**Routes:**
- `GET /` - Homepage with featured products
- `GET /products` - Product listing with filtering
- `GET /products/<id>` - Product detail page
- `POST /products/<id>/review` - Submit product review (stored XSS)
- `GET /search` - Search products (SQL injection + reflected XSS)

**Key Functions:**
- `index()` - Displays homepage
- `products()` - Lists products with category/price filters
- `product_detail()` - Shows single product with reviews
- `add_review()` - Stores review without sanitization
- `search()` - Searches products with vulnerable SQL query

---

### 3. Cart & Checkout Module (`routes/cart.py`)
**Purpose:** Shopping cart and order processing

**Routes:**
- `GET /cart` - View cart contents
- `POST /cart/add` - Add item to cart (negative quantity vulnerability)
- `POST /cart/remove/<id>` - Remove cart item
- `GET/POST /checkout` - Checkout with discount codes (reuse vulnerability)

**Key Functions:**
- `cart()` - Displays user's cart
- `add_to_cart()` - Adds items, no quantity validation
- `remove_from_cart()` - Removes items from cart
- `checkout()` - Processes orders, applies discount codes without checking usage

---

### 4. Profile Module (`routes/profile.py`)
**Purpose:** User profile management and order history

**Routes:**
- `GET /profile` - View profile (exposes password hash)
- `GET/POST /profile/edit` - Edit profile (CSRF vulnerability)
- `POST /profile/avatar` - Upload avatar (insecure file upload)
- `GET /orders` - Order history (IDOR vulnerability)
- `GET /invoice/<id>` - View invoice (IDOR vulnerability)

**Key Functions:**
- `profile()` - Displays user information including password hash
- `edit_profile()` - Updates username/email without CSRF token
- `upload_avatar()` - Accepts any file type
- `orders()` - Shows orders without ownership validation
- `invoice()` - Generates invoices without access control

---

### 5. Admin Module (`routes/admin.py`)
**Purpose:** Administrative functions

**Routes:**
- `GET /admin` - Admin panel (broken access control)
- `POST /admin/delete_user/<id>` - Delete user
- `GET/POST /admin/add_product` - Add new product

**Key Functions:**
- `admin_panel()` - Displays admin dashboard, only checks if logged in (not if admin)
- `delete_user()` - Removes user from database
- `add_product()` - Creates new product

---

### 6. Download Module (`routes/download.py`)
**Purpose:** File downloads

**Routes:**
- `GET /download?file=<filename>` - Download file (path traversal vulnerability)

**Key Functions:**
- `download()` - Serves files without path sanitization

---

### 7. Database Module (`db.py`)
**Purpose:** SQLite database connection and initialization

**Key Functions:**
- `get_db()` - Returns database connection
- `close_db()` - Closes database connection
- `init_db()` - Creates all tables on first run

---

## Database Schema

### Table: `users`
Stores user account information.

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | INTEGER | PRIMARY KEY, AUTOINCREMENT | User ID |
| username | TEXT | NOT NULL, UNIQUE | Username for login |
| email | TEXT | NOT NULL, UNIQUE | User email |
| password | TEXT | NOT NULL | Password (plaintext or MD5 hash) |
| role | TEXT | DEFAULT 'user' | Role: 'user' or 'admin' |
| avatar | TEXT | DEFAULT 'default.png' | Avatar filename |

**Sample Data:**
```
id=1, username='admin', password='admin123', role='admin'
id=2, username='alice', password='alice123', role='user'
```

---

### Table: `products`
Stores product catalog.

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | INTEGER | PRIMARY KEY, AUTOINCREMENT | Product ID |
| name | TEXT | NOT NULL | Product name |
| description | TEXT | - | Product description |
| price | REAL | NOT NULL | Price in USD |
| stock | INTEGER | DEFAULT 100 | Available quantity |
| category | TEXT | - | Product category |
| image | TEXT | DEFAULT 'product.png' | Image filename |

**Sample Data:**
```
id=1, name='Laptop Pro X', price=999.99, stock=50, category='Electronics'
id=2, name='Wireless Mouse', price=29.99, stock=200, category='Electronics'
```

---

### Table: `orders`
Stores completed orders.

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | INTEGER | PRIMARY KEY, AUTOINCREMENT | Order ID |
| user_id | INTEGER | NOT NULL, FOREIGN KEY | References users(id) |
| total | REAL | NOT NULL | Total order amount |
| status | TEXT | DEFAULT 'pending' | Order status |
| created_at | TIMESTAMP | DEFAULT CURRENT_TIMESTAMP | Order date |

---

### Table: `order_items`
Stores individual items in each order.

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | INTEGER | PRIMARY KEY, AUTOINCREMENT | Item ID |
| order_id | INTEGER | NOT NULL, FOREIGN KEY | References orders(id) |
| product_id | INTEGER | NOT NULL, FOREIGN KEY | References products(id) |
| quantity | INTEGER | NOT NULL | Quantity purchased |
| price | REAL | NOT NULL | Price at time of purchase |

---

### Table: `cart`
Stores shopping cart items for logged-in users.

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | INTEGER | PRIMARY KEY, AUTOINCREMENT | Cart item ID |
| user_id | INTEGER | NOT NULL | References users(id) |
| product_id | INTEGER | NOT NULL | References products(id) |
| quantity | INTEGER | NOT NULL | Quantity in cart |

---

### Table: `reviews`
Stores product reviews.

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | INTEGER | PRIMARY KEY, AUTOINCREMENT | Review ID |
| user_id | INTEGER | NOT NULL | References users(id) |
| product_id | INTEGER | NOT NULL | References products(id) |
| comment | TEXT | NOT NULL | Review text (vulnerable to XSS) |
| rating | INTEGER | DEFAULT 5 | Star rating (1-5) |
| created_at | TIMESTAMP | DEFAULT CURRENT_TIMESTAMP | Review date |

---

### Table: `discount_codes`
Stores promotional discount codes.

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | INTEGER | PRIMARY KEY, AUTOINCREMENT | Code ID |
| code | TEXT | NOT NULL, UNIQUE | Discount code string |
| discount_percent | INTEGER | NOT NULL | Discount percentage |
| used | INTEGER | DEFAULT 0 | Usage flag (vulnerable to reuse) |

**Sample Data:**
```
code='SAVE10', discount_percent=10
code='HALFOFF', discount_percent=50
```

---

### Table: `flags`
Stores CTF flags for each vulnerability.

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| id | INTEGER | PRIMARY KEY, AUTOINCREMENT | Flag ID |
| name | TEXT | NOT NULL | Vulnerability name |
| value | TEXT | NOT NULL | CTF flag string |

**Sample Data:**
```
name='sqli_login', value='CTF{sql1_byp4ss_l0g1n}'
name='admin_panel', value='CTF{4dm1n_p4n3l_unl0ck3d}'
```

---

## Configuration Files

### `run.py`
Application entry point. Starts Flask development server on port 5001 with debug mode enabled (vulnerability).

### `seed.py`
Database seeding script. Populates tables with sample users, products, discount codes, and CTF flags.

### `reset.sh`
Reset script for CTF sessions. Deletes database, re-runs seed script.

### `requirements.txt`
Python dependencies:
```
flask==3.0.0
werkzeug==3.0.0
```

---

## Important Routes Summary

| Route | Method | Purpose | Vulnerabilities |
|-------|--------|---------|-----------------|
| `/login` | GET/POST | Login | SQL Injection |
| `/register` | GET/POST | Register | Mass Assignment |
| `/search` | GET | Search | SQL Injection, Reflected XSS |
| `/products/<id>` | GET | Product detail | Stored XSS (reviews) |
| `/cart/add` | POST | Add to cart | Negative quantity |
| `/checkout` | GET/POST | Checkout | Discount code reuse |
| `/profile/edit` | GET/POST | Edit profile | CSRF |
| `/profile/avatar` | POST | Upload avatar | Insecure file upload |
| `/orders` | GET | Order history | IDOR |
| `/invoice/<id>` | GET | View invoice | IDOR |
| `/admin` | GET | Admin panel | Broken access control |
| `/download` | GET | Download file | Path traversal |