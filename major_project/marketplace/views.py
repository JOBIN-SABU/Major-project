from rest_framework import generics, status, permissions
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.authtoken.models import Token
from django.contrib.auth import authenticate
from django.db import transaction
from django.shortcuts import get_object_or_404
from .models import Category, Product, Cart, CartItem, Order, OrderItem,Profile
from .serializers import (
    CategorySerializer, ProductSerializer, CartSerializer,
    OrderSerializer, SignupSerializer
)
from .serializers import SellerOrderItemSerializer
import random
from datetime import datetime, timedelta
from rest_framework.views import APIView
from rest_framework.parsers import MultiPartParser
from .ml_utils import predict_disease
from .models import CropDiagnosis
from .serializers import CropDiagnosisSerializer 
from .external_apis import fetch_weather, fetch_mandi_prices
from .external_apis import fetch_mandi_prices
import requests
from .models import Review
from .serializers import ReviewSerializer

# ---------- AUTH ----------
class SignupAPIView(APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        serializer = SignupSerializer(data=request.data)
        if serializer.is_valid():
            user = serializer.save()
            token, _ = Token.objects.get_or_create(user=user)
            return Response({
                'token': token.key,
                'username': user.username,
                'role': user.profile.role,
            }, status=201)
        return Response(serializer.errors, status=400)


class LoginAPIView(APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        username = request.data.get('username')
        password = request.data.get('password')
        user = authenticate(username=username, password=password)
        if user:
            token, _ = Token.objects.get_or_create(user=user)
            return Response({
                'token': token.key,
                'username': user.username,
                'role': user.profile.role,
            })
        return Response({'error': 'Invalid credentials'}, status=400)


class LogoutAPIView(APIView):
    def post(self, request):
        request.user.auth_token.delete()
        return Response(status=204)


# ---------- CATALOG ----------
class CategoryListAPIView(generics.ListAPIView):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer
    permission_classes = [permissions.AllowAny]


class ProductListAPIView(generics.ListAPIView):
    serializer_class = ProductSerializer
    permission_classes = [permissions.AllowAny]

    def get_queryset(self):
        qs = Product.objects.filter(is_active=True)
        category = self.request.query_params.get('category')
        search = self.request.query_params.get('search')
        min_price = self.request.query_params.get('min_price')
        max_price = self.request.query_params.get('max_price')

        if category:
            qs = qs.filter(category__slug=category)
        if search:
            qs = qs.filter(name__icontains=search) | qs.filter(brand__icontains=search)
        if min_price:
            qs = qs.filter(mrp__gte=min_price)
        if max_price:
            qs = qs.filter(mrp__lte=max_price)
        return qs


class ProductDetailAPIView(generics.RetrieveAPIView):
    queryset = Product.objects.filter(is_active=True)
    serializer_class = ProductSerializer
    permission_classes = [permissions.AllowAny]
    lookup_field = 'slug'


# ---------- CART ----------
class CartAPIView(APIView):
    def get(self, request):
        cart, _ = Cart.objects.get_or_create(user=request.user)
        return Response(CartSerializer(cart).data)


class AddToCartAPIView(APIView):
    def post(self, request, product_id):
        product = get_object_or_404(Product, id=product_id)
        cart, _ = Cart.objects.get_or_create(user=request.user)
        item, created = CartItem.objects.get_or_create(cart=cart, product=product)
        if not created:
            item.quantity += 1
        item.save()
        return Response(CartSerializer(cart).data, status=201)


class UpdateCartItemAPIView(APIView):
    def post(self, request, item_id):
        item = get_object_or_404(CartItem, id=item_id, cart__user=request.user)
        action = request.data.get('action')
        if action == 'increase':
            item.quantity += 1
            item.save()
        elif action == 'decrease':
            item.quantity -= 1
            if item.quantity <= 0:
                item.delete()
            else:
                item.save()
        elif action == 'remove':
            item.delete()
        cart = Cart.objects.get(user=request.user)
        return Response(CartSerializer(cart).data)


# ---------- ORDERS ----------
class CheckoutAPIView(APIView):
    def post(self, request):
        cart, _ = Cart.objects.get_or_create(user=request.user)
        if not cart.items.exists():
            return Response({'error': 'Cart is empty'}, status=400)

        for cart_item in cart.items.all():
            if cart_item.quantity > cart_item.product.stock:
                return Response(
                    {'error': f'Insufficient stock for {cart_item.product.name}'},
                    status=400
                )

        address = request.data.get('shipping_address')
        payment_method = request.data.get('payment_method')

        with transaction.atomic():
            order = Order.objects.create(
                user=request.user,
                shipping_address=address,
                payment_method=payment_method,
                total_amount=cart.total_price,
            )
            for cart_item in cart.items.all():
                OrderItem.objects.create(
                    order=order,
                    product=cart_item.product,
                    product_name=cart_item.product.name,
                    price=cart_item.product.final_price,
                    quantity=cart_item.quantity,
                )
                cart_item.product.stock -= cart_item.quantity
                cart_item.product.save()
            cart.items.all().delete()

        return Response(OrderSerializer(order).data, status=201)

class OrderListAPIView(generics.ListAPIView):
    serializer_class = OrderSerializer

    def get_queryset(self):
        return Order.objects.filter(user=self.request.user).order_by('-created_at')



class IsSeller(permissions.BasePermission):
    def has_permission(self, request, view):
        return (
            request.user.is_authenticated
            and hasattr(request.user, 'profile')
            and request.user.profile.role == 'seller'
        )


class IsOwnerOrReadOnly(permissions.BasePermission):
    def has_object_permission(self, request, view, obj):
        if request.method in permissions.SAFE_METHODS:
            return True
        return obj.seller_id == request.user.id    
# ---------- SELLER ----------
class SellerProductListCreateAPIView(generics.ListCreateAPIView):
    serializer_class = ProductSerializer
    permission_classes = [IsSeller]

    def get_queryset(self):
        return Product.objects.filter(seller=self.request.user)

    def perform_create(self, serializer):
        serializer.save(seller=self.request.user)


class SellerProductDetailAPIView(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = ProductSerializer
    permission_classes = [IsSeller, IsOwnerOrReadOnly]

    def get_queryset(self):
        return Product.objects.filter(seller=self.request.user)


class SellerOrderItemsAPIView(generics.ListAPIView):
    serializer_class = SellerOrderItemSerializer
    permission_classes = [IsSeller]

    def get_queryset(self):
        return OrderItem.objects.filter(
            product__seller=self.request.user
        ).order_by('-order__created_at')    

class WeatherAPIView(APIView):
    permission_classes = [permissions.AllowAny]

    def get(self, request):
        location = request.query_params.get('location', 'Vidisha')
        try:
            data = fetch_weather(location)
            return Response(data)
        except requests.RequestException:
            return Response({'error': 'Weather service unavailable'}, status=503)



class MandiPriceAPIView(APIView):
    permission_classes = [permissions.AllowAny]

    def get(self, request):
        state = request.query_params.get('state', 'Madhya Pradesh')
        crop = request.query_params.get('crop')

        try:
            prices = fetch_mandi_prices(state, crop)
            return Response({'state': state, 'crop': crop, 'prices': prices})
        except requests.RequestException:
            return Response({'error': 'Mandi price service unavailable'}, status=503)
SOIL_TYPES = ['Alluvial', 'Black (Regur)', 'Red', 'Laterite', 'Sandy Loam']
class SoilHealthAPIView(APIView):
    permission_classes = [permissions.AllowAny]

    def get(self, request):
        location = request.query_params.get('location', 'Vidisha')

        mock_data = {
            'location': location,
            'soil_type': random.choice(SOIL_TYPES),
            'ph_level': round(random.uniform(5.5, 8.0), 1),
            'nitrogen_kg_per_ha': random.randint(150, 400),
            'phosphorus_kg_per_ha': random.randint(10, 60),
            'potassium_kg_per_ha': random.randint(100, 350),
            'organic_carbon_percent': round(random.uniform(0.3, 1.2), 2),
            'recommendations': [
                'Apply balanced NPK fertilizer based on current nutrient levels.',
                'Consider organic compost to improve soil organic carbon.',
                'Retest soil every 2-3 years for updated recommendations.',
            ],
            'last_tested': (datetime.now() - timedelta(days=random.randint(30, 700))).strftime('%Y-%m-%d'),
        }
        return Response(mock_data)

class CropDoctorAPIView(APIView):
    parser_classes = [MultiPartParser]

    def post(self, request):
        image_file = request.FILES.get('image')
        if not image_file:
            return Response({'error': 'No image uploaded'}, status=400)

        result = predict_disease(image_file)

        diagnosis = CropDiagnosis.objects.create(
            user=request.user,
            image=image_file,
            predicted_disease=result['disease'],
            confidence=result['confidence'],
        )

        return Response({
            'id': diagnosis.id,
            'disease': result['disease'],
            'confidence': result['confidence'],
            'all_predictions': result['all_predictions'],
            'image_url': diagnosis.image.url,
        }, status=201)


class CropDiagnosisHistoryAPIView(generics.ListAPIView):
    serializer_class = CropDiagnosisSerializer

    def get_queryset(self):
        return CropDiagnosis.objects.filter(user=self.request.user).order_by('-created_at')

class ReviewListCreateAPIView(generics.ListCreateAPIView):
    serializer_class = ReviewSerializer

    def get_queryset(self):
        product_id = self.kwargs['product_id']
        return Review.objects.filter(product_id=product_id).order_by('-created_at')

    def perform_create(self, serializer):
        serializer.save(user=self.request.user, product_id=self.kwargs['product_id'])


class SellerOrderStatusUpdateAPIView(APIView):
    permission_classes = [IsSeller]

    def patch(self, request, order_id):
        order = get_object_or_404(Order, id=order_id, items__product__seller=request.user)
        new_status = request.data.get('status')
        valid_statuses = dict(Order.STATUS_CHOICES).keys()
        if new_status not in valid_statuses:
            return Response({'error': 'Invalid status'}, status=400)
        order.status = new_status
        order.save()
        return Response(OrderSerializer(order).data)        

    