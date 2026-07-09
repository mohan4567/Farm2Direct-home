import os
import random
from io import BytesIO

from django.conf import settings
from django.core.files.base import ContentFile
from django.core.management.base import BaseCommand
from django.utils import timezone
from django.db.models import Count, Max
from PIL import Image, ImageDraw, ImageFont

from apps.authentication.models import User
from apps.products.models import Product, ProductImage, Review



class Command(BaseCommand):
    help = "Seeds product gallery images + customer reviews with more realistic visuals + social-proof style review photos." 



    def add_arguments(self, parser):
        parser.add_argument("--reviews-per-product", type=int, default=2)
        parser.add_argument("--images-per-product", type=int, default=2)
        parser.add_argument("--users", type=int, default=30, help="How many demo users to create if not enough exist")
        parser.add_argument("--seed", type=int, default=123)

    def _get_font(self, size=26):
        # Try a couple default fonts. If none found, PIL will fall back.
        candidates = [
            "arial.ttf",
            "DejaVuSans.ttf",
            "DejaVuSans-Bold.ttf",
        ]
        for c in candidates:
            try:
                return ImageFont.truetype(c, size=size)
            except Exception:
                continue
        return ImageFont.load_default()

    def _make_product_pack_image(self, text, color1, color2, w=900, h=600):
        """More realistic product-gallery mock: textured background + pack card."""
        img = Image.new("RGB", (w, h), color1)
        draw = ImageDraw.Draw(img)

        # Textured background (noise + subtle gradients)
        for y in range(h):
            t = y / float(h)
            r = int(color1[0] * (1 - t) + color2[0] * t)
            g = int(color1[1] * (1 - t) + color2[1] * t)
            b = int(color1[2] * (1 - t) + color2[2] * t)
            draw.line([(0, y), (w, y)], fill=(r, g, b))

        # Add a few translucent circles for depth
        overlay = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        od = ImageDraw.Draw(overlay)
        for _ in range(18):
            cx = random.randint(-50, w + 50)
            cy = random.randint(-50, h + 50)
            rad = random.randint(60, 180)
            alpha = random.randint(20, 55)
            od.ellipse([cx - rad, cy - rad, cx + rad, cy + rad], fill=(255, 255, 255, alpha))
        img = Image.alpha_composite(img.convert("RGBA"), overlay).convert("RGB")
        draw = ImageDraw.Draw(img)

        # Pack card
        pad = 42
        card = [pad, pad, w - pad, h - pad]
        draw.rounded_rectangle(card, radius=34, fill=(255, 255, 255), outline=(230, 230, 230), width=3)

        # Shadow-ish behind pack
        shadow = [w * 0.52, h * 0.62, w * 0.82, h * 0.86]
        draw.ellipse(shadow, fill=(0, 0, 0, 30))

        # Pack icon (bottle/jar/box style)
        pack_x1 = int(w * 0.55)
        pack_y1 = int(h * 0.22)
        pack_x2 = int(w * 0.83)
        pack_y2 = int(h * 0.78)

        kind = random.choice(["bottle", "jar", "box"])
        accent = color2
        body = (245, 248, 245)
        outline = (40, 40, 40)

        if kind == "bottle":
            draw.rounded_rectangle([pack_x1, pack_y1, pack_x2, pack_y2], radius=28, fill=body, outline=(210, 210, 210), width=3)
            neck = [int((pack_x1 + pack_x2) * 0.45), pack_y1 - 10, int((pack_x1 + pack_x2) * 0.55), pack_y1 + 90]
            draw.rounded_rectangle(neck, radius=14, fill=(240, 242, 240), outline=(210, 210, 210), width=3)
            label = [pack_x1 + 55, pack_y1 + 130, pack_x2 - 55, pack_y2 - 90]
            draw.rounded_rectangle(label, radius=20, fill=accent, outline=None)
        elif kind == "jar":
            draw.rounded_rectangle([pack_x1 + 10, pack_y1, pack_x2 - 10, pack_y2], radius=30, fill=body, outline=(210, 210, 210), width=3)
            lid = [pack_x1 + 40, pack_y1 - 18, pack_x2 - 40, pack_y1 + 35]
            draw.rounded_rectangle(lid, radius=14, fill=accent, outline=None)
            label = [pack_x1 + 52, pack_y1 + 120, pack_x2 - 52, pack_y2 - 95]
            draw.rounded_rectangle(label, radius=22, fill=accent, outline=None)
        else:  # box
            draw.rounded_rectangle([pack_x1, pack_y1 + 40, pack_x2, pack_y2], radius=18, fill=body, outline=(210, 210, 210), width=3)
            band = [pack_x1 + 30, pack_y1 + 90, pack_x2 - 30, pack_y1 + 210]
            draw.rounded_rectangle(band, radius=14, fill=accent, outline=None)

        # Text on card (left side)
        font = self._get_font(size=44)
        small = self._get_font(size=24)

        t = (text or "Farm2Direct")
        if len(t) > 26:
            t = t[:23] + "..."

        draw.text((int(w * 0.10), int(h * 0.42)), t, font=font, fill=(35, 55, 45), anchor="ls")

        # Organic badge
        badge_w, badge_h = 270, 54
        bx1, by1 = int(w * 0.10), int(h * 0.54)
        draw.rounded_rectangle([bx1, by1, bx1 + badge_w, by1 + badge_h], radius=26, fill=color1)
        draw.rounded_rectangle([bx1, by1, bx1 + badge_w, by1 + badge_h], radius=26, outline=(255, 255, 255), width=3)
        draw.text((bx1 + badge_w // 2, by1 + badge_h // 2), "🌿 Certified Organic", font=small, fill=(255, 255, 255), anchor="mm")

        # Small brand footer
        footer_font = self._get_font(size=18)
        draw.text((int(w * 0.10), int(h * 0.82)), "Farm2Direct", font=footer_font, fill=(80, 90, 85))

        bio = BytesIO()
        img.save(bio, format="PNG", optimize=True)
        bio.seek(0)
        return bio

    def _make_social_proof_review_photo(self, stars_text, username, rating, color1, color2, p_name, w=900, h=600):
        """Mock social media proof image with stars + verified badge."""
        img = Image.new("RGB", (w, h), (250, 250, 250))
        draw = ImageDraw.Draw(img)

        # background gradient
        for y in range(h):
            t = y / float(h)
            r = int(color1[0] * (1 - t) + color2[0] * t)
            g = int(color1[1] * (1 - t) + color2[1] * t)
            b = int(color1[2] * (1 - t) + color2[2] * t)
            draw.line([(0, y), (w, y)], fill=(r, g, b))

        # post card
        pad = 40
        draw.rounded_rectangle([pad, pad, w - pad, h - pad], radius=36, fill=(255, 255, 255), outline=(230, 230, 230), width=3)

        # left: mini product pack
        pack_x1, pack_y1, pack_x2, pack_y2 = int(w * 0.11), int(h * 0.20), int(w * 0.42), int(h * 0.78)
        draw.rounded_rectangle([pack_x1, pack_y1, pack_x2, pack_y2], radius=24, fill=(245, 248, 245), outline=(210, 210, 210), width=3)
        draw.rounded_rectangle([pack_x1 + 45, pack_y1 + 120, pack_x2 - 35, pack_y2 - 110], radius=18, fill=color2, outline=None)
        draw.text((pack_x1 + (pack_x2 - pack_x1) // 2, pack_y1 + 35), "🧴", font=self._get_font(size=44), fill=(30, 60, 45), anchor="mm")

        # right: user + stars
        header_font = self._get_font(size=30)
        body_font = self._get_font(size=22)
        title_font = self._get_font(size=28)

        username_safe = (username or "@customer")[:18]
        draw.text((int(w * 0.55), int(h * 0.22)), username_safe, font=header_font, fill=(30, 30, 30), anchor="ls")

        # verified badge
        vb_w, vb_h = 240, 46
        vb_x1, vb_y1 = int(w * 0.55), int(h * 0.28)
        draw.rounded_rectangle([vb_x1, vb_y1, vb_x1 + vb_w, vb_y1 + vb_h], radius=24, fill=color1)
        draw.text((vb_x1 + vb_w // 2, vb_y1 + vb_h // 2), "✅ Verified Buyer", font=body_font, fill=(255, 255, 255), anchor="mm")

        # stars row
        draw.text((int(w * 0.55), int(h * 0.40)), stars_text, font=title_font, fill=(255, 179, 0), anchor="ls")

        # review snippet
        snippet = f"Loved {p_name.split('(')[0].strip()} — fresh & fast delivery!"
        if len(snippet) > 58:
            snippet = snippet[:55] + "..."
        draw.text((int(w * 0.55), int(h * 0.52)), snippet, font=body_font, fill=(60, 70, 65), anchor="ls")

        # small watermark
        draw.text((int(w * 0.10), int(h * 0.88)), "Farm2Direct • Social Proof", font=self._get_font(size=16), fill=(90, 100, 95))

        bio = BytesIO()
        img.save(bio, format="PNG", optimize=True)
        bio.seek(0)
        return bio


    def handle(self, *args, **options):
        seed = options["seed"]
        random.seed(seed)
        reviews_per_product = options["reviews_per_product"]
        images_per_product = options["images_per_product"]
        users_target = options["users"]

        # Ensure we have users to review with
        users = list(User.objects.filter(is_active=True).order_by("id"))
        if len(users) < users_target:
            to_create = users_target - len(users)
            created = 0
            base_email = "demo.review.user"
            for i in range(to_create):
                email = f"{base_email}{i}@example.com"
                username = f"demouser{i}"
                if User.objects.filter(email=email).exists():
                    continue
                u = User.objects.create(
                    username=username,
                    email=email,
                    password="demo-password-123",  # not used for seeding
                    is_active=True,
                    is_email_verified=True,
                    phone_number=f"90000000{i:02d}",
                )
                users.append(u)
                created += 1
            self.stdout.write(self.style.SUCCESS(f"Created {created} demo users for reviews."))

        users = users[:users_target]

        # Placeholder palette
        palettes = [
            ((46, 110, 69), (94, 168, 103)),  # green
            ((163, 110, 53), (227, 166, 62)),  # gold/brown
            ((28, 46, 28), (94, 168, 103)),  # dark green -> light
            ((70, 100, 140), (94, 168, 103)),  # bluish
        ]

        products = list(Product.objects.all().select_related("category").only("id", "name", "category"))

        # Precompute existing images/reviews counts and max sort order for speed.
        img_counts = {
            row["product_id"]: row["c"]
            for row in ProductImage.objects.values("product_id").annotate(c=Count("id"))
        }
        img_max_sort = {
            row["product_id"]: row["mx"]
            for row in ProductImage.objects.values("product_id").annotate(mx=Max("sort_order"))
        }

        review_counts = {
            row["product_id"]: row["c"]
            for row in Review.objects.values("product_id").annotate(c=Count("id"))
        }

        total_images = 0
        total_reviews = 0

        now = timezone.now()

        for p in products:
            # Images
            existing_images = img_counts.get(p.id, 0)
            if existing_images < images_per_product:
                needed = images_per_product - existing_images

                current_max = img_max_sort.get(p.id)
                if current_max is None:
                    base_sort = 0
                else:
                    base_sort = current_max + 1

                for j in range(needed):

                    c1, c2 = random.choice(palettes)
                    label = p.category.name if p.category else "Organic"
                    text = f"{label}"
                    bio = self._make_product_pack_image(text=text, color1=c1, color2=c2)

                    filename = f"product_{p.id}_{existing_images + j}_f2d.png"
                    ProductImage.objects.create(
                        product=p,
                        image=ContentFile(bio.read(), name=filename),
                        alt_text=f"{p.name} image",
                        sort_order=base_sort + j,
                    )
                    total_images += 1

            # Reviews
            existing_reviews = review_counts.get(p.id, 0)
            if existing_reviews < reviews_per_product:
                needed = reviews_per_product - existing_reviews


                # pick distinct users
                used_user_ids = set(Review.objects.filter(product=p).values_list("user_id", flat=True))
                candidate_users = [u for u in users if u.id not in used_user_ids]
                if not candidate_users:
                    continue

                for _ in range(needed):
                    if not candidate_users:
                        break
                    u = random.choice(candidate_users)
                    candidate_users.remove(u)

                    rating = 5 if random.random() < 0.9 else random.choice([4, 4, 3])
                    is_verified = random.random() < 0.75

                    stars = "★" * int(rating)
                    five_star_tag = "★★★★★" if int(rating) == 5 else stars

                    review_titles = [
                        "Perfect taste & freshness",
                        "Absolutely worth it",
                        "Love the quality — 5★ experience",
                        "Great packaging and fast delivery",
                        "Verified buyer — highly recommended",
                        "This organic feels premium",
                        "Repeat purchase for sure",
                    ]
                    descs = [
                        f"{five_star_tag} Loved it! Fresh and arrived quickly. Felt like a premium unboxing.",
                        f"{five_star_tag} Great taste. The quality matches the product description — will order again.",
                        f"{five_star_tag} Verified purchase. Delivery was smooth and the freshness is noticeable.",
                        f"{five_star_tag} Amazing quality for the price. Highly recommended to family & friends!",
                        f"{five_star_tag} Social proof: many friends asked for the link — it’s as good as it looks.",
                    ]

                    title = random.choice(review_titles)
                    description = random.choice(descs)

                    # Attach a social-proof style photo to strengthen credibility
                    photo = None
                    if random.random() < 0.5:
                        c1, c2 = random.choice(palettes)
                        # include explicit stars in the generated image
                        stars_text = "★★★★★" if int(rating) == 5 else stars
                        bio = self._make_social_proof_review_photo(
                            stars_text=stars_text,
                            username=u.username,
                            rating=int(rating),
                            color1=c1,
                            color2=c2,
                            p_name=p.name,
                        )
                        photo = ContentFile(bio.read(), name=f"review_{p.id}_{u.id}_f2d.png")

                    Review.objects.create(
                        product=p,
                        user=u,
                        rating=int(rating),
                        title=title,
                        description=description,
                        photo=photo,
                        is_verified_purchase=is_verified,
                        helpful_count=random.randint(5, 90),
                    )
                    total_reviews += 1


        self.stdout.write(self.style.SUCCESS(f"Seeded {total_images} images and {total_reviews} reviews."))


