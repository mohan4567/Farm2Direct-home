from decimal import Decimal
import random

from django.core.management.base import BaseCommand

from apps.products.models import Category, Product


BASE_CATEGORIES = [
    ("Organic Dairy", "Farm-fresh milk, ghee, paneer, curd and more"),
    ("Organic Fruits", "Seasonal, pesticide-free fruits"),
    ("Organic Vegetables", "Fresh vegetables straight from the farm"),
    ("Organic Grocery", "Rice, millets, oils, spices and pantry staples"),
]


class Command(BaseCommand):
    help = "Seeds demo categories and products for Farm2Direct Home."

    def add_arguments(self, parser):
        parser.add_argument(
            "--products",
            type=int,
            default=1400,
            help="Total number of products to generate (>=1000 recommended)",
        )
        parser.add_argument(
            "--seed",
            type=int,
            default=42,
            help="Random seed for deterministic generation",
        )
        parser.add_argument(
            "--reset",
            type=str,
            default="false",
            help="true to delete all existing Category/Product before seeding (dev only)",
        )

    def handle(self, *args, **options):
        target_products = int(options["products"])
        rand_seed = int(options["seed"])
        reset = str(options["reset"]).lower() == "true"

        if reset:
            Product.objects.all().delete()
            Category.objects.all().delete()

        random.seed(rand_seed)

        # 1) Ensure categories exist (seed a few more beyond the original 4)
        extra_categories = [
            ("Organic Eggs", "Country eggs from grass-fed hens"),
            ("Organic Pulses", "Toor, moong, chana & more"),
            ("Organic Honey", "Raw honey with natural flavor"),
            ("Organic Tea & Coffee", "Farm roasted tea leaves & coffee beans"),
            ("Organic Spices", "Turmeric, jeera, pepper, and spice blends"),
        ]

        all_categories = BASE_CATEGORIES + extra_categories

        cat_objs = {}
        for name, desc in all_categories:
            cat, created = Category.objects.get_or_create(
                name=name,
                defaults={"description": desc, "is_active": True},
            )
            cat_objs[name] = cat
            self.stdout.write(self.style.SUCCESS(f"{'Created' if created else 'Exists'}: category {name}"))

        # 2) Generate products
        dairy_subtypes = [
            ("Milk", "litre", Decimal("55"), Decimal("120"), 0),
            ("Curd", "kg", Decimal("35"), Decimal("90"), 5),
            ("Paneer", "kg", Decimal("180"), Decimal("420"), 5),
            ("Ghee", "kg", Decimal("450"), Decimal("1200"), 5),
            ("Yogurt", "pack", Decimal("95"), Decimal("220"), 5),
            ("Cheese", "kg", Decimal("350"), Decimal("900"), 5),
        ]

        fruit_subtypes = [
            ("Mangoes", "kg", Decimal("120"), Decimal("650"), 0),
            ("Bananas", "dozen", Decimal("35"), Decimal("120"), 0),
            ("Apples", "kg", Decimal("90"), Decimal("380"), 0),
            ("Oranges", "kg", Decimal("70"), Decimal("280"), 0),
            ("Grapes", "kg", Decimal("110"), Decimal("420"), 0),
        ]

        veg_subtypes = [
            ("Tomatoes", "kg", Decimal("25"), Decimal("120"), 0),
            ("Spinach", "kg", Decimal("20"), Decimal("90"), 0),
            ("Carrots", "kg", Decimal("35"), Decimal("160"), 0),
            ("Potatoes", "kg", Decimal("20"), Decimal("110"), 0),
            ("Brinjal (Eggplant)", "kg", Decimal("30"), Decimal("140"), 0),
        ]

        grocery_subtypes = [
            ("Basmati Rice", "kg", Decimal("90"), Decimal("260"), 5),
            ("Millet (Jowar/Bajra)", "kg", Decimal("70"), Decimal("220"), 5),
            ("Mustard Oil", "litre", Decimal("250"), Decimal("650"), 5),
            ("Groundnut Oil", "litre", Decimal("280"), Decimal("720"), 5),
            ("Spice Mix", "pack", Decimal("90"), Decimal("260"), 5),
        ]

        other_subtypes = [
            ("Organic Eggs", "dozen", Decimal("60"), Decimal("200"), 0),
            ("Organic Honey", "jar", Decimal("180"), Decimal("900"), 0),
            ("Organic Pulses", "kg", Decimal("80"), Decimal("280"), 5),
            ("Organic Tea", "pack", Decimal("160"), Decimal("700"), 5),
            ("Organic Coffee", "pack", Decimal("260"), Decimal("1200"), 5),
            ("Organic Spices", "pack", Decimal("120"), Decimal("500"), 5),
        ]

        farmers = [
            "Ramesh Yadav",
            "Suresh Patil",
            "Anita Devi",
            "Mahesh Rao",
            "Vinod Kolhe",
            "Lakshmi Iyer",
            "Rajendra Singh",
            "Harpreet Singh",
            "Manoj Deshmukh",
            "Neha Sharma",
            "Vikram Rao",
            "Farhan Shaikh",
        ]
        locations = [
            "Nashik, Maharashtra",
            "Kolhapur, Maharashtra",
            "Anand, Gujarat",
            "Warangal, Telangana",
            "Ratnagiri, Maharashtra",
            "Coimbatore, Tamil Nadu",
            "Amritsar, Punjab",
            "Latur, Maharashtra",
            "Pune, Maharashtra",
            "Jaipur, Rajasthan",
        ]

        category_weights = {
            "Organic Dairy": 0.40,
            "Organic Fruits": 0.20,
            "Organic Vegetables": 0.18,
            "Organic Grocery": 0.16,
            "Organic Eggs": 0.03,
            "Organic Pulses": 0.01,
            "Organic Honey": 0.01,
            "Organic Tea & Coffee": 0.01,
            "Organic Spices": 0.0,
        }

        def pick_weighted_category():
            categories = list(category_weights.keys())
            weights = [category_weights[c] for c in categories]
            return random.choices(categories, weights=weights, k=1)[0]

        def random_price(min_p: Decimal, max_p: Decimal) -> Decimal:
            # uniform then round to 2 decimals
            val = Decimal(random.uniform(float(min_p), float(max_p)))
            return val.quantize(Decimal("0.01"))

        generated = 0
        max_attempts = target_products * 3
        attempts = 0

        # Use stable slug patterns by using slug field auto-save.
        while generated < target_products and attempts < max_attempts:
            attempts += 1
            cat_name = pick_weighted_category()
            if cat_name not in cat_objs:
                continue

            if cat_name == "Organic Dairy":
                subtype, unit, pmin, pmax, gst = random.choice(dairy_subtypes)
                prefix = random.choice(["A2", "Desi", "Farm", "Raw", "Cultured", "Single-Origin"])
                name = f"{prefix} {subtype} ({random.choice(['500ml','750ml','1L','250g','1kg','500g'])})"
                unit_quantity = Decimal(random.choice(["1", "0.5", "0.25", "2"]))
            elif cat_name == "Organic Fruits":
                subtype, unit, pmin, pmax, gst = random.choice(fruit_subtypes)
                name = f"{subtype} — Premium Grade"
                unit_quantity = Decimal("1")
            elif cat_name == "Organic Vegetables":
                subtype, unit, pmin, pmax, gst = random.choice(veg_subtypes)
                name = f"{subtype} — Harvest Fresh"
                unit_quantity = Decimal(random.choice(["0.5", "1"]))
            elif cat_name == "Organic Grocery":
                subtype, unit, pmin, pmax, gst = random.choice(grocery_subtypes)
                name = f"{subtype} — Organic" 
                unit_quantity = Decimal(random.choice(["1", "5", "2"]))
            else:
                subtype, unit, pmin, pmax, gst = random.choice(other_subtypes)
                # Align subtype label with category
                name = f"{subtype} — Premium" 
                unit_quantity = Decimal("1")

            price = random_price(pmin, pmax)
            discount_percent = random.choice([0, 0, 0, 5, 10, 15, 20])

            farmer_name = random.choice(farmers)
            farmer_location = random.choice(locations)
            stock = random.randint(5, 200)

            # Keep get_or_create idempotent by using name uniqueness
            # (Product.slug is unique too; we avoid collisions with index in name)
            product_key = f"{name} [F2D-{generated+1}]"

            # description/nutrition vary lightly
            description = (
                f"Premium quality {product_key.lower()} sourced directly from {farmer_name} in {farmer_location}."
            )
            nutrition_info = "Nutrition facts available on packaging." if cat_name != "Organic Dairy" else "Per serving: energy, protein, fat & carbs (as per pack)."
            storage_instructions = (
                "Store in a cool, dry place. Refrigerate after opening if applicable."
            )

            _, created = Product.objects.get_or_create(
                name=product_key,
                defaults={
                    "category": cat_objs[cat_name],
                    "price": price,
                    "discount_percent": discount_percent,
                    "unit": unit,
                    "unit_quantity": unit_quantity,
                    "stock_quantity": stock,
                    "farmer_name": farmer_name,
                    "farmer_location": farmer_location,
                    "gst_percent": float(gst),
                    "is_organic_certified": True,
                    "is_featured": discount_percent > 0 and random.random() < 0.6,
                    "description": description,
                    "nutrition_info": nutrition_info,
                    "ingredients": "Organic ingredients as per product pack.",
                    "storage_instructions": storage_instructions,
                },
            )
            if created:
                generated += 1

        self.stdout.write(self.style.SUCCESS(f"Seeding complete. Generated {generated} products."))

