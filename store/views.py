from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from django.db.models import Q, F
from django.core.paginator import Paginator
from django.contrib.auth import login, authenticate
from django.contrib.auth.forms import UserCreationForm
from django.utils import timezone
from .models import Product, Category, Cart, CartItem, Order, OrderItem, PromoCode, UserPromoCode
from .forms import OrderForm, CustomUserCreationForm
import json
import random
import string


def get_or_create_cart(request):
    """Get or create cart for the current user/session"""
    if request.user.is_authenticated:
        cart, created = Cart.objects.get_or_create(user=request.user)
    else:
        session_key = request.session.session_key
        if not session_key:
            request.session.create()
            session_key = request.session.session_key
        cart, created = Cart.objects.get_or_create(session_key=session_key, user=None)
    return cart


def home(request):
    """Home page with featured products and categories"""
    featured_products = Product.objects.filter(is_featured=True, is_active=True)[:8]
    categories = Category.objects.all()[:6]
    latest_products = Product.objects.filter(is_active=True).order_by('-created_at')[:8]
    
    context = {
        'featured_products': featured_products,
        'categories': categories,
        'latest_products': latest_products,
    }
    return render(request, 'store/home.html', context)


def product_list(request):
    """Product listing page with filtering and search"""
    products = Product.objects.filter(is_active=True)
    categories = Category.objects.all()
    
    # Search functionality
    query = request.GET.get('q')
    if query:
        products = products.filter(
            Q(name__icontains=query) | 
            Q(description__icontains=query) |
            Q(category__name__icontains=query)
        )
    
    # Category filter
    category_slug = request.GET.get('category')
    if category_slug:
        products = products.filter(category__slug=category_slug)
    
    # Price filter
    min_price = request.GET.get('min_price')
    max_price = request.GET.get('max_price')
    if min_price:
        products = products.filter(price__gte=min_price)
    if max_price:
        products = products.filter(price__lte=max_price)
    
    # Sorting
    sort_by = request.GET.get('sort', 'newest')
    if sort_by == 'price_low':
        products = products.order_by('price')
    elif sort_by == 'price_high':
        products = products.order_by('-price')
    elif sort_by == 'name':
        products = products.order_by('name')
    else:
        products = products.order_by('-created_at')
    
    # Pagination
    paginator = Paginator(products, 12)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'products': page_obj,
        'categories': categories,
        'query': query,
        'category_slug': category_slug,
        'min_price': min_price,
        'max_price': max_price,
        'sort_by': sort_by,
    }
    return render(request, 'store/product_list.html', context)


def product_detail(request, slug):
    """Product detail page"""
    product = get_object_or_404(Product, slug=slug, is_active=True)
    related_products = Product.objects.filter(
        category=product.category, 
        is_active=True
    ).exclude(id=product.id)[:4]
    
    # Get cart info for this product
    cart = get_or_create_cart(request)
    cart_item = None
    if request.user.is_authenticated or request.session.session_key:
        cart_item = CartItem.objects.filter(cart=cart, product=product).first()
    
    context = {
        'product': product,
        'related_products': related_products,
        'cart_item': cart_item,
    }
    return render(request, 'store/product_detail.html', context)


@require_POST
def add_to_cart(request):
    """Add product to cart via AJAX"""
    try:
        data = json.loads(request.body)
        product_id = data.get('product_id')
        quantity = int(data.get('quantity', 1))
        
        product = get_object_or_404(Product, id=product_id, is_active=True)
        cart = get_or_create_cart(request)
        
        # Check if product is already in cart
        cart_item, created = CartItem.objects.get_or_create(
            cart=cart,
            product=product,
            defaults={'quantity': quantity}
        )
        
        if not created:
            cart_item.quantity += quantity
            cart_item.save()
        
        return JsonResponse({
            'success': True,
            'message': f'{product.name} added to cart',
            'cart_total_items': cart.total_items,
            'cart_total_price': float(cart.total_price)
        })
        
    except Exception as e:
        return JsonResponse({
            'success': False,
            'message': str(e)
        }, status=400)


@require_POST
def update_cart_item(request):
    """Update cart item quantity via AJAX"""
    try:
        data = json.loads(request.body)
        item_id = data.get('item_id')
        quantity = int(data.get('quantity', 1))
        
        cart_item = get_object_or_404(CartItem, id=item_id)
        
        if quantity <= 0:
            cart_item.delete()
            message = 'Item removed from cart'
        else:
            cart_item.quantity = quantity
            cart_item.save()
            message = 'Cart updated'
        
        cart = cart_item.cart
        return JsonResponse({
            'success': True,
            'message': message,
            'cart_total_items': cart.total_items,
            'cart_total_price': float(cart.total_price),
            'item_total_price': float(cart_item.total_price) if quantity > 0 else 0
        })
        
    except Exception as e:
        return JsonResponse({
            'success': False,
            'message': str(e)
        }, status=400)


