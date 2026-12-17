import json
import base64
from django.shortcuts import render, get_object_or_404, redirect
from django.http import JsonResponse, HttpResponse
from django.db.models import Q, Sum, Count
from django.contrib import messages
from django.views.decorators.csrf import csrf_exempt
from rest_framework import viewsets, generics, status
from rest_framework.response import Response
from rest_framework.decorators import api_view

from .models import (
    Category, Occasion, Product, FrameMaterial, FrameColor, FramePattern, FrameSize,
    Order, OrderItem, Customization, Review, Coupon, Wishlist
)
from .serializers import (
    ProductSerializer, CategorySerializer, FrameMaterialSerializer,
    FrameColorSerializer, FrameSizeSerializer, OrderSerializer,
    CustomizationSerializer, ReviewSerializer, CouponSerializer
)

# ------------------------------------------------------------------
# FRONTEND VIEWS
# ------------------------------------------------------------------

def home_view(request):
    categories = Category.objects.filter(is_active=True)[:6]
    occasions = Occasion.objects.filter(is_active=True)[:6]
    featured_products = Product.objects.filter(is_featured=True)[:8]
    if not featured_products.exists():
        featured_products = Product.objects.all()[:8]
    reviews = Review.objects.all()[:6]
    patterns = FramePattern.objects.filter(is_active=True)
    
    context = {
        'categories': categories,
        'occasions': occasions,
        'featured_products': featured_products,
        'reviews': reviews,
        'patterns': patterns,
    }
    return render(request, 'store/home.html', context)

def shop_view(request):
    products = Product.objects.all()
    categories = Category.objects.filter(is_active=True)
    occasions = Occasion.objects.filter(is_active=True)
    materials = FrameMaterial.objects.filter(is_active=True)
    sizes = FrameSize.objects.filter(is_active=True)
    patterns = FramePattern.objects.filter(is_active=True)
    
    # Filtering
    category_slug = request.GET.get('category')
    if category_slug:
        products = products.filter(category__slug=category_slug)

    occasion_slug = request.GET.get('occasion')
    if occasion_slug:
        products = products.filter(occasion__slug=occasion_slug)
        
    search_query = request.GET.get('q')
    if search_query:
        products = products.filter(
            Q(name__icontains=search_query) |
            Q(description__icontains=search_query) |
            Q(category__name__icontains=search_query)
        )
        
    material_id = request.GET.get('material')
    if material_id:
        products = products.filter(material_id=material_id)

    # Sorting
    sort_by = request.GET.get('sort', 'popular')
    if sort_by == 'price_low':
        products = products.order_by('price')
    elif sort_by == 'price_high':
        products = products.order_by('-price')
    elif sort_by == 'newest':
        products = products.order_by('-created_at')
    elif sort_by == 'rating':
        products = products.order_by('-rating')

    context = {
        'products': products,
        'categories': categories,
        'occasions': occasions,
        'materials': materials,
        'sizes': sizes,
        'patterns': patterns,
        'selected_category': category_slug,
        'selected_occasion': occasion_slug,
        'search_query': search_query,
        'sort_by': sort_by,
    }
    return render(request, 'store/shop.html', context)

def product_detail_view(request, slug):
    product = get_object_or_404(Product, slug=slug)
    related_products = Product.objects.filter(category=product.category).exclude(id=product.id)[:4]
    sizes = FrameSize.objects.filter(is_active=True)
    materials = FrameMaterial.objects.filter(is_active=True)
    colors = FrameColor.objects.filter(is_active=True)
    patterns = FramePattern.objects.filter(is_active=True)
    reviews = product.reviews.all()

    context = {
        'product': product,
        'related_products': related_products,
        'sizes': sizes,
        'materials': materials,
        'colors': colors,
        'patterns': patterns,
        'reviews': reviews,
    }
    return render(request, 'store/product_detail.html', context)

