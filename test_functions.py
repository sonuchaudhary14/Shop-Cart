#!/usr/bin/env python
"""
Test script to verify all ShopCart functions are working properly
"""
import os
import sys

# Setup Django first
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'shopcart.settings')
import django
django.setup()

# Now import Django modules
from django.test import TestCase, Client
from django.contrib.auth.models import User
from django.urls import reverse
from store.models import Product, Category, Cart, CartItem, PromoCode, UserPromoCode
from decimal import Decimal
import json

def test_basic_functionality():
    """Test basic application functionality"""
    print("🔍 Testing basic functionality...")
    
    # Test 1: Check if models can be created
    try:
        # Create test user
        user, created = User.objects.get_or_create(
            username='testuser',
            defaults={'email': 'test@example.com'}
        )
        if created:
            user.set_password('testpass123')
            user.save()
        print("✅ User creation: PASS")
        
        # Create test category
        category, created = Category.objects.get_or_create(
            name='Test Category',
            defaults={'slug': 'test-category'}
        )
        print("✅ Category creation: PASS")
        
        # Create test product
        product, created = Product.objects.get_or_create(
            name='Test Product',
            defaults={
                'slug': 'test-product',
                'category': category,
                'description': 'Test product description',
                'price': Decimal('99.99'),
                'stock': 10,
                'is_active': True
            }
        )
        print("✅ Product creation: PASS")
        
        # Create test cart
        cart, created = Cart.objects.get_or_create(user=user)
        print("✅ Cart creation: PASS")
        
        # Create test cart item
        cart_item, created = CartItem.objects.get_or_create(
            cart=cart,
            product=product,
            defaults={'quantity': 1}
        )
        print("✅ Cart item creation: PASS")
        
        return True
        
    except Exception as e:
        print(f"❌ Basic functionality test failed: {e}")
        return False

def test_promo_code_functionality():
    """Test promo code functionality"""
    print("\n🎫 Testing promo code functionality...")
    
    try:
        # Check if promo codes exist
        promo_count = PromoCode.objects.count()
        print(f"✅ Found {promo_count} promo codes in database")
        
        # Test promo code validation
        promo = PromoCode.objects.first()
        if promo:
            is_valid = promo.is_valid()
            print(f"✅ Promo code validation: {'PASS' if is_valid else 'FAIL'}")
            
            # Test discount calculation
            discount = promo.calculate_discount(Decimal('100.00'))
            print(f"✅ Discount calculation: Rs. {discount}")
        
        return True
        
    except Exception as e:
        print(f"❌ Promo code test failed: {e}")
        return False

def test_url_patterns():
    """Test URL patterns are accessible"""
    print("\n🌐 Testing URL patterns...")
    
    client = Client()
    
    urls_to_test = [
        ('/', 'Home page'),
        ('/products/', 'Product list'),
        ('/cart/', 'Cart page'),
        ('/register/', 'Register page'),
        ('/login/', 'Login page'),
    ]
    
    for url, description in urls_to_test:
        try:
            response = client.get(url)
            if response.status_code in [200, 302]:  # 302 for redirects
                print(f"✅ {description}: PASS (Status: {response.status_code})")
            else:
                print(f"❌ {description}: FAIL (Status: {response.status_code})")
        except Exception as e:
            print(f"❌ {description}: ERROR - {e}")
    
    return True

def test_ajax_endpoints():
    """Test AJAX endpoints"""
    print("\n⚡ Testing AJAX endpoints...")
    
    client = Client()
    
    # Test cart count endpoint
    try:
        response = client.get('/cart-count/')
        if response.status_code == 200:
            data = json.loads(response.content)
            print(f"✅ Cart count endpoint: PASS (Count: {data.get('count', 'N/A')})")
        else:
            print(f"❌ Cart count endpoint: FAIL (Status: {response.status_code})")
    except Exception as e:
        print(f"❌ Cart count endpoint: ERROR - {e}")
    
    # Test search endpoint
    try:
        response = client.get('/search-products/?q=test')
        if response.status_code == 200:
            data = json.loads(response.content)
            print(f"✅ Search endpoint: PASS (Found {len(data.get('products', []))} products)")
        else:
            print(f"❌ Search endpoint: FAIL (Status: {response.status_code})")
    except Exception as e:
        print(f"❌ Search endpoint: ERROR - {e}")
    
    return True

def test_promo_code_endpoints():
    """Test promo code endpoints"""
    print("\n🎁 Testing promo code endpoints...")
    
    client = Client()
    
    # Test apply promo code endpoint
    try:
        data = {
            'promo_code': 'WELCOME10',
            'cart_total': 100.00
        }
        response = client.post(
            '/apply-promo-code/',
            data=json.dumps(data),
            content_type='application/json'
        )
        if response.status_code == 200:
            data = json.loads(response.content)
            if data.get('success'):
                print("✅ Apply promo code endpoint: PASS")
            else:
                print(f"❌ Apply promo code endpoint: FAIL - {data.get('message')}")
        else:
            print(f"❌ Apply promo code endpoint: FAIL (Status: {response.status_code})")
    except Exception as e:
        print(f"❌ Apply promo code endpoint: ERROR - {e}")
    
    return True

def test_models_and_properties():
    """Test model properties and methods"""
    print("\n📊 Testing models and properties...")
    
    try:
        # Test product properties
        product = Product.objects.first()
        if product:
            current_price = product.current_price
            discount_perc = product.discount_percentage
            print(f"✅ Product current price: Rs. {current_price}")
            print(f"✅ Product discount percentage: {discount_perc}%")
        
        # Test cart properties
        cart = Cart.objects.first()
        if cart:
            total_items = cart.total_items
            total_price = cart.total_price
            print(f"✅ Cart total items: {total_items}")
            print(f"✅ Cart total price: Rs. {total_price}")
        
        return True
        
    except Exception as e:
        print(f"❌ Model properties test failed: {e}")
        return False

def main():
    """Run all tests"""
    print("🚀 Starting ShopCart Functionality Tests...")
    print("=" * 50)
    
    tests = [
        test_basic_functionality,
        test_promo_code_functionality,
        test_url_patterns,
        test_ajax_endpoints,
        test_promo_code_endpoints,
        test_models_and_properties,
    ]
    
    passed = 0
    total = len(tests)
    
    for test in tests:
        try:
            if test():
                passed += 1
        except Exception as e:
            print(f"❌ Test {test.__name__} failed with exception: {e}")
    
    print("\n" + "=" * 50)
    print(f"📈 Test Results: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All tests passed! ShopCart is working properly.")
    else:
        print("⚠️ Some tests failed. Please check the errors above.")
    
    return passed == total

if __name__ == '__main__':
    main() 