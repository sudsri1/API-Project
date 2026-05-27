# LittleLemon API - Quick Start Guide

## Setup

### 1. Install Dependencies
```bash
cd LittleLemon
pip install pipenv
pipenv install
pipenv shell
```

### 2. Run Migrations
```bash
python manage.py migrate
```

### 3. Initialize Groups
```bash
python setup_groups.py
```

### 4. Create Admin User
```bash
python manage.py createsuperuser
# Enter username, email, and password when prompted
```

### 5. Start Server
```bash
python manage.py runserver
```

The API will be available at: `http://localhost:8000/api/`
Admin panel: `http://localhost:8000/admin/`

---

## Step-by-Step Usage Examples

### For Admins

#### 1. Login to Admin Panel
- Open browser: `http://localhost:8000/admin/`
- Enter your superuser credentials

#### 2. Create Categories
- Click on "Categories" in admin panel
- Click "Add Category"
- Fill in slug and title
- Example:
  - Slug: `appetizers`
  - Title: `Appetizers`

#### 3. Create Menu Items
- Click on "Menu items" in admin panel
- Click "Add Menu Item"
- Fill in details:
  - Title: `Burger`
  - Price: `9.99`
  - Featured: ☐ (uncheck for regular items)
  - Category: Select the category you created

#### 4. Create Users (Managers/Delivery Staff)
- Click on "Users" in admin panel
- Click "Add User"
- Set username and password
- Click Save

#### 5. Assign Users to Groups (via API)
Using curl or Postman:

```bash
# Get your admin token first
curl -X POST http://localhost:8000/auth/token/login/ \
  -H "Content-Type: application/json" \
  -d '{"username": "your_admin_username", "password": "your_admin_password"}'

# Response will include: {"auth_token": "your_token_here"}

# Then assign user to manager group
curl -X POST http://localhost:8000/api/groups/assign_to_group/ \
  -H "Authorization: Token your_token_here" \
  -H "Content-Type: application/json" \
  -d '{"user_id": 2, "group_name": "manager"}'
```

---

### For Managers

#### 1. Login
```bash
curl -X POST http://localhost:8000/auth/token/login/ \
  -H "Content-Type: application/json" \
  -d '{"username": "manager_username", "password": "manager_password"}'

# Save the returned token
```

#### 2. Set Item of the Day (Featured)
```bash
curl -X PATCH http://localhost:8000/api/menu-items/1/ \
  -H "Authorization: Token your_manager_token" \
  -H "Content-Type: application/json" \
  -d '{"featured": true}'
```

#### 3. View All Orders
```bash
curl -X GET http://localhost:8000/api/orders/ \
  -H "Authorization: Token your_manager_token"
```

#### 4. Assign Order to Delivery Crew
```bash
curl -X PATCH http://localhost:8000/api/orders/1/ \
  -H "Authorization: Token your_manager_token" \
  -H "Content-Type: application/json" \
  -d '{"delivery_crew_id": 3, "status": "Out for delivery"}'
```

#### 5. Assign User to Delivery Crew
```bash
curl -X POST http://localhost:8000/api/groups/assign_to_group/ \
  -H "Authorization: Token your_manager_token" \
  -H "Content-Type: application/json" \
  -d '{"user_id": 3, "group_name": "delivery"}'
```

---

### For Customers

#### 1. Register
```bash
curl -X POST http://localhost:8000/auth/users/ \
  -H "Content-Type: application/json" \
  -d '{
    "username": "john_customer",
    "password": "securepass123",
    "email": "john@example.com"
  }'
```

#### 2. Login
```bash
curl -X POST http://localhost:8000/auth/token/login/ \
  -H "Content-Type: application/json" \
  -d '{"username": "john_customer", "password": "securepass123"}'

# Save the returned token
```

#### 3. Browse Categories
```bash
curl -X GET http://localhost:8000/api/categories/ \
  -H "Authorization: Token your_customer_token"
```

#### 4. Browse All Menu Items
```bash
curl -X GET http://localhost:8000/api/menu-items/ \
  -H "Authorization: Token your_customer_token"
```

#### 5. Browse Items by Category
```bash
# First get category ID (from step 3, let's say it's 1)
curl -X GET "http://localhost:8000/api/menu-items/?category=1" \
  -H "Authorization: Token your_customer_token"
```

#### 6. Sort Menu Items by Price
```bash
# Ascending order
curl -X GET "http://localhost:8000/api/menu-items/?ordering=price" \
  -H "Authorization: Token your_customer_token"

# Descending order
curl -X GET "http://localhost:8000/api/menu-items/?ordering=-price" \
  -H "Authorization: Token your_customer_token"
```