@require_POST
def remove_from_cart(request):
    """Remove item from cart via AJAX"""
    try:
        data = json.loads(request.body)
        item_id = data.get('item_id')
        
        cart_item = get_object_or_404(CartItem, id=item_id)
        cart = cart_item.cart
        cart_item.delete()
        
        return JsonResponse({
            'success': True,
            'message': 'Item removed from cart',
            'cart_total_items': cart.total_items,
            'cart_total_price': float(cart.total_price)
        })
        
    except Exception as e:
        return JsonResponse({
            'success': False,
            'message': str(e)
        }, status=400)


def cart_detail(request):
    """Cart detail page"""
    cart = get_or_create_cart(request)
    cart_items = CartItem.objects.filter(cart=cart).select_related('product')
    
    context = {
        'cart': cart,
        'cart_items': cart_items,
    }
    return render(request, 'store/cart.html', context)


@login_required
def checkout(request):
    """Checkout page"""
    cart = get_or_create_cart(request)
    cart_items = CartItem.objects.filter(cart=cart).select_related('product')
    
    if not cart_items.exists():
        messages.warning(request, 'Your cart is empty.')
        return redirect('cart')
    
    if request.method == 'POST':
        form = OrderForm(request.POST)
        if form.is_valid():
            order = form.save(commit=False)
            order.user = request.user
            order.total_amount = cart.total_price
            order.save()
            
            # Create order items
            for cart_item in cart_items:
                OrderItem.objects.create(
                    order=order,
                    product=cart_item.product,
                    product_name=cart_item.product.name,
                    quantity=cart_item.quantity,
                    price=cart_item.product.current_price,
                    total_price=cart_item.total_price
                )
            
            # Clear cart
            cart.delete()
            
            messages.success(request, f'Order placed successfully! Order number: {order.order_number}')
            return redirect('order_confirmation', order_id=order.id)
    else:
        initial_data = {}
        if request.user.is_authenticated:
            initial_data = {
                'first_name': request.user.first_name,
                'last_name': request.user.last_name,
                'email': request.user.email,
            }
            # Pre-fill with user profile data if available
            if hasattr(request.user, 'profile'):
                profile = request.user.profile
                if profile.phone:
                    initial_data['phone'] = profile.phone
                if profile.address:
                    initial_data['address'] = profile.address
                if profile.city:
                    initial_data['city'] = profile.city
                if profile.state:
                    initial_data['state'] = profile.state
                if profile.zip_code:
                    initial_data['zip_code'] = profile.zip_code
                if profile.country:
                    initial_data['country'] = profile.country
        form = OrderForm(initial=initial_data)
    
    context = {
        'cart': cart,
        'cart_items': cart_items,
        'form': form,
    }
    return render(request, 'store/checkout.html', context)


@login_required
def order_confirmation(request, order_id):
    """Order confirmation page"""
    order = get_object_or_404(Order, id=order_id, user=request.user)
    return render(request, 'store/order_confirmation.html', {'order': order})


@login_required
def order_history(request):
    """User's order history"""
    orders = Order.objects.filter(user=request.user).order_by('-created_at')
    return render(request, 'store/order_history.html', {'orders': orders})


@login_required
def order_detail(request, order_id):
    """Order detail page"""
    order = get_object_or_404(Order, id=order_id, user=request.user)
    return render(request, 'store/order_detail.html', {'order': order})


@login_required
def dashboard(request):
    """User dashboard with promo code collection"""
    # Get user's recent orders
    recent_orders = Order.objects.filter(user=request.user).order_by('-created_at')[:5]
    
    # Get user's collected promo codes
    user_promo_codes = UserPromoCode.objects.filter(user=request.user).order_by('-used_at')[:10]
    
    # Get available promo codes for collection
    available_promos = PromoCode.objects.filter(
        is_active=True,
        valid_from__lte=timezone.now(),
        valid_until__gte=timezone.now(),
        used_count__lt=F('max_uses')
    ).exclude(
        userpromocode__user=request.user
    )[:5]
    
    context = {
        'recent_orders': recent_orders,
        'user_promo_codes': user_promo_codes,
        'available_promos': available_promos,
    }
    return render(request, 'store/dashboard.html', context)


