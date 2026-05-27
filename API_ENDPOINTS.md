# LittleLemon API Endpoints

This document describes all available API endpoints and their requirements.

## Base URL
```
http://localhost:8000/api/
```

## Authentication
All endpoints use token-based authentication (except public endpoints).
- Obtain token: `POST /auth/token/login/` with username and password
- Use token: Add `Authorization: Token <your_token>` header to requests

---

## Admin Endpoints

### 1. User Management

#### Assign user to manager group
- **Endpoint**: `POST /groups/assign_to_group/`
- **Permission**: Admin only
- **Request Body**:
```json
{
    "user_id": 1,
    "group_name": "manager"
}
```
- **Response**: 200 OK with success message

#### Remove user from group
- **Endpoint**: `POST /groups/remove_from_group/`
- **Permission**: Admin only
- **Request Body**:
```json
{
    "user_id": 1,
    "group_name": "manager"
}
```

#### List group members
- **Endpoint**: `GET /groups/list_group_members/?group_name=manager`
- **Permission**: Admin only
- **Response**: List of users in the group

### 2. Menu Management

#### Create category
- **Endpoint**: `POST /categories/`
- **Permission**: Admin only
- **Request Body**:
```json
{
    "slug": "appetizers",
    "title": "Appetizers"
}
```

#### List categories
- **Endpoint**: `GET /categories/`
- **Permission**: Public
- **Query Params**: None
- **Response**: List of all categories

#### Create menu item
- **Endpoint**: `POST /menu-items/`
- **Permission**: Admin only
- **Request Body**:
```json
{
    "title": "Burger",
    "price": "9.99",
    "featured": false,
    "category_id": 1
}
```

#### List menu items
- **Endpoint**: `GET /menu-items/`
- **Permission**: Public
- **Query Params**:
  - `category`: Filter by category ID
  - `featured`: Filter by featured status (true/false)
  - `search`: Search by title
  - `ordering`: Sort by `price` or `title`
  - `page`: Page number for pagination

#### Update menu item (Featured items)
- **Endpoint**: `PATCH /menu-items/{id}/`
- **Permission**: Admin/Manager
- **Request Body**:
```json
{
    "featured": true
}
```

---

## Manager Endpoints

### Login (via djoser)
- **Endpoint**: `POST /auth/token/login/`
- **Request Body**:
```json
{
    "username": "manager_user",
    "password": "password123"
}
```
- **Response**: Token for authentication

### Delivery Crew Management

#### Assign user to delivery crew
- **Endpoint**: `POST /groups/assign_to_group/`
- **Permission**: Manager/Admin
- **Request Body**:
```json
{
    "user_id": 2,
    "group_name": "delivery"
}
```

### Order Management

#### Assign order to delivery crew
- **Endpoint**: `PATCH /orders/{id}/`
- **Permission**: Manager
- **Request Body**:
```json
{
    "delivery_crew_id": 3,
    "status": "Out for delivery"
}
```

#### List all orders
- **Endpoint**: `GET /orders/`
- **Permission**: Manager
- **Response**: All orders with filtering by status and date

---

## Delivery Crew Endpoints

### View assigned orders
- **Endpoint**: `GET /orders/`
- **Permission**: Delivery crew (automatic filtering)
- **Response**: Only orders assigned to current user

### Update order as delivered
- **Endpoint**: `PATCH /orders/{id}/`
- **Permission**: Delivery crew (only their orders)
- **Request Body**:
```json
{
    "status": "Delivered"
}
```

---

## Customer Endpoints

### Authentication

#### Register
- **Endpoint**: `POST /auth/users/`
- **Permission**: Public
- **Request Body**:
```json
{
    "username": "customer_user",
    "password": "password123",
    "email": "customer@example.com"
}
```

#### Login
- **Endpoint**: `POST /auth/token/login/`
- **Request Body**:
```json
{
    "username": "customer_user",
    "password": "password123"
}
```
- **Response**: Token for authentication

### Browse Menu

#### List categories
- **Endpoint**: `GET /categories/`
- **Permission**: Public
- **Response**: All categories with id, slug, title

