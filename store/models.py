import uuid
from django.db import models
from django.contrib.auth.models import User
from django.utils.text import slugify

class Category(models.Model):
    name = models.CharField(max_length=100) # Wooden, Acrylic, LED, Metal, Collage, etc.
    slug = models.SlugField(unique=True, blank=True)
    description = models.TextField(blank=True)
    image_url = models.URLField(max_length=500, blank=True, default="https://images.unsplash.com/photo-1513519245088-0e12902e5a38?w=600&auto=format&fit=crop&q=80")
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name_plural = "Categories"

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name

class Occasion(models.Model):
    name = models.CharField(max_length=100) # Birthday, Anniversary, Wedding, Friendship, Family
    slug = models.SlugField(unique=True, blank=True)
    description = models.TextField(blank=True)
    image_url = models.URLField(max_length=500, blank=True, default="https://images.unsplash.com/photo-1518199266791-5375a83190b7?w=600&auto=format&fit=crop&q=80")
    is_active = models.BooleanField(default=True)

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name

class FrameMaterial(models.Model):
    name = models.CharField(max_length=50, unique=True) # Wooden, Acrylic, Metal, MDF, Glass
    description = models.TextField(blank=True)
    price_modifier = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return self.name

class FrameColor(models.Model):
    name = models.CharField(max_length=50, unique=True) # Black, White, Brown, Gold, Silver, Natural Wood
    hex_code = models.CharField(max_length=10, default="#000000")
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return self.name

class FramePattern(models.Model):
    name = models.CharField(max_length=100, unique=True) # Solid Matte, Wood Grain, Ornate Temple Gold, Spotify, Polaroid, Heart
    code = models.CharField(max_length=50, default="solid")
    description = models.TextField(blank=True)
    price_modifier = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return self.name

class FrameSize(models.Model):
    name = models.CharField(max_length=50) # e.g. "12 × 18 inch"
    width_inches = models.FloatField(default=12.0)
    height_inches = models.FloatField(default=18.0)
    base_price = models.DecimalField(max_digits=10, decimal_places=2, default=699.00)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.name} (₹{self.base_price})"

class Product(models.Model):
    name = models.CharField(max_length=200)
    slug = models.SlugField(unique=True, blank=True)
    category = models.ForeignKey(Category, on_delete=models.CASCADE, related_name='products')
    occasion = models.ForeignKey(Occasion, on_delete=models.SET_NULL, null=True, blank=True, related_name='products')
    description = models.TextField()
    price = models.DecimalField(max_digits=10, decimal_places=2) # Original price
    discount_price = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True) # Sale price
    material = models.ForeignKey(FrameMaterial, on_delete=models.SET_NULL, null=True, blank=True)
    default_size = models.ForeignKey(FrameSize, on_delete=models.SET_NULL, null=True, blank=True)
    image_url = models.URLField(max_length=500, default="https://images.unsplash.com/photo-1544816155-12df9643f363?w=800&auto=format&fit=crop&q=80")
    rating = models.FloatField(default=4.8)
    review_count = models.IntegerField(default=18)
    stock = models.IntegerField(default=50)
    is_featured = models.BooleanField(default=False)
    is_customizable = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    def current_price(self):
        return self.discount_price if self.discount_price else self.price

    def discount_percent(self):
        if self.discount_price and self.price > 0:
            pct = ((self.price - self.discount_price) / self.price) * 100
            return int(round(pct))
        return 0

    def __str__(self):
        return self.name

class Wishlist(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True)
    session_key = models.CharField(max_length=100, blank=True)
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('session_key', 'product')

    def __str__(self):
        return f"Wishlist item: {self.product.name}"

class Coupon(models.Model):
    code = models.CharField(max_length=20, unique=True)
    discount_percentage = models.IntegerField(default=0)
    fixed_discount = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    min_order = models.DecimalField(max_digits=10, decimal_places=2, default=500.00)
    max_discount = models.DecimalField(max_digits=10, decimal_places=2, default=300.00)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.code} ({self.discount_percentage}% off)"

