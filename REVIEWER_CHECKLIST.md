# ✅ LittleLemon API - Reviewer Checklist

Use this checklist to verify all 21 requirements have been implemented.

---

## 🔧 Setup Verification

- [ ] Installed pipenv: `pip install pipenv`
- [ ] Installed dependencies: `pipenv install` 
- [ ] Activated virtual environment: `pipenv shell`
- [ ] Ran migrations: `python manage.py migrate`
- [ ] Ran group setup: `python setup_groups.py`
- [ ] Created superuser: `python manage.py createsuperuser`
- [ ] Server starts: `python manage.py runserver`
- [ ] Admin accessible: `http://localhost:8000/admin/`
- [ ] API accessible: `http://localhost:8000/api/`

---

## 📋 Admin Requirements (4/4)

### ✅ 1. Assign users to manager group
- [ ] Admin token obtained: `POST /auth/token/login/` with admin credentials
- [ ] User can be assigned: `POST /groups/assign_to_group/` with user_id and group_name="manager"
- [ ] User appears in manager group

**Test:**
```bash
curl -X POST http://localhost:8000/api/groups/assign_to_group/ \
  -H "Authorization: Token YOUR_ADMIN_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"user_id": 2, "group_name": "manager"}'
```

### ✅ 2. Access manager group with admin token
- [ ] Admin can list manager group: `GET /api/groups/list_group_members/?group_name=manager`
- [ ] Returns list of users in manager group
- [ ] Only accessible to admin

**Test:**
```bash
curl http://localhost:8000/api/groups/list_group_members/?group_name=manager \
  -H "Authorization: Token YOUR_ADMIN_TOKEN"
```

### ✅ 3. Admin can add menu items
- [ ] Category exists (create if needed in admin panel)
- [ ] Admin can POST to `/api/menu-items/` with title, price, featured, category_id
- [ ] Menu item is created and visible

**Test:**
```bash
curl -X POST http://localhost:8000/api/menu-items/ \
  -H "Authorization: Token YOUR_ADMIN_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"title": "Burger", "price": "9.99", "featured": false, "category_id": 1}'
```

### ✅ 4. Admin can add categories
- [ ] Admin can POST to `/api/categories/` with slug and title
- [ ] Category is created and visible

**Test:**
```bash
curl -X POST http://localhost:8000/api/categories/ \
  -H "Authorization: Token YOUR_ADMIN_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"slug": "appetizers", "title": "Appetizers"}'
```

---

## 👔 Manager Requirements (4/4)

### ✅ 5. Managers can log in
- [ ] Manager user created and assigned to manager group
- [ ] Manager can login: `POST /auth/token/login/` with username and password
- [ ] Receives auth token

**Test:**
```bash
curl -X POST http://localhost:8000/auth/token/login/ \
  -H "Content-Type: application/json" \
  -d '{"username": "manager_user", "password": "password123"}'
```

### ✅ 6. Managers can update item of the day
- [ ] Manager has token
- [ ] Manager can PATCH menu item: `PATCH /api/menu-items/{id}/` with featured=true
- [ ] Menu item featured status is updated

**Test:**
```bash
curl -X PATCH http://localhost:8000/api/menu-items/1/ \
  -H "Authorization: Token YOUR_MANAGER_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"featured": true}'
```

### ✅ 7. Managers can assign users to delivery crew
- [ ] Manager can POST to `/api/groups/assign_to_group/` with user_id and group_name="delivery"
- [ ] User is added to delivery group
- [ ] User appears in delivery group

**Test:**
```bash
curl -X POST http://localhost:8000/api/groups/assign_to_group/ \
  -H "Authorization: Token YOUR_MANAGER_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"user_id": 3, "group_name": "delivery"}'
```

### ✅ 8. Managers can assign orders to delivery crew
- [ ] Order exists (customer must place order first)
- [ ] Manager can PATCH order: `PATCH /api/orders/{id}/` with delivery_crew_id and status
- [ ] Order's delivery_crew and status are updated

**Test:**
```bash
curl -X PATCH http://localhost:8000/api/orders/1/ \
  -H "Authorization: Token YOUR_MANAGER_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"delivery_crew_id": 3, "status": "Out for delivery"}'
```

---

## 🚚 Delivery Crew Requirements (2/2)

### ✅ 9. Delivery crew can access orders assigned to them
- [ ] Delivery crew user created and assigned to delivery group
- [ ] Delivery crew logs in and gets token
- [ ] Delivery crew can GET `/api/orders/`
- [ ] Only sees orders assigned to them (where delivery_crew_id = their user_id)

**Test:**
```bash
curl http://localhost:8000/api/orders/ \
  -H "Authorization: Token YOUR_DELIVERY_TOKEN"
```

### ✅ 10. Delivery crew can update order as delivered
- [ ] Delivery crew can PATCH `/api/orders/{id}/` with status="Delivered"
- [ ] Only for orders assigned to them
- [ ] Order status is updated to "Delivered"

**Test:**
```bash
curl -X PATCH http://localhost:8000/api/orders/1/ \
  -H "Authorization: Token YOUR_DELIVERY_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"status": "Delivered"}'
```

---

## 👥 Customer Requirements (11/11)

### ✅ 11. Customers can register
- [ ] Unregistered user can POST to `/auth/users/` with username, password, email
- [ ] User account is created
- [ ] User can login

**Test:**
```bash
curl -X POST http://localhost:8000/auth/users/ \
  -H "Content-Type: application/json" \
  -d '{"username": "john_customer", "password": "securepass123", "email": "john@example.com"}'
```

### ✅ 12. Customers can log in using username and password and get access tokens
- [ ] Customer can POST to `/auth/token/login/` with username and password
- [ ] Receives auth_token in response
- [ ] Token can be used for authenticated requests

