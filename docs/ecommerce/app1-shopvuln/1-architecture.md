# ShopVuln - Application Overview & Architecture

## Purpose
ShopVuln is an intentionally vulnerable e-commerce web application designed for CTF-style security training. It simulates a realistic online shopping platform with deliberately embedded vulnerabilities aligned to OWASP Top 10 and common web attack patterns.

## Theme
E-commerce platform selling electronics and accessories.

## Target Audience
- Security trainees (beginner to intermediate level)
- CTF participants
- Penetration testing students

---

## High-Level Architecture
```
┌─────────────────────────────────────────────────────────────┐
│                         CLIENT                               │
│                    (Web Browser)                             │
└───────────────────────────┬─────────────────────────────────┘
                            │ HTTP/HTTPS
                            │ Port 5001
┌───────────────────────────▼─────────────────────────────────┐
│                    FLASK WEB SERVER                          │
│                    (Python 3.10+)                            │
│  ┌─────────────────────────────────────────────────────┐   │
│  │           Application Layer (app/)                   │   │
│  │  ├── routes/                                         │   │
│  │  │   ├── auth.py      (login, register, logout)     │   │
│  │  │   ├── products.py  (browse, search, reviews)     │   │
│  │  │   ├── cart.py      (cart, checkout)              │   │
│  │  │   ├── profile.py   (profile, orders, invoice)    │   │
│  │  │   ├── admin.py     (admin panel)                 │   │
│  │  │   └── download.py  (file downloads)              │   │
│  │  ├── templates/       (Jinja2 HTML)                 │   │
│  │  ├── static/          (CSS, JS, uploads)            │   │
│  │  ├── db.py            (SQLite connection)           │   │
│  │  └── __init__.py      (app factory)                 │   │
│  └─────────────────────────────────────────────────────┘   │
└───────────────────────────┬─────────────────────────────────┘
                            │ SQL Queries
                            │
┌───────────────────────────▼─────────────────────────────────┐
│                    SQLite DATABASE                           │
│                  (instance/shop.db)                          │
│  ┌─────────────────────────────────────────────────────┐   │
│  │  Tables:                                             │   │
│  │  - users                                             │   │
│  │  - products                                          │   │
│  │  - orders                                            │   │
│  │  - order_items                                       │   │
│  │  - cart                                              │   │
│  │  - reviews                                           │   │
│  │  - discount_codes                                    │   │
│  │  - flags                                             │   │
│  └─────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────┘
```

---

## Technology Stack

| Component | Technology | Version |
|-----------|-----------|---------|
| Backend | Python + Flask | 3.10+ / Flask 3.0 |
| Frontend | HTML5 + Bootstrap 5 | 5.3.0 |
| Database | SQLite | 3.x |
| Templating | Jinja2 | (bundled with Flask) |
| Session Management | Flask sessions (cookie-based) | - |

---

## Key Components

### 1. Authentication System
- Session-based authentication
- Plaintext/MD5 password storage (intentionally weak)
- Role-based access (user/admin)

### 2. Product Catalog
- Product browsing and search
- Category filtering
- Product reviews (user-submitted)

### 3. Shopping Cart & Checkout
- Add/remove items
- Discount code application
- Order placement and history

### 4. User Profile
- Profile viewing/editing
- Order history and invoices
- Avatar upload functionality

### 5. Admin Panel
- User management
- Order management
- Product management

### 6. File Download System
- Product manuals and files
- Invoice generation

---

## Security Posture (Intentional Weaknesses)
This application contains **17 deliberately embedded vulnerabilities** across:
- Injection flaws (SQL Injection, XSS)
- Broken authentication and session management
- Broken access control (IDOR)
- Security misconfigurations
- Insecure file uploads
- Business logic flaws
- CSRF vulnerabilities
- Path traversal

See `3-vulnerability-catalogue.md` for complete details.

---

## Deployment Environment
- **OS:** Ubuntu 22.04 LTS
- **User:** ctfuser
- **Port:** 5001
- **Directory:** `/home/ctfuser/ctf-webapps/ecommerce/app1-shopvuln`
- **Database:** `/home/ctfuser/ctf-webapps/ecommerce/app1-shopvuln/instance/shop.db`
- **Virtual Environment:** `/home/ctfuser/ctf-webapps/ecommerce/app1-shopvuln/venv`