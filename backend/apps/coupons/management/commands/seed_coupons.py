from datetime import timedelta

from django.core.management.base import BaseCommand
from django.utils import timezone

from apps.coupons.models import Coupon


class Command(BaseCommand):
    help = "Seeds coupon/offers for Farm2Direct Home."

    def add_arguments(self, parser):
        parser.add_argument("--count", type=int, default=40, help="How many coupons to seed")

    def handle(self, *args, **options):
        count = options["count"]

        now = timezone.now()
        base_codes = [
            ("SAVE10", "percent", 10),
            ("SAVE15", "percent", 15),
            ("SAVE20", "percent", 20),
            ("FLAT100", "flat", 100),
            ("FLAT200", "flat", 200),
        ]

        # Ensure a few known coupons exist
        for code, d_type, d_val in base_codes:
            Coupon.objects.update_or_create(
                code=code,
                defaults={
                    "discount_type": d_type,
                    "discount_value": d_val,
                    "min_order_value": 0,
                    "max_discount_amount": 300,
                    "valid_from": now - timedelta(days=1),
                    "valid_until": now + timedelta(days=30),
                    "usage_limit": 9999,
                    "times_used": 0,
                    "is_active": True,
                },
            )

        # Generate additional coupons
        # Uses deterministic codes so seeding is idempotent.
        for i in range(max(0, count - len(base_codes))):
            code = f"OFFER{i+1:04d}"
            if Coupon.objects.filter(code=code).exists():
                continue

            if i % 4 == 0:
                discount_type = "percent"
                discount_value = (5 + (i % 21))  # 5..25
                max_discount_amount = 250
            elif i % 4 == 1:
                discount_type = "percent"
                discount_value = (10 + (i % 31))  # 10..40
                max_discount_amount = 500
            elif i % 4 == 2:
                discount_type = "flat"
                discount_value = 50 + (i % 6) * 25  # 50..175
                max_discount_amount = None
            else:
                discount_type = "flat"
                discount_value = 100 + (i % 6) * 50  # 100..350
                max_discount_amount = None

            min_order_value = 199 + (i % 6) * 100  # 199..699

            Coupon.objects.create(
                code=code,
                discount_type=discount_type,
                discount_value=discount_value,
                min_order_value=min_order_value,
                max_discount_amount=max_discount_amount,
                valid_from=now - timedelta(days=(i % 3)),
                valid_until=now + timedelta(days=10 + (i % 40)),
                usage_limit=500,
                times_used=0,
                is_active=True,
            )

        self.stdout.write(self.style.SUCCESS(f"Coupons seeding complete. Target count: {count}"))

