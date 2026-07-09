from django.core.management.base import BaseCommand


class Command(BaseCommand):
    help = "Seeds large demo dataset (categories/products + coupons) for Farm2Direct Home."

    def add_arguments(self, parser):
        parser.add_argument("--products", type=int, default=1400, help="Number of products to generate")
        parser.add_argument("--coupons", type=int, default=60, help="Number of coupons to generate")

    def handle(self, *args, **options):
        products = options["products"]
        coupons = options["coupons"]

        # Import locally to avoid Django setup issues during command registration
        from django.core.management import call_command

        call_command("seed_demo_data", "--products", str(products), "--reset", "false")
        call_command("seed_coupons", "--count", str(coupons))

        self.stdout.write(self.style.SUCCESS("Large dataset seeding completed."))

