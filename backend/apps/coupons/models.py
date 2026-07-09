from django.db import models
from django.utils import timezone


class Coupon(models.Model):
    DISCOUNT_TYPES = (
        ("percent", "Percentage"),
        ("flat", "Flat Amount"),
    )
    code = models.CharField(max_length=30, unique=True)
    discount_type = models.CharField(max_length=10, choices=DISCOUNT_TYPES, default="percent")
    discount_value = models.DecimalField(max_digits=8, decimal_places=2)
    min_order_value = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    max_discount_amount = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    valid_from = models.DateTimeField(default=timezone.now)
    valid_until = models.DateTimeField()
    usage_limit = models.PositiveIntegerField(default=1, help_text="Total redemptions allowed across all users")
    times_used = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return self.code

    def is_valid(self, order_value):
        now = timezone.now()
        if not self.is_active:
            return False, "Coupon is not active."
        if now < self.valid_from or now > self.valid_until:
            return False, "Coupon has expired."
        if self.times_used >= self.usage_limit:
            return False, "Coupon usage limit reached."
        if order_value < self.min_order_value:
            return False, f"Minimum order value is ₹{self.min_order_value}."
        return True, ""

    def calculate_discount(self, order_value):
        if self.discount_type == "percent":
            discount = float(order_value) * float(self.discount_value) / 100
            if self.max_discount_amount:
                discount = min(discount, float(self.max_discount_amount))
        else:
            discount = float(self.discount_value)
        return round(min(discount, float(order_value)), 2)
