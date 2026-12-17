from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register(r'products', views.ProductViewSet)
router.register(r'orders', views.OrderViewSet)

urlpatterns = [
    # Frontend Pages
    path('', views.home_view, name='home'),
    path('shop/', views.shop_view, name='shop'),
    path('frame/<slug:slug>/', views.product_detail_view, name='product_detail'),
    path('customize/', views.customize_view, name='customize'),
    path('customize/<int:product_id>/', views.customize_view, name='customize_product'),
    path('wishlist/', views.wishlist_view, name='wishlist'),
    path('cart/', views.cart_view, name='cart'),
    path('checkout/', views.checkout_view, name='checkout'),
    path('place-order/', views.place_order_view, name='place_order'),
    path('order-confirmation/<str:order_number>/', views.order_confirmation_view, name='order_confirmation'),
    path('track/', views.order_tracking_view, name='order_tracking'),
    path('invoice/<str:order_number>/', views.download_invoice_view, name='download_invoice'),

    # Admin & Production Portals
    path('admin-dashboard/', views.admin_dashboard_view, name='admin_dashboard'),
    path('production-portal/', views.production_portal_view, name='production_portal'),

    # APIs
    path('api/', include(router.urls)),
    path('api/cart/add/', views.add_to_cart_api, name='api_add_to_cart'),
    path('api/cart/remove/', views.remove_from_cart_api, name='api_remove_from_cart'),
    path('api/wishlist/toggle/', views.toggle_wishlist_api, name='api_toggle_wishlist'),
    path('api/coupon/apply/', views.apply_coupon_api, name='api_apply_coupon'),
]