def customize_view(request, product_id=None):
    product = None
    if product_id:
        product = get_object_or_404(Product, id=product_id)

    materials = FrameMaterial.objects.filter(is_active=True)
    colors = FrameColor.objects.filter(is_active=True)
    sizes = FrameSize.objects.filter(is_active=True)
    patterns = FramePattern.objects.filter(is_active=True)

    context = {
        'product': product,
        'materials': materials,
        'colors': colors,
        'sizes': sizes,
        'patterns': patterns,
    }
    return render(request, 'store/customize.html', context)

def wishlist_view(request):
    session_key = request.session.session_key
    if not session_key:
        request.session.create()
        session_key = request.session.session_key

    if request.user.is_authenticated:
        wishlist_items = Wishlist.objects.filter(user=request.user)
    else:
        wishlist_items = Wishlist.objects.filter(session_key=session_key)

    context = {
        'wishlist_items': wishlist_items
    }
    return render(request, 'store/wishlist.html', context)

def cart_view(request):
    cart = request.session.get('cart', [])
    subtotal = sum(float(item['price']) * item['quantity'] for item in cart)
    discount = request.session.get('coupon_discount', 0.0)
    shipping = 50.0 if cart else 0.0
    total = max(0.0, subtotal - discount + shipping)

    context = {
        'cart': cart,
        'subtotal': subtotal,
        'discount': discount,
        'coupon_code': request.session.get('coupon_code', ''),
        'shipping': shipping,
        'total': total,
    }
    return render(request, 'store/cart.html', context)

def checkout_view(request):
    cart = request.session.get('cart', [])
    if not cart:
        messages.warning(request, "Your cart is empty. Add items to checkout!")
        return redirect('shop')

    subtotal = sum(float(item['price']) * item['quantity'] for item in cart)
    discount = request.session.get('coupon_discount', 0.0)
    shipping = 50.0
    total = max(0.0, subtotal - discount + shipping)

    context = {
        'cart': cart,
        'subtotal': subtotal,
        'discount': discount,
        'shipping': shipping,
        'total': total,
    }
    return render(request, 'store/checkout.html', context)

def place_order_view(request):
    if request.method == 'POST':
        cart = request.session.get('cart', [])
        if not cart:
            return redirect('shop')

        full_name = request.POST.get('full_name')
        email = request.POST.get('email')
        phone = request.POST.get('phone')
        address = request.POST.get('address')
        city = request.POST.get('city', 'Tiruchirappalli (Trichy)')
        state = request.POST.get('state', 'Tamil Nadu')
        pincode = request.POST.get('pincode')
        payment_method = request.POST.get('payment_method', 'UPI')

        subtotal = sum(float(item['price']) * item['quantity'] for item in cart)
        discount = float(request.session.get('coupon_discount', 0.0))
        shipping = 50.0
        total = max(0.0, subtotal - discount + shipping)

        payment_status = 'Successful' if payment_method in ['UPI', 'RAZORPAY'] else 'Pending'

        order = Order.objects.create(
            user=request.user if request.user.is_authenticated else None,
            full_name=full_name,
            email=email,
            phone=phone,
            address=address,
            city=city,
            state=state,
            pincode=pincode,
            subtotal=subtotal,
            discount_amount=discount,
            shipping_fee=shipping,
            total_amount=total,
            payment_method=payment_method,
            payment_status=payment_status,
            order_status='Payment Verified' if payment_status == 'Successful' else 'Ordered'
        )

        for item in cart:
            product_id = item.get('product_id')
            product = Product.objects.filter(id=product_id).first() if product_id else None
            
            order_item = OrderItem.objects.create(
                order=order,
                product=product,
                product_name=item.get('name', 'Custom Frame'),
                frame_size=item.get('size', '12 x 18 inch'),
                frame_material=item.get('material', 'Wooden'),
                frame_color=item.get('color', 'Black'),
                quantity=item.get('quantity', 1),
                price=item.get('price', 699)
            )

            cust_data = item.get('customization')
            if cust_data:
                Customization.objects.create(
                    order_item=order_item,
                    uploaded_photo_url=cust_data.get('photo_url', ''),
                    preview_image_url=cust_data.get('preview_url', ''),
                    crop_data=cust_data.get('crop_data', {}),
                    customer_name_text=cust_data.get('customer_name_text', ''),
                    text_content=cust_data.get('text_content', ''),
                    date_text=cust_data.get('date_text', ''),
                    quote_text=cust_data.get('quote_text', ''),
                    font_family=cust_data.get('font_family', 'Playfair Display'),
                    font_size=cust_data.get('font_size', 24),
                    text_color=cust_data.get('text_color', '#7B1E3A'),
                    text_alignment=cust_data.get('text_alignment', 'center'),
                    special_instructions=cust_data.get('special_instructions', '')
                )

        request.session['cart'] = []
        request.session['coupon_code'] = ''
        request.session['coupon_discount'] = 0.0

        return redirect('order_confirmation', order_number=order.order_number)

    return redirect('checkout')

