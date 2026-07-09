from rest_framework import serializers
from apps.authentication.serializers import AddressSerializer
from .models import Order, OrderItem


class OrderItemSerializer(serializers.ModelSerializer):
    line_total = serializers.FloatField(read_only=True)

    class Meta:
        model = OrderItem
        fields = ("id", "product", "product_name", "unit_price", "quantity", "line_total")


class OrderSerializer(serializers.ModelSerializer):
    items = OrderItemSerializer(many=True, read_only=True)
    delivery_address_detail = AddressSerializer(source="delivery_address", read_only=True)

    class Meta:
        model = Order
        fields = (
            "id", "order_number", "items", "delivery_address", "delivery_address_detail",
            "subtotal", "gst_amount", "delivery_charge", "coupon_code", "discount_amount",
            "total_amount", "status", "payment_method", "estimated_delivery",
            "delivery_otp", "created_at",
        )
        read_only_fields = (
            "order_number", "subtotal", "gst_amount", "delivery_charge",
            "discount_amount", "total_amount", "status", "estimated_delivery",
            "delivery_otp", "created_at",
        )


class CheckoutSerializer(serializers.Serializer):
    """Input payload for POST /api/orders/checkout/"""
    delivery_address = serializers.IntegerField()
    coupon_code = serializers.CharField(required=False, allow_blank=True)
    payment_method = serializers.ChoiceField(
        choices=["cod", "upi", "card", "netbanking", "wallet"], default="cod"
    )
