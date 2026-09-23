from rest_framework import serializers
from django.contrib.auth.models import User
from .models import Category, Product, Cart, CartItem, Order, OrderItem
from .models import Profile,CropDiagnosis,Review

class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ['id', 'name', 'slug']


class ProductSerializer(serializers.ModelSerializer):
    category = CategorySerializer(read_only=True)
    category_id = serializers.PrimaryKeyRelatedField(
        queryset=Category.objects.all(), source='category', write_only=True
    )
    final_price = serializers.ReadOnlyField()
    seller = serializers.ReadOnlyField(source='seller.username')

    class Meta:
        model = Product
        fields = ['id', 'name', 'slug', 'description', 'brand', 'mrp',
                  'discount_percent', 'final_price', 'stock', 'image',
                  'is_active', 'category', 'category_id', 'seller']

class CartItemSerializer(serializers.ModelSerializer):
    product = ProductSerializer(read_only=True)
    product_id = serializers.PrimaryKeyRelatedField(
        queryset=Product.objects.all(), source='product', write_only=True
    )
    subtotal = serializers.ReadOnlyField()

    class Meta:
        model = CartItem
        fields = ['id', 'product', 'product_id', 'quantity', 'subtotal']


class CartSerializer(serializers.ModelSerializer):
    items = CartItemSerializer(many=True, read_only=True)
    total_price = serializers.ReadOnlyField()

    class Meta:
        model = Cart
        fields = ['id', 'items', 'total_price']


class OrderItemSerializer(serializers.ModelSerializer):
    subtotal = serializers.ReadOnlyField()

    class Meta:
        model = OrderItem
        fields = ['id', 'product_name', 'price', 'quantity', 'subtotal']


class OrderSerializer(serializers.ModelSerializer):
    items = OrderItemSerializer(many=True, read_only=True)

    class Meta:
        model = Order
        fields = ['id', 'shipping_address', 'payment_method', 'status',
                  'total_amount', 'created_at', 'items','status']
        read_only_fields = ['status', 'total_amount']


class SignupSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True)
    role = serializers.ChoiceField(choices=Profile.ROLE_CHOICES, default='buyer')

    class Meta:
        model = User
        fields = ['username', 'email', 'password', 'role']

    def create(self, validated_data):
        role = validated_data.pop('role', 'buyer')
        user = User.objects.create_user(
            username=validated_data['username'],
            email=validated_data.get('email', ''),
            password=validated_data['password'],
        )
        Profile.objects.create(user=user, role=role)
        return user

class SellerOrderItemSerializer(serializers.ModelSerializer):
    order_id = serializers.ReadOnlyField(source='order.id')
    buyer = serializers.ReadOnlyField(source='order.user.username')
    shipping_address = serializers.ReadOnlyField(source='order.shipping_address')
    order_status = serializers.ReadOnlyField(source='order.status')
    created_at = serializers.ReadOnlyField(source='order.created_at')
    subtotal = serializers.ReadOnlyField()

    class Meta:
        model = OrderItem
        fields = ['id', 'order_id', 'buyer', 'shipping_address', 'order_status',
                  'created_at', 'product_name', 'price', 'quantity', 'subtotal']
class CropDiagnosisSerializer(serializers.ModelSerializer):
    class Meta:
        model = CropDiagnosis
        fields = ['id', 'image', 'predicted_disease', 'confidence', 'created_at']
        read_only_fields = ['predicted_disease', 'confidence']    

class ReviewSerializer(serializers.ModelSerializer):
    username = serializers.ReadOnlyField(source='user.username')

    class Meta:
        model = Review
        fields = ['id', 'product', 'username', 'rating', 'comment', 'created_at']
        read_only_fields = ['user']    

class OrderStatusUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Order
        fields = ['status']            