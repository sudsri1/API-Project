#!/usr/bin/env python
"""
Test script for LittleLemon API
Run this after starting the development server to test all endpoints
"""

import requests
import json

BASE_URL = "http://localhost:8000/api"
AUTH_URL = "http://localhost:8000/auth"

# Color codes for output
GREEN = '\033[92m'
RED = '\033[91m'
YELLOW = '\033[93m'
RESET = '\033[0m'

def print_success(msg):
    print(f"{GREEN}✓ {msg}{RESET}")

def print_error(msg):
    print(f"{RED}✗ {msg}{RESET}")

def print_info(msg):
    print(f"{YELLOW}ℹ {msg}{RESET}")

def test_public_endpoints():
    """Test public endpoints that don't require authentication"""
    print("\n" + "="*50)
    print("Testing PUBLIC Endpoints")
    print("="*50)
    
    # Test categories
    print("\n1. Get Categories")
    response = requests.get(f"{BASE_URL}/categories/")
    if response.status_code == 200:
        print_success("GET /categories/ - 200 OK")
        print(f"   Found {len(response.json())} categories")
    else:
        print_error(f"GET /categories/ - {response.status_code}")
    
    # Test menu items
    print("\n2. Get Menu Items")
    response = requests.get(f"{BASE_URL}/menu-items/")
    if response.status_code == 200:
        print_success("GET /menu-items/ - 200 OK")
        data = response.json()
        if 'results' in data:
            print(f"   Found {data['count']} items (showing {len(data['results'])} per page)")
        else:
            print(f"   Found {len(data)} items")
    else:
        print_error(f"GET /menu-items/ - {response.status_code}")

def test_customer_flow(username="testcustomer", password="testpass123"):
    """Test customer registration, login, and ordering flow"""
    print("\n" + "="*50)
    print("Testing CUSTOMER Flow")
    print("="*50)
    
    # 1. Register
    print("\n1. Register Customer")
    response = requests.post(
        f"{AUTH_URL}/users/",
        json={
            "username": username,
            "password": password,
            "email": f"{username}@test.com"
        }
    )
    if response.status_code in [201, 200]:
        print_success(f"POST /auth/users/ - {response.status_code}")
    else:
        print_info(f"User may already exist or registration disabled")
    
    # 2. Login
    print("\n2. Login")
    response = requests.post(
        f"{AUTH_URL}/token/login/",
        json={
            "username": username,
            "password": password
        }
    )
    if response.status_code == 200:
        token = response.json()['auth_token']
        print_success(f"POST /auth/token/login/ - 200 OK")
        print(f"   Token: {token[:20]}...")
    else:
        print_error(f"POST /auth/token/login/ - {response.status_code}")
        return None
    
    headers = {"Authorization": f"Token {token}"}
    
    # 3. Browse categories
    print("\n3. Browse Categories")
    response = requests.get(f"{BASE_URL}/categories/", headers=headers)
    if response.status_code == 200:
        print_success(f"GET /categories/ - 200 OK")
    
    # 4. Browse menu items
    print("\n4. Browse Menu Items")
    response = requests.get(f"{BASE_URL}/menu-items/", headers=headers)
    if response.status_code == 200:
        print_success(f"GET /menu-items/ - 200 OK")
        data = response.json()
        if 'results' in data and data['results']:
            item_id = data['results'][0]['id']
            print(f"   Found sample item ID: {item_id}")
            return token, headers, item_id
    
    return token, headers, None

def test_admin_endpoints(admin_token, admin_headers):
    """Test admin-specific endpoints"""
    print("\n" + "="*50)
    print("Testing ADMIN Endpoints")
    print("="*50)
    
    print("\n1. Create Category")
    response = requests.post(
        f"{BASE_URL}/categories/",
        headers=admin_headers,
        json={
            "slug": "test-category",
            "title": "Test Category"
        }
    )
    if response.status_code in [201, 200]:
        print_success(f"POST /categories/ - {response.status_code}")
    else:
        print_error(f"POST /categories/ - {response.status_code}: {response.text}")

def test_customer_cart_and_order(token, headers, item_id):
    """Test customer cart and ordering"""
    if not item_id:
        print_info("No items available for cart test")
        return
    
    print("\n" + "="*50)
    print("Testing CUSTOMER Cart & Order")
    print("="*50)
    
    # Add to cart
    print("\n1. Add Item to Cart")
    response = requests.post(
        f"{BASE_URL}/cart/",
        headers=headers,
        json={
            "menuitem_id": item_id,
            "quantity": 2
        }
    )
    if response.status_code in [201, 200]:
        print_success(f"POST /cart/ - {response.status_code}")
    else:
        print_error(f"POST /cart/ - {response.status_code}: {response.text}")
    
    # View cart
    print("\n2. View Cart")
    response = requests.get(f"{BASE_URL}/cart/", headers=headers)
    if response.status_code == 200:
        print_success(f"GET /cart/ - 200 OK")
        cart = response.json()
        if 'results' in cart:
            print(f"   Cart items: {len(cart['results'])}")
        else:
            print(f"   Cart items: {len(cart)}")
    
    # Place order
    print("\n3. Place Order")
    response = requests.post(
        f"{BASE_URL}/orders/",
        headers=headers,
        json={}
    )
    if response.status_code in [201, 200]:
        print_success(f"POST /orders/ - {response.status_code}")
        order_id = response.json().get('id')
        print(f"   Order ID: {order_id}")
    else:
        print_error(f"POST /orders/ - {response.status_code}: {response.text}")
    
    # View orders
    print("\n4. View Orders")
    response = requests.get(f"{BASE_URL}/orders/", headers=headers)
    if response.status_code == 200:
        print_success(f"GET /orders/ - 200 OK")
        orders = response.json()
        if 'results' in orders:
            print(f"   Customer orders: {len(orders['results'])}")
        else:
            print(f"   Customer orders: {len(orders)}")

def main():
    print("\n🍋 LittleLemon API Test Suite 🍋")
    print("Make sure the development server is running on http://localhost:8000")
    
    try:
        # Test public endpoints
        test_public_endpoints()
        
        # Test customer flow
        result = test_customer_flow()
        if result:
            token, headers, item_id = result
            
            # Test cart and ordering
            test_customer_cart_and_order(token, headers, item_id)
            
            # Note: Admin testing would require admin token
            print("\n" + "="*50)
            print("Admin endpoints require admin token (via Django admin)")
            print("="*50)
        
        print("\n" + "="*50)
        print("✓ Test suite completed!")
        print("="*50)
        print("\nFor full API documentation, see: API_ENDPOINTS.md")
        
    except requests.exceptions.ConnectionError:
        print_error("Cannot connect to server at http://localhost:8000")
        print_info("Make sure to run: python manage.py runserver")

if __name__ == "__main__":
    main()
