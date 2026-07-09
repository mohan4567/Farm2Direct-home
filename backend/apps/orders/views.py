import random
from decimal import Decimal
from django.utils import timezone
from datetime import timedelta

from rest_framework import permissions, status, viewsets
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.decorators import action

from apps.cart.models import Cart
from apps.authentication.models import Address
from apps.coupons.models import Coupon
from .models import Order, OrderItem
from .serializers import OrderSerializer, CheckoutSerializer

# Flat delivery charge under this subtotal; free above it.
FREE_DELIVERY_THRESHOLD = Decimal("499.00")
STANDARD_DELIVERY_CHARGE = Decimal("49.00")


class CheckoutView(APIView):
    """
    POST /api/orders/checkout/
    Body: { delivery_address: <id>, coupon_code: "SAVE10" (optional), payment_method: "cod" }

    Converts the current cart into an Order: recalculates GST per product,
    applies delivery charge, validates + applies coupon, deducts stock,
    empties the cart, and returns the created order. Payment capture itself
    is a separate step against /api/payments/ (mock gateway in this build).
    """
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        serializer = CheckoutSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data

        cart = Cart.objects.filter(user=request.user).first()
        if not cart or not cart.items.exists():
            return Response({"detail": "Your cart is empty."}, status=status.HTTP_400_BAD_REQUEST)

        address = Address.objects.filter(id=data["delivery_address"], user=request.user).first()
        if not address:
            return Response({"detail": "Delivery address not found."}, status=status.HTTP_404_NOT_FOUND)

        items = list(cart.items.select_related("product").all())
        for item in items:
            if item.product.stock_quantity < item.quantity:
                return Response(
                    {"detail": f"'{item.product.name}' only has {item.product.stock_quantity} left in stock."},
                    status=status.HTTP_400_BAD_REQUEST,
                )

        subtotal = Decimal(str(sum(item.line_total for item in items)))
        gst_amount = Decimal("0.00")
        for item in items:
            gst_amount += Decimal(str(item.line_total)) * (item.product.gst_percent / Decimal("100"))
        gst_amount = gst_amount.quantize(Decimal("0.01"))

        delivery_charge = Decimal("0.00") if subtotal >= FREE_DELIVERY_THRESHOLD else STANDARD_DELIVERY_CHARGE

        discount_amount = Decimal("0.00")
        coupon_code = data.get("coupon_code", "").strip().upper()
        if coupon_code:
            coupon = Coupon.objects.filter(code__iexact=coupon_code).first()
            if not coupon:
                return Response({"detail": "Invalid coupon code."}, status=status.HTTP_400_BAD_REQUEST)
            valid, message = coupon.is_valid(subtotal)
            if not valid:
                return Response({"detail": message}, status=status.HTTP_400_BAD_REQUEST)
            discount_amount = Decimal(str(coupon.calculate_discount(subtotal)))
            coupon.times_used += 1
            coupon.save(update_fields=["times_used"])

        total_amount = (subtotal + gst_amount + delivery_charge - discount_amount).quantize(Decimal("0.01"))

        order = Order.objects.create(
            user=request.user,
            delivery_address=address,
            subtotal=subtotal,
            gst_amount=gst_amount,
            delivery_charge=delivery_charge,
            coupon_code=coupon_code,
            discount_amount=discount_amount,
            total_amount=total_amount,
            payment_method=data["payment_method"],
            estimated_delivery=timezone.now() + timedelta(hours=24),
            delivery_otp=f"{random.randint(0, 999999):06d}",
            status="pending" if data["payment_method"] != "cod" else "preparing",
        )

        for item in items:
            OrderItem.objects.create(
                order=order,
                product=item.product,
                product_name=item.product.name,
                unit_price=item.product.discounted_price,
                quantity=item.quantity,
            )
            item.product.stock_quantity -= item.quantity
            item.product.save(update_fields=["stock_quantity"])

        cart.items.all().delete()

        return Response(OrderSerializer(order).data, status=status.HTTP_201_CREATED)


class OrderViewSet(viewsets.ReadOnlyModelViewSet):
    """
    GET /api/orders/orders/           -> logged-in user's order history
    GET /api/orders/orders/<id>/      -> single order detail (for tracking + invoice)
    """
    serializer_class = OrderSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        if self.request.user.is_staff:
            return Order.objects.all()
        return Order.objects.filter(user=self.request.user)

    @action(detail=True, methods=["post"], permission_classes=[permissions.IsAdminUser])
    def update_status(self, request, pk=None):
        """Admin-only: advance an order's fulfillment status."""
        order = self.get_object()
        new_status = request.data.get("status")
        valid_statuses = dict(Order.STATUS_CHOICES)
        if new_status not in valid_statuses:
            return Response({"detail": "Invalid status."}, status=status.HTTP_400_BAD_REQUEST)
        order.status = new_status
        order.save(update_fields=["status"])
        return Response(OrderSerializer(order).data)
