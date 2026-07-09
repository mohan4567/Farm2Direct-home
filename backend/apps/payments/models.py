import uuid
from django.db import models
from apps.orders.models import Order


class Payment(models.Model):
    """
    Sandbox payment record. No money actually moves — this simulates a gateway
    callback so the checkout flow is fully testable end-to-end. Swapping in a
    real provider (Razorpay/PhonePe/Stripe) later means: replace `process()`'s
    body with a real API call + webhook verification; the model/API shape here
    is designed to stay the same.
    """
    METHOD_CHOICES = (
        ("upi", "UPI"),
        ("card", "Debit/Credit Card"),
        ("netbanking", "Net Banking"),
        ("wallet", "Wallet"),
        ("cod", "Cash on Delivery"),
    )
    STATUS_CHOICES = (
        ("initiated", "Initiated"),
        ("success", "Success"),
        ("failed", "Failed"),
    )

    order = models.OneToOneField(Order, on_delete=models.CASCADE, related_name="payment")
    transaction_id = models.CharField(max_length=40, unique=True, editable=False)
    method = models.CharField(max_length=20, choices=METHOD_CHOICES)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default="initiated")
    gateway_reference = models.CharField(max_length=100, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def save(self, *args, **kwargs):
        if not self.transaction_id:
            self.transaction_id = f"TXN{uuid.uuid4().hex[:16].upper()}"
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.transaction_id} ({self.status})"
