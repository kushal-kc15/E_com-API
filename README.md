# E-commerce DRF API

A complete Django REST Framework API for e-commerce with JWT authentication, custom permissions, and advanced features.

## Features
- **Authentication**: JWT-based login/register with Profile management
- **Products**: Search, filter, pagination, stock management
- **Orders**: Creation, history, cancellation, and cart management
- **Wishlist & Reviews**: Full user interaction support
- **Advanced**: Throttling, Rate Limiting, Custom Permissions

## Quick Start

1. **Setup Environment**
   ```bash
   python -m venv venv
   .\venv\Scripts\activate  # Windows
   pip install -r requirements.txt
   ```

2. **Run Migrations**
   ```bash
   python manage.py migrate
   ```

3. **Create Admin**
   ```bash
   python manage.py createsuperuser
   ```

4. **Start Server**
   ```bash
   python manage.py runserver
   ```

API available at: `http://127.0.0.1:8000/api/`
Admin panel: `http://127.0.0.1:8000/admin/`

## Key Endpoints
- `POST /api/users/register/` - Register
- `GET /api/products/` - List Products
- `GET /api/cart/` - View Cart
- `POST /api/orders/create/` - Place Order

