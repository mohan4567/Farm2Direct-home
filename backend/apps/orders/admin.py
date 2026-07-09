from django.contrib import admin
from .models import Order, OrderItem


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    readonly_fields = ("product", "product_name", "unit_price", "quantity")


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ("order_number", "user", "status", "total_amount", "payment_method", "created_at")
    list_filter = ("status", "payment_method")
    search_fields = ("order_number", "user__email")
    readonly_fields = ("order_number", "subtotal", "gst_amount", "delivery_charge", "discount_amount", "total_amount", "delivery_otp")
    inlines = [OrderItemInline]
