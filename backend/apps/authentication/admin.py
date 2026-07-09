from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User, Address


@admin.register(User)
class CustomUserAdmin(UserAdmin):
    list_display = ("email", "username", "phone_number", "is_email_verified", "is_staff")
    search_fields = ("email", "username", "phone_number")
    fieldsets = UserAdmin.fieldsets + (
        ("Farm2Direct Info", {"fields": ("phone_number", "is_email_verified")}),
    )


@admin.register(Address)
class AddressAdmin(admin.ModelAdmin):
    list_display = ("user", "full_name", "city", "label", "is_default")
    list_filter = ("label", "city")