#### List all menu items
- **Endpoint**: `GET /menu-items/`
- **Permission**: Public
- **Query Params**:
  - `page`: Page number (default page 1, 10 items per page)
  - `ordering`: Sort by `price` or `title`

#### Filter by category
- **Endpoint**: `GET /menu-items/?category=1`
- **Permission**: Public
- **Response**: Menu items in specified category

#### Sort by price
- **Endpoint**: `GET /menu-items/?ordering=price`
- **Permission**: Public
- **Response**: Menu items sorted by price ascending
- **For descending**: `?ordering=-price`

### Cart Management

#### View cart
- **Endpoint**: `GET /cart/`
- **Permission**: Authenticated customer
- **Response**: All items in user's cart

#### Add item to cart
- **Endpoint**: `POST /cart/`
- **Permission**: Authenticated customer
- **Request Body**:
```json
{
    "menuitem_id": 1,
    "quantity": 2
}
```
- **Note**: If item already in cart, quantity is updated

#### Remove item from cart
- **Endpoint**: `DELETE /cart/{id}/`
- **Permission**: Authenticated customer
- **Response**: 204 No Content

#### Clear entire cart
- **Endpoint**: `DELETE /cart/clear_cart/`
- **Permission**: Authenticated customer
- **Response**: 204 No Content

### Order Management

#### Place order
- **Endpoint**: `POST /orders/`
- **Permission**: Authenticated customer
- **Request Body**: Empty (creates order from cart)
```json
{}
```
- **Response**: Created order with order items and total
- **Note**: Clears cart after order creation

#### View own orders
- **Endpoint**: `GET /orders/`
- **Permission**: Authenticated customer
- **Query Params**:
  - `ordering`: Sort by `date` or `status`
- **Response**: Customer's orders with order items

---

## Response Formats

### Success Response (200 OK)
```json
{
    "id": 1,
    "title": "Burger",
    "price": "9.99",
    "featured": true,
    "category": {
        "id": 1,
        "slug": "appetizers",
        "title": "Appetizers"
    }
}
```

### Error Response (400 Bad Request)
```json
{
    "error": "Cart is empty"
}
```

### Paginated Response (200 OK)
```json
{
    "count": 100,
    "next": "http://localhost:8000/api/menu-items/?page=2",
    "previous": null,
    "results": [
        {
            "id": 1,
            "title": "Burger",
            ...
        }
    ]
}
```

---

## Setup Instructions

### 1. Install Dependencies
```bash
cd LittleLemon
pip install pipenv
pipenv install
pipenv shell
```

### 2. Apply Migrations
```bash
python manage.py migrate
```

### 3. Setup Groups
```bash
python setup_groups.py
```

### 4. Create Superuser (Admin)
```bash
python manage.py createsuperuser
```

### 5. Run Server
```bash
python manage.py runserver
```

### 6. Access Admin Panel
- Navigate to: `http://localhost:8000/admin/`
- Login with superuser credentials
- Create categories and menu items

### 7. Test API
- Use Postman, curl, or any API client
- First, register a customer user or login with admin token
- Test each endpoint according to the specifications above

---

## Permission Rules Summary

| Endpoint | Public | Auth | Admin | Manager | Delivery | Customer |
|----------|--------|------|-------|---------|----------|----------|
| GET /categories | ✓ | - | ✓ | ✓ | ✓ | ✓ |
| POST /categories | - | - | ✓ | - | - | - |
| GET /menu-items | ✓ | - | ✓ | ✓ | ✓ | ✓ |
| POST /menu-items | - | - | ✓ | - | - | - |
| PATCH /menu-items | - | - | ✓ | ✓ | - | - |
| GET /cart | - | ✓ | - | - | - | ✓ |
| POST /cart | - | ✓ | - | - | - | ✓ |
| DELETE /cart | - | ✓ | - | - | - | ✓ |
| GET /orders | - | ✓ | ✓ | ✓ | ✓ | ✓ |
| POST /orders | - | ✓ | - | - | - | ✓ |
| PATCH /orders | - | - | - | ✓ | ✓ | - |
| POST /groups/* | - | - | ✓ | - | - | - |
| GET /groups/* | - | - | ✓ | - | - | - |
