from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import CartView, CartItemView, WishlistViewSet

router = DefaultRouter()
router.register("wishlist", WishlistViewSet, basename="wishlist")

urlpatterns = [
    path("", CartView.as_view(), name="cart-detail"),
    path("items/", CartItemView.as_view(), name="cart-item-add"),
    path("items/<int:item_id>/", CartItemView.as_view(), name="cart-item-detail"),
    path("", include(router.urls)),
]
