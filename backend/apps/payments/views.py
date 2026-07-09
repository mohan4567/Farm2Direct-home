import random
from rest_framework import permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.orders.models import Order
from .models import Payment
from .serializers import PaymentSerializer


class InitiatePaymentView(APIView):
    """
    POST /api/payments/initiate/  { order: <id>, method: "upi" }
    Creates a Payment record in 'initiated' state. In a real integration this
    is where you'd call out to the gateway and return a redirect/QR payload.
    """
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        order = Order.objects.filter(id=request.data.get("order"), user=request.user).first()
        if not order:
            return Response({"detail": "Order not found."}, status=status.HTTP_404_NOT_FOUND)
        if hasattr(order, "payment"):
            return Response(PaymentSerializer(order.payment).data)

        payment = Payment.objects.create(
            order=order,
            method=request.data.get("method", order.payment_method),
            amount=order.total_amount,
            status="success" if order.payment_method == "cod" else "initiated",
        )
        return Response(PaymentSerializer(payment).data, status=status.HTTP_201_CREATED)


class SandboxCallbackView(APIView):
    """
    POST /api/payments/<id>/sandbox_callback/
    Simulates the gateway telling us the payment succeeded or failed — stands
    in for a real webhook until a live gateway is wired in. Always "succeeds"
    unless the client explicitly asks to simulate a failure, so the checkout
    flow can be demoed end-to-end without a payment provider.
    """
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, payment_id=None):
        payment = Payment.objects.filter(id=payment_id, order__user=request.user).first()
        if not payment:
            return Response({"detail": "Payment not found."}, status=status.HTTP_404_NOT_FOUND)

        simulate_failure = request.data.get("simulate_failure", False)
        payment.status = "failed" if simulate_failure else "success"
        payment.gateway_reference = f"SANDBOX-{random.randint(100000, 999999)}"
        payment.save(update_fields=["status", "gateway_reference"])

        if payment.status == "success":
            payment.order.status = "preparing"
            payment.order.save(update_fields=["status"])

        return Response(PaymentSerializer(payment).data)


class InvoiceView(APIView):
    """GET /api/payments/invoice/<order_id>/ -> GST invoice as JSON (render/print client-side or export to PDF)."""
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request, order_id=None):
        order = Order.objects.filter(id=order_id, user=request.user).first()
        if not order:
            return Response({"detail": "Order not found."}, status=status.HTTP_404_NOT_FOUND)

        line_items = [
            {
                "product_name": item.product_name,
                "quantity": item.quantity,
                "unit_price": float(item.unit_price),
                "line_total": item.line_total,
            }
            for item in order.items.all()
        ]
        invoice = {
            "invoice_number": f"INV-{order.order_number}",
            "order_number": order.order_number,
            "billed_to": {
                "name": order.delivery_address.full_name,
                "address": f"{order.delivery_address.line1}, {order.delivery_address.city}, "
                           f"{order.delivery_address.state} - {order.delivery_address.pincode}",
                "phone": order.delivery_address.phone_number,
            },
            "line_items": line_items,
            "subtotal": float(order.subtotal),
            "gst_amount": float(order.gst_amount),
            "delivery_charge": float(order.delivery_charge),
            "discount_amount": float(order.discount_amount),
            "total_amount": float(order.total_amount),
            "payment_method": order.payment_method,
            "date": order.created_at.strftime("%d %b %Y"),
        }
        return Response(invoice)