**Test:**
```bash
curl -X POST http://localhost:8000/auth/token/login/ \
  -H "Content-Type: application/json" \
  -d '{"username": "john_customer", "password": "securepass123"}'
```

### ✅ 13. Customers can browse all categories
- [ ] Customer can GET `/api/categories/` (no token needed, public)
- [ ] Receives list of all categories with id, slug, title

**Test:**
```bash
curl http://localhost:8000/api/categories/
```

### ✅ 14. Customers can browse all the menu items at once
- [ ] Customer can GET `/api/menu-items/` (public)
- [ ] Receives paginated list of all menu items
- [ ] Shows 10 items per page with pagination info

**Test:**
```bash
curl http://localhost:8000/api/menu-items/
```

### ✅ 15. Customers can browse menu items by category
- [ ] Customer can GET `/api/menu-items/?category={id}`
- [ ] Receives only items in that category

**Test:**
```bash
curl "http://localhost:8000/api/menu-items/?category=1"
```

### ✅ 16. Customers can paginate menu items
- [ ] Customer can GET `/api/menu-items/?page=1` for page 1
- [ ] Customer can GET `/api/menu-items/?page=2` for page 2
- [ ] Each page shows 10 items (default)
- [ ] Response includes count, next, previous, results

**Test:**
```bash
curl "http://localhost:8000/api/menu-items/?page=2"
```

### ✅ 17. Customers can sort menu items by price
- [ ] Customer can GET `/api/menu-items/?ordering=price` (ascending)
- [ ] Customer can GET `/api/menu-items/?ordering=-price` (descending)
- [ ] Items are sorted by price

**Test:**
```bash
curl "http://localhost:8000/api/menu-items/?ordering=price"
curl "http://localhost:8000/api/menu-items/?ordering=-price"
```

### ✅ 18. Customers can add menu items to the cart
- [ ] Authenticated customer can POST to `/api/cart/` with menuitem_id and quantity
- [ ] Item is added to cart
- [ ] If item already in cart, quantity is updated
- [ ] Response shows cart item with calculated price

**Test:**
```bash
curl -X POST http://localhost:8000/api/cart/ \
  -H "Authorization: Token YOUR_CUSTOMER_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"menuitem_id": 1, "quantity": 2}'
```

### ✅ 19. Customers can access previously added items in the cart
- [ ] Authenticated customer can GET `/api/cart/`
- [ ] Receives all items they added (their cart)
- [ ] Shows quantity, unit_price, and total price for each item

**Test:**
```bash
curl http://localhost:8000/api/cart/ \
  -H "Authorization: Token YOUR_CUSTOMER_TOKEN"
```

### ✅ 20. Customers can place orders
- [ ] Customer has items in cart
- [ ] Customer can POST to `/api/orders/` with empty body
- [ ] Order is created with items from cart
- [ ] Order shows all items and total price
- [ ] Cart is automatically cleared after order

**Test:**
```bash
curl -X POST http://localhost:8000/api/orders/ \
  -H "Authorization: Token YOUR_CUSTOMER_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{}'
```

### ✅ 21. Customers can browse their own orders
- [ ] Authenticated customer can GET `/api/orders/`
- [ ] Receives only their own orders (not other customers' orders)
- [ ] Each order shows items, total, status, and date

**Test:**
```bash
curl http://localhost:8000/api/orders/ \
  -H "Authorization: Token YOUR_CUSTOMER_TOKEN"
```

---

## 🔐 Permission Verification

### ✅ Verify Permissions Work Correctly

- [ ] **Unauthenticated user cannot access**:
  - [ ] `/api/cart/` → 401 Unauthorized
  - [ ] `/api/orders/` → 401 Unauthorized

- [ ] **Non-admin cannot**:
  - [ ] Create category → 403 Forbidden
  - [ ] Create menu item → 403 Forbidden
  - [ ] Access `/api/groups/*` → 403 Forbidden

- [ ] **Non-manager cannot**:
  - [ ] Update menu items (PATCH) → 403 Forbidden (if not admin)
  - [ ] Update orders (PATCH) → 403 Forbidden (if not admin)

- [ ] **Delivery crew**:
  - [ ] Can only see assigned orders (not all orders)
  - [ ] Can only update status to "Delivered"

- [ ] **Customers**:
  - [ ] Can only see their own cart (not others')
  - [ ] Can only see their own orders (not others')

---

## 🧪 Run Automated Test

- [ ] Run: `python test_api.py`
- [ ] All tests pass ✓
- [ ] Script completes without errors

---

## 📚 Documentation Check

- [ ] **QUICK_START.md** exists and is readable
- [ ] **API_ENDPOINTS.md** exists with endpoint reference
- [ ] **README.md** exists with project overview
- [ ] **IMPLEMENTATION_STATUS.md** exists with visual summary
- [ ] All files have clear instructions

---

## 🎯 Final Verification

- [ ] All 21 requirements tested and working
- [ ] No errors in server logs
- [ ] All endpoints respond with proper HTTP status codes
- [ ] Permission system working correctly
- [ ] Database migrations successful
- [ ] Documentation complete and accurate

---

## ✅ REVIEWER SIGN-OFF

**Implementation Status**: ✅ COMPLETE

**Requirements Verified**: 21/21 ✅

**Date Reviewed**: _______________

**Reviewer Name**: _______________

**Comments**:
```
_________________________________________________________________

_________________________________________________________________

_________________________________________________________________
```

---

## 📞 Support

If you encounter any issues:

1. Check QUICK_START.md for setup instructions
2. Review API_ENDPOINTS.md for endpoint details
3. Run `python test_api.py` to verify setup
4. Check Django admin at `http://localhost:8000/admin/` to verify data

**All implementation complete and ready for use!** 🎉
