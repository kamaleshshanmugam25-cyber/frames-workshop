from .models import Category, Occasion, Wishlist

def cart_processor(request):
    cart = request.session.get('cart', [])
    cart_count = sum(item.get('quantity', 1) for item in cart)
    
    # Wishlist count
    session_key = request.session.session_key
    if not session_key:
        request.session.create()
        session_key = request.session.session_key

    if request.user.is_authenticated:
        wishlist_count = Wishlist.objects.filter(user=request.user).count()
    else:
        wishlist_count = Wishlist.objects.filter(session_key=session_key).count()

    categories = Category.objects.filter(is_active=True)
    occasions = Occasion.objects.filter(is_active=True)
    
    return {
        'cart_count': cart_count,
        'wishlist_count': wishlist_count,
        'global_categories': categories,
        'global_occasions': occasions,
        'store_brand': "Frzee",
        'store_name': "Sathish Frames Trichy",
        'store_tagline': "Freeze Your Memories.",
        'store_phone': "+91 98765 43210",
        'store_address': "No. 45, Main Guard Gate, Near Chathiram Bus Stand, Tiruchirappalli (Trichy) - 620002",
        'store_email': "support@sathishframestrichy.com"
    }