def register(request):
    """User registration"""
    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, 'Account created successfully!')
            return redirect('store:home')
    else:
        form = CustomUserCreationForm()
    
    return render(request, 'store/register.html', {'form': form})


def search_products(request):
    """AJAX search for products"""
    query = request.GET.get('q', '')
    if len(query) < 2:
        return JsonResponse({'products': []})
    
    products = Product.objects.filter(
        Q(name__icontains=query) | 
        Q(description__icontains=query),
        is_active=True
    )[:5]
    
    product_list = []
    for product in products:
        product_list.append({
            'id': product.id,
            'name': product.name,
            'price': float(product.current_price),
            'image': product.image.url if product.image else '',
            'url': product.get_absolute_url(),
        })
    
    return JsonResponse({'products': product_list})


def cart_count(request):
    """AJAX endpoint to get current cart item count"""
    cart = get_or_create_cart(request)
    return JsonResponse({'count': cart.total_items})


def test_csrf(request):
    """Test view to verify CSRF token is working"""
    if request.method == 'POST':
        return JsonResponse({'success': True, 'message': 'CSRF token is working!'})
    return JsonResponse({'message': 'Send a POST request to test CSRF'})


@require_POST
def apply_promo_code(request):
    """Apply promo code to cart"""
    try:
        data = json.loads(request.body)
        promo_code = data.get('promo_code')
        cart_total = float(data.get('cart_total', 0))
        
        if not promo_code:
            return JsonResponse({
                'success': False,
                'message': 'Please enter a promo code'
            })
        
        # Find the promo code
        try:
            promo = PromoCode.objects.get(code__iexact=promo_code)
        except PromoCode.DoesNotExist:
            return JsonResponse({
                'success': False,
                'message': 'Invalid promo code'
            })
        
        # Check if promo code is valid
        if not promo.is_valid(cart_total):
            if not promo.is_active:
                return JsonResponse({
                    'success': False,
                    'message': 'This promo code is no longer active'
                })
            elif cart_total < promo.min_order_amount:
                return JsonResponse({
                    'success': False,
                    'message': f'Minimum order amount required: Rs. {promo.min_order_amount}'
                })
            else:
                return JsonResponse({
                    'success': False,
                    'message': 'This promo code has expired or reached maximum uses'
                })
        
        # Check if user has already used this promo code
        if request.user.is_authenticated:
            if UserPromoCode.objects.filter(user=request.user, promo_code=promo).exists():
                return JsonResponse({
                    'success': False,
                    'message': 'You have already used this promo code'
                })
        
        # Calculate discount
        discount_amount = float(promo.calculate_discount(cart_total))
        
        return JsonResponse({
            'success': True,
            'message': 'Promo code applied successfully',
            'promo': {
                'code': promo.code,
                'description': promo.description,
                'discount_type': promo.discount_type,
                'discount_value': float(promo.discount_value)
            },
            'discount_amount': discount_amount,
            'final_total': cart_total - discount_amount
        })
        
    except Exception as e:
        return JsonResponse({
            'success': False,
            'message': str(e)
        }, status=400)


@require_POST
def collect_promo_code(request):
    """Collect a random promo code"""
    try:
        # Check if user is authenticated
        if not request.user.is_authenticated:
            return JsonResponse({
                'success': False,
                'message': 'Please login to collect promo codes'
            })
        
        # Check if user has already collected a promo code today
        today = timezone.now().date()
        if UserPromoCode.objects.filter(
            user=request.user, 
            used_at__date=today
        ).exists():
            return JsonResponse({
                'success': False,
                'message': 'You have already collected a promo code today. Try again tomorrow!'
            })
        
        # Get available promo codes
        available_promos = PromoCode.objects.filter(
            is_active=True,
            valid_from__lte=timezone.now(),
            valid_until__gte=timezone.now(),
            used_count__lt=models.F('max_uses')
        )
        
        if not available_promos.exists():
            return JsonResponse({
                'success': False,
                'message': 'No promo codes available at the moment'
            })
        
        # Select a random promo code
        promo = random.choice(available_promos)
        
        # Create user promo code record
        UserPromoCode.objects.create(user=request.user, promo_code=promo)
        
        return JsonResponse({
            'success': True,
            'message': 'Promo code collected successfully',
            'promo_code': promo.code,
            'description': promo.description
        })
        
    except Exception as e:
        return JsonResponse({
            'success': False,
            'message': str(e)
        }, status=400) 