from rest_framework import serializers
from .models import Category, Product, FrameMaterial, FrameColor, FrameSize, Order, OrderItem, Customization, Review, Coupon

class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = '__all__'

class FrameMaterialSerializer(serializers.ModelSerializer):
    class Meta:
        model = FrameMaterial
        fields = '__all__'

class FrameColorSerializer(serializers.ModelSerializer):
    class Meta:
        model = FrameColor
        fields = '__all__'

class FrameSizeSerializer(serializers.ModelSerializer):
    class Meta:
        model = FrameSize
        fields = '__all__'

class ProductSerializer(serializers.ModelSerializer):
    category_name = serializers.ReadOnlyField(source='category.name')
    material_name = serializers.ReadOnlyField(source='material.name')
    size_name = serializers.ReadOnlyField(source='default_size.name')
    current_price = serializers.ReadOnlyField()

    class Meta:
        model = Product
        fields = '__all__'

class CustomizationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Customization
        fields = '__all__'

class OrderItemSerializer(serializers.ModelSerializer):
    customization = CustomizationSerializer(read_only=True)

    class Meta:
        model = OrderItem
        fields = '__all__'

class OrderSerializer(serializers.ModelSerializer):
    items = OrderItemSerializer(many=True, read_only=True)

    class Meta:
        model = Order
        fields = '__all__'

class ReviewSerializer(serializers.ModelSerializer):
    class Meta:
        model = Review
        fields = '__all__'

class CouponSerializer(serializers.ModelSerializer):
    class Meta:
        model = Coupon
        fields = '__all__'
