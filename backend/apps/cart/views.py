from rest_framework import permissions, status, viewsets
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.products.models import Product
from .models import Cart, CartItem, WishlistItem
from .serializers import CartSerializer, CartItemSerializer, WishlistItemSerializer


class CartView(APIView):
    """GET /api/cart/  -> current user's cart (auto-created if missing)."""
    permission_classes = [permissions.IsAuthenticated]

    def get_object(self, user):
        cart, _ = Cart.objects.get_or_create(user=user)
        return cart

    def get(self, request):
        cart = self.get_object(request.user)
        return Response(CartSerializer(cart).data)


class CartItemView(APIView):
    """
    POST   /api/cart/items/           { product: id, quantity: n } -> add or increment
    PATCH  /api/cart/items/<id>/      { quantity: n }               -> set quantity
    DELETE /api/cart/items/<id>/                                     -> remove line item
    """
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        cart, _ = Cart.objects.get_or_create(user=request.user)
        product_id = request.data.get("product")
        quantity = int(request.data.get("quantity", 1))
        product = Product.objects.filter(id=product_id, is_active=True).first()
        if not product:
            return Response({"detail": "Product not found."}, status=status.HTTP_404_NOT_FOUND)
        if product.stock_quantity < quantity:
            return Response({"detail": "Not enough stock available."}, status=status.HTTP_400_BAD_REQUEST)

        item, created = CartItem.objects.get_or_create(cart=cart, product=product, defaults={"quantity": quantity})
        if not created:
            item.quantity += quantity
            item.save()
        return Response(CartSerializer(cart).data, status=status.HTTP_201_CREATED)

    def patch(self, request, item_id=None):
        item = CartItem.objects.filter(id=item_id, cart__user=request.user).first()
        if not item:
            return Response({"detail": "Cart item not found."}, status=status.HTTP_404_NOT_FOUND)
        quantity = int(request.data.get("quantity", item.quantity))
        if quantity <= 0:
            item.delete()
        else:
            item.quantity = quantity
            item.save()
        return Response(CartSerializer(item.cart if quantity > 0 else Cart.objects.get(user=request.user)).data)

    def delete(self, request, item_id=None):
        item = CartItem.objects.filter(id=item_id, cart__user=request.user).first()
        if not item:
            return Response({"detail": "Cart item not found."}, status=status.HTTP_404_NOT_FOUND)
        cart = item.cart
        item.delete()
        return Response(CartSerializer(cart).data)


class WishlistViewSet(viewsets.ModelViewSet):
    serializer_class = WishlistItemSerializer
    permission_classes = [permissions.IsAuthenticated]
    http_method_names = ["get", "post", "delete"]

    def get_queryset(self):
        return WishlistItem.objects.filter(user=self.request.user)

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)