#### 7. Browse with Pagination
```bash
# Get specific page (10 items per page)
curl -X GET "http://localhost:8000/api/menu-items/?page=2" \
  -H "Authorization: Token your_customer_token"
```

#### 8. Add Items to Cart
```bash
# Add item with ID 1, quantity 2
curl -X POST http://localhost:8000/api/cart/ \
  -H "Authorization: Token your_customer_token" \
  -H "Content-Type: application/json" \
  -d '{"menuitem_id": 1, "quantity": 2}'

# If item already in cart, quantity will be updated
curl -X POST http://localhost:8000/api/cart/ \
  -H "Authorization: Token your_customer_token" \
  -H "Content-Type: application/json" \
  -d '{"menuitem_id": 1, "quantity": 3}'
```

#### 9. View Cart
```bash
curl -X GET http://localhost:8000/api/cart/ \
  -H "Authorization: Token your_customer_token"
```

#### 10. Remove Item from Cart
```bash
# Get cart item ID from step 9 (let's say it's 1)
curl -X DELETE http://localhost:8000/api/cart/1/ \
  -H "Authorization: Token your_customer_token"
```

#### 11. Clear Entire Cart
```bash
curl -X DELETE http://localhost:8000/api/cart/clear_cart/ \
  -H "Authorization: Token your_customer_token"
```

#### 12. Place Order
```bash
# Creates order from all items in cart
curl -X POST http://localhost:8000/api/orders/ \
  -H "Authorization: Token your_customer_token" \
  -H "Content-Type: application/json" \
  -d '{}'

# Cart will be automatically cleared after order creation
```

#### 13. View Your Orders
```bash
curl -X GET http://localhost:8000/api/orders/ \
  -H "Authorization: Token your_customer_token"
```

#### 14. View Orders (with sorting)
```bash
# Sort by date (newest first)
curl -X GET "http://localhost:8000/api/orders/?ordering=-date" \
  -H "Authorization: Token your_customer_token"

# Sort by status
curl -X GET "http://localhost:8000/api/orders/?ordering=status" \
  -H "Authorization: Token your_customer_token"
```

---

### For Delivery Crew

#### 1. Login
```bash
curl -X POST http://localhost:8000/auth/token/login/ \
  -H "Content-Type: application/json" \
  -d '{"username": "delivery_username", "password": "delivery_password"}'

# Save the token
```

#### 2. View Your Assigned Orders
```bash
curl -X GET http://localhost:8000/api/orders/ \
  -H "Authorization: Token your_delivery_token"

# Only shows orders assigned to you
```

#### 3. Mark Order as Delivered
```bash
# Update order status to "Delivered"
curl -X PATCH http://localhost:8000/api/orders/1/ \
  -H "Authorization: Token your_delivery_token" \
  -H "Content-Type: application/json" \
  -d '{"status": "Delivered"}'
```

---

## Using Postman (Alternative to curl)

Instead of curl, you can use Postman for easier testing:

1. Download Postman from https://www.postman.com/downloads/
2. Create a new collection "LittleLemon"
3. For each endpoint, create a request:
   - Set method (GET, POST, PATCH, DELETE)
   - Set URL (e.g., http://localhost:8000/api/categories/)
   - Go to "Headers" tab
   - Add: Key: `Authorization`, Value: `Token your_token_here`
   - Go to "Body" tab (for POST/PATCH requests)
   - Select "raw" and "JSON"
   - Paste the JSON data

---

## Common Errors & Solutions

### 401 Unauthorized
- **Problem**: Token is missing or invalid
- **Solution**: Include the `Authorization: Token your_token` header

### 403 Forbidden
- **Problem**: User doesn't have permission
- **Solution**: Ensure user is in the correct group (manager/delivery) or is admin

### 400 Bad Request
- **Problem**: Cart is empty when placing order
- **Solution**: Add items to cart first using POST /cart/

### 404 Not Found
- **Problem**: Item/order doesn't exist
- **Solution**: Check the ID is correct

---

## Tips

1. **Save tokens** - After login, save the token in a text file for repeated requests
2. **Use variables** - In Postman, create variables for base URL, tokens, and IDs
3. **Test progression** - Follow the customer flow above to understand the system
4. **Check admin panel** - Use Django admin to verify data was created correctly

---

## Testing Script

Run the included test script to verify everything works:

```bash
python test_api.py
```

This will:
- Test public endpoints
- Register a new customer
- Login with the customer
- Browse categories and items
- Add items to cart
- Place an order
- View orders