def order_confirmation_view(request, order_number):
    order = get_object_or_404(Order, order_number=order_number)
    return render(request, 'store/order_confirmation.html', {'order': order})

def order_tracking_view(request):
    order_query = request.GET.get('order')
    order = None
    if order_query:
        order = Order.objects.filter(
            Q(order_number__iexact=order_query.strip()) |
            Q(phone=order_query.strip())
        ).first()

    statuses = [
        'Ordered', 'Payment Verified', 'Customization Verified', 
        'Production', 'Quality Check', 
        'Packed', 'Shipped', 'Out for Delivery', 'Delivered'
    ]

    context = {
        'order': order,
        'order_query': order_query,
        'statuses': statuses,
    }
    return render(request, 'store/order_tracking.html', context)

def download_invoice_view(request, order_number):
    order = get_object_or_404(Order, order_number=order_number)
    return render(request, 'store/invoice.html', {'order': order})

# ------------------------------------------------------------------
# ADMIN & PRODUCTION PORTAL VIEWS
# ------------------------------------------------------------------

def admin_dashboard_view(request):
    total_revenue = Order.objects.filter(payment_status='Successful').aggregate(Sum('total_amount'))['total_amount__sum'] or 0.00
    total_orders = Order.objects.count()
    pending_orders = Order.objects.exclude(order_status__in=['Delivered', 'Cancelled']).count()
    total_customers = Order.objects.values('phone').distinct().count()
    recent_orders = Order.objects.all().order_by('-created_at')[:10]

    if request.method == 'POST':
        order_id = request.POST.get('order_id')
        new_status = request.POST.get('new_status')
        if order_id and new_status:
            o = Order.objects.filter(id=order_id).first()
            if o:
                o.order_status = new_status
                o.save()
                messages.success(request, f"Order #{o.order_number} status updated to '{new_status}'")
                return redirect('admin_dashboard')

    context = {
        'total_revenue': total_revenue,
        'total_orders': total_orders,
        'pending_orders': pending_orders,
        'total_customers': total_customers,
        'recent_orders': recent_orders,
        'status_choices': Order.ORDER_STATUS_CHOICES,
    }
    return render(request, 'store/admin_dashboard.html', context)

def production_portal_view(request):
    customizations = Customization.objects.select_related('order_item', 'order_item__order').order_by('-created_at')

    if request.method == 'POST':
        cust_id = request.POST.get('cust_id')
        new_prod_status = request.POST.get('production_status')
        if cust_id and new_prod_status:
            c = Customization.objects.filter(id=cust_id).first()
            if c:
                c.production_status = new_prod_status
                c.save()
                messages.success(request, f"Production status for Item #{c.order_item_id} updated to '{new_prod_status}'")
                return redirect('production_portal')

    context = {
        'customizations': customizations,
        'prod_statuses': Customization.PRODUCTION_STATUS_CHOICES,
    }
    return render(request, 'store/production_portal.html', context)


# ------------------------------------------------------------------
# API / AJAX ENDPOINTS
# ------------------------------------------------------------------