class Order(models.Model):
    ORDER_STATUS_CHOICES = [
        ('Ordered', 'Order Placed'),
        ('Payment Verified', 'Payment Verified'),
        ('Customization Verified', 'Customization Verified'),
        ('Production', 'In Production'),
        ('Quality Check', 'Quality Check'),
        ('Packed', 'Packed'),
        ('Shipped', 'Shipped'),
        ('Out for Delivery', 'Out for Delivery'),
        ('Delivered', 'Delivered'),
        ('Cancelled', 'Cancelled'),
    ]

    PAYMENT_STATUS_CHOICES = [
        ('Pending', 'Pending'),
        ('Processing', 'Processing'),
        ('Successful', 'Successful'),
        ('Failed', 'Failed'),
        ('Refunded', 'Refunded'),
    ]

    PAYMENT_METHOD_CHOICES = [
        ('UPI', 'UPI Payment (GPay / PhonePe / Paytm / BHIM)'),
        ('RAZORPAY', 'Credit / Debit Card / Net Banking (Razorpay)'),
        ('COD', 'Cash on Delivery'),
    ]

    order_number = models.CharField(max_length=20, unique=True, editable=False)
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    full_name = models.CharField(max_length=100)
    email = models.EmailField()
    phone = models.CharField(max_length=15)
    address = models.TextField()
    city = models.CharField(max_length=100, default="Tiruchirappalli (Trichy)")
    state = models.CharField(max_length=100, default="Tamil Nadu")
    pincode = models.CharField(max_length=10)
    
    subtotal = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    discount_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    shipping_fee = models.DecimalField(max_digits=10, decimal_places=2, default=50.00)
    total_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    
    payment_method = models.CharField(max_length=20, choices=PAYMENT_METHOD_CHOICES, default='UPI')
    payment_status = models.CharField(max_length=20, choices=PAYMENT_STATUS_CHOICES, default='Pending')
    order_status = models.CharField(max_length=30, choices=ORDER_STATUS_CHOICES, default='Ordered')
    
    courier_partner = models.CharField(max_length=100, blank=True, default="ST Courier / Professional Courier Trichy")
    tracking_number = models.CharField(max_length=100, blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def save(self, *args, **kwargs):
        if not self.order_number:
            self.order_number = f"FRZ{uuid.uuid4().hex[:6].upper()}"
        super().save(*args, **kwargs)

    def __str__(self):
        return f"Order #{self.order_number} - {self.full_name}"

class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='items')
    product = models.ForeignKey(Product, on_delete=models.SET_NULL, null=True, blank=True)
    product_name = models.CharField(max_length=200)
    frame_size = models.CharField(max_length=50)
    frame_material = models.CharField(max_length=50)
    frame_color = models.CharField(max_length=50)
    frame_pattern = models.CharField(max_length=50, default="Solid Matte")
    quantity = models.IntegerField(default=1)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    
    def total_price(self):
        return self.price * self.quantity

    def __str__(self):
        return f"{self.quantity} x {self.product_name} ({self.frame_size})"

class Customization(models.Model):
    PRODUCTION_STATUS_CHOICES = [
        ('Pending', 'Pending'),
        ('Production', 'In Production'),
        ('Framing', 'Framing'),
        ('Quality Check', 'Quality Check'),
        ('Ready', 'Ready'),
    ]

    order_item = models.OneToOneField(OrderItem, on_delete=models.CASCADE, related_name='customization', null=True, blank=True)
    uploaded_photo = models.ImageField(upload_to='customer_uploads/', null=True, blank=True)
    uploaded_photo_url = models.TextField(blank=True, help_text="Base64 or URL of uploaded image")
    preview_image_url = models.TextField(blank=True, help_text="Rendered photo frame thumbnail/print file")
    
    # Customization Fields (Section 12)
    crop_data = models.JSONField(default=dict, blank=True) # {zoom, rotate, filter, offset_x, offset_y, fit_mode, pattern, style}
    customer_name_text = models.CharField(max_length=100, blank=True, help_text="Name text e.g. Kamalesh ❤️")
    text_content = models.CharField(max_length=200, blank=True, help_text="Message text e.g. Forever Together")
    date_text = models.CharField(max_length=100, blank=True, help_text="Date e.g. 25 September 2026")
    quote_text = models.TextField(blank=True, help_text="Personalized quote")
    
    font_family = models.CharField(max_length=50, default='Playfair Display')
    font_size = models.IntegerField(default=24)
    text_color = models.CharField(max_length=20, default='#7B1E3A')
    text_alignment = models.CharField(max_length=20, default='center')
    special_instructions = models.TextField(blank=True)
    
    production_status = models.CharField(max_length=20, choices=PRODUCTION_STATUS_CHOICES, default='Pending')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Customization for Item #{self.order_item_id if self.order_item else 'Draft'}"

class Review(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='reviews')
    customer_name = models.CharField(max_length=100)
    rating = models.IntegerField(default=5)
    comment = models.TextField()
    is_verified = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.customer_name} - {self.rating} stars for {self.product.name}"
