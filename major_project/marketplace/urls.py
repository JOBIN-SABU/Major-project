from django.urls import path
from . import views

urlpatterns = [
    path('signup/', views.SignupAPIView.as_view(), name='api_signup'),
    path('login/', views.LoginAPIView.as_view(), name='api_login'),
    path('logout/', views.LogoutAPIView.as_view(), name='api_logout'),

    path('categories/', views.CategoryListAPIView.as_view(), name='api_categories'),
    path('products/', views.ProductListAPIView.as_view(), name='api_products'),
    path('products/<slug:slug>/', views.ProductDetailAPIView.as_view(), name='api_product_detail'),

    path('cart/', views.CartAPIView.as_view(), name='api_cart'),
    path('cart/add/<int:product_id>/', views.AddToCartAPIView.as_view(), name='api_add_to_cart'),
    path('cart/update/<int:item_id>/', views.UpdateCartItemAPIView.as_view(), name='api_update_cart_item'),

    path('checkout/', views.CheckoutAPIView.as_view(), name='api_checkout'),
    path('orders/', views.OrderListAPIView.as_view(), name='api_orders'),
    path('seller/products/', views.SellerProductListCreateAPIView.as_view(), name='seller_products'),
    path('seller/products/<int:pk>/', views.SellerProductDetailAPIView.as_view(), name='seller_product_detail'),
    path('seller/orders/', views.SellerOrderItemsAPIView.as_view(), name='seller_orders'),
    path('weather/', views.WeatherAPIView.as_view(), name='api_weather'),
    path('mandi-prices/', views.MandiPriceAPIView.as_view(), name='api_mandi_prices'),
    path('soil-health/', views.SoilHealthAPIView.as_view(), name='api_soil_health'),
    path('crop-doctor/', views.CropDoctorAPIView.as_view(), name='api_crop_doctor'),
    path('crop-doctor/history/', views.CropDiagnosisHistoryAPIView.as_view(), name='api_crop_doctor_history'),
    path('products/<int:product_id>/reviews/', views.ReviewListCreateAPIView.as_view(), name='product_reviews'),
    path('seller/orders/<int:order_id>/status/', views.SellerOrderStatusUpdateAPIView.as_view(), name='seller_order_status')
]