@csrf_exempt
@api_view(['POST'])
def add_to_cart_api(request):
    try:
        data = request.data
        cart = request.session.get('cart', [])

        item_id = data.get('item_id', f"item_{len(cart) + 1}")
        product_id = data.get('product_id')
        name = data.get('name', 'Custom Photo Frame')
        size = data.get('size', '12 × 18 inch')
        material = data.get('material', 'Wooden')
        color = data.get('color', 'Black')
        price = float(data.get('price', 699))
        quantity = int(data.get('quantity', 1))
        customization = data.get('customization', None)
        image_url = data.get('image_url', '')

        cart_item = {
            'item_id': item_id,
            'product_id': product_id,
            'name': name,
            'size': size,
            'material': material,
            'color': color,
            'price': price,
            'quantity': quantity,
            'customization': customization,
            'image_url': image_url or (customization.get('preview_url') if customization else '') or "https://images.unsplash.com/photo-1544816155-12df9643f363?w=800&auto=format&fit=crop&q=80"
        }

        cart.append(cart_item)
        request.session['cart'] = cart
        request.session.modified = True

        return Response({'success': True, 'cart_count': sum(i['quantity'] for i in cart), 'cart': cart})
    except Exception as e:
        return Response({'success': False, 'error': str(e)}, status=400)

@csrf_exempt
@api_view(['POST'])
def remove_from_cart_api(request):
    index = request.data.get('index')
    cart = request.session.get('cart', [])
    if index is not None and 0 <= int(index) < len(cart):
        cart.pop(int(index))
        request.session['cart'] = cart
        request.session.modified = True
    return Response({'success': True, 'cart_count': sum(i['quantity'] for i in cart), 'cart': cart})

@csrf_exempt
@api_view(['POST'])
def toggle_wishlist_api(request):
    product_id = request.data.get('product_id')
    if not product_id:
        return Response({'success': False, 'message': 'Product ID required'}, status=400)

    product = get_object_or_404(Product, id=product_id)
    session_key = request.session.session_key
    if not session_key:
        request.session.create()
        session_key = request.session.session_key

    if request.user.is_authenticated:
        item, created = Wishlist.objects.get_or_create(user=request.user, product=product)
    else:
        item, created = Wishlist.objects.get_or_create(session_key=session_key, product=product)

    if not created:
        item.delete()
        in_wishlist = False
        msg = f"Removed '{product.name}' from your wishlist."
    else:
        in_wishlist = True
        msg = f"Added '{product.name}' to your wishlist!"

    if request.user.is_authenticated:
        w_count = Wishlist.objects.filter(user=request.user).count()
    else:
        w_count = Wishlist.objects.filter(session_key=session_key).count()

    return Response({'success': True, 'in_wishlist': in_wishlist, 'message': msg, 'wishlist_count': w_count})

@csrf_exempt
@api_view(['POST'])
def apply_coupon_api(request):
    code = request.data.get('code', '').strip().upper()
    cart = request.session.get('cart', [])
    subtotal = sum(float(item['price']) * item['quantity'] for item in cart)

    coupon = Coupon.objects.filter(code=code, is_active=True).first()
    if not coupon:
        return Response({'success': False, 'message': 'Invalid or expired coupon code!'})

    if subtotal < float(coupon.min_order):
        return Response({'success': False, 'message': f'Minimum order amount of ₹{coupon.min_order} required for this coupon.'})

    if coupon.discount_percentage > 0:
        discount = (subtotal * coupon.discount_percentage) / 100.0
        if coupon.max_discount and discount > float(coupon.max_discount):
            discount = float(coupon.max_discount)
    else:
        discount = float(coupon.fixed_discount)

    request.session['coupon_code'] = coupon.code
    request.session['coupon_discount'] = discount
    request.session.modified = True

    return Response({
        'success': True,
        'message': f'Coupon "{coupon.code}" applied successfully! You saved ₹{discount:.2f}',
        'discount': discount,
        'new_total': max(0.0, subtotal - discount + 50.0)
    })

class ProductViewSet(viewsets.ModelViewSet):
    queryset = Product.objects.all()
    serializer_class = ProductSerializer

class OrderViewSet(viewsets.ModelViewSet):
    queryset = Order.objects.all()
    serializer_class = OrderSerializer
