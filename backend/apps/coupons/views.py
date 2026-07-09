from rest_framework import permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Coupon


class ApplyCouponView(APIView):
    """POST /api/coupons/apply/  { code, order_value } -> { valid, discount, message }"""
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        code = request.data.get("code", "").strip().upper()
        order_value = request.data.get("order_value", 0)
        coupon = Coupon.objects.filter(code__iexact=code).first()
        if not coupon:
            return Response({"valid": False, "message": "Invalid coupon code."}, status=status.HTTP_404_NOT_FOUND)

        valid, message = coupon.is_valid(order_value)
        if not valid:
            return Response({"valid": False, "message": message}, status=status.HTTP_400_BAD_REQUEST)

        discount = coupon.calculate_discount(order_value)
        return Response({
            "valid": True,
            "code": coupon.code,
            "discount": discount,
            "message": f"Coupon applied! You saved ₹{discount}.",
        })
