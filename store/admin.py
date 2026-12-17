from django.contrib import admin
from .models import Category, FrameMaterial, FrameColor, FrameSize, Product, Coupon, Order, OrderItem, Customization, Review

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'slug', 'is_active', 'created_at')
    prepopulated_fields = {'slug': ('name',)}

@admin.register(FrameMaterial)
class FrameMaterialAdmin(admin.ModelAdmin):
    list_display = ('name', 'price_modifier', 'is_active')

@admin.register(FrameColor)
class FrameColorAdmin(admin.ModelAdmin):
    list_display = ('name', 'hex_code', 'is_active')

@admin.register(FrameSize)
class FrameSizeAdmin(admin.ModelAdmin):
    list_display = ('name', 'width_inches', 'height_inches', 'base_price', 'is_active')

@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ('name', 'category', 'price', 'discount_price', 'rating', 'is_featured', 'stock')
    list_filter = ('category', 'is_featured', 'material')
    search_fields = ('name', 'description')
    prepopulated_fields = {'slug': ('name',)}

class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0

@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ('order_number', 'full_name', 'phone', 'total_amount', 'payment_status', 'order_status', 'created_at')
    list_filter = ('order_status', 'payment_status', 'payment_method')
    search_fields = ('order_number', 'full_name', 'phone', 'email')
    inlines = [OrderItemInline]

@admin.register(Customization)
class CustomizationAdmin(admin.ModelAdmin):
    list_display = ('id', 'order_item', 'text_content', 'production_status', 'created_at')
    list_filter = ('production_status',)

@admin.register(Coupon)
class CouponAdmin(admin.ModelAdmin):
    list_display = ('code', 'discount_percentage', 'fixed_discount', 'min_order', 'is_active')

@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ('customer_name', 'product', 'rating', 'is_verified', 'created_at')
    list_filter = ('rating', 'is_verified')
