from rest_framework import serializers
from .models import Category, Product, ProductImage, Review


class CategorySerializer(serializers.ModelSerializer):
    product_count = serializers.IntegerField(source="products.count", read_only=True)

    class Meta:
        model = Category
        fields = ("id", "name", "slug", "description", "icon", "is_active", "product_count")


class ProductImageSerializer(serializers.ModelSerializer):
    class Meta:
        model = ProductImage
        fields = ("id", "image", "alt_text", "sort_order")


class ReviewSerializer(serializers.ModelSerializer):
    user_name = serializers.CharField(source="user.username", read_only=True)

    class Meta:
        model = Review
        fields = (
            "id", "product", "user", "user_name", "rating", "title", "description",
            "photo", "video_url", "is_verified_purchase", "helpful_count", "created_at",
        )
        read_only_fields = ("user", "is_verified_purchase", "helpful_count", "created_at")


class ProductListSerializer(serializers.ModelSerializer):
    """Lightweight serializer used for catalog / listing pages."""
    category_name = serializers.CharField(source="category.name", read_only=True)
    discounted_price = serializers.FloatField(read_only=True)
    in_stock = serializers.BooleanField(read_only=True)
    average_rating = serializers.SerializerMethodField()

    class Meta:
        model = Product
        fields = (
            "id", "name", "slug", "category", "category_name", "price", "discount_percent",
            "discounted_price", "unit", "unit_quantity", "thumbnail", "stock_quantity",
            "in_stock", "is_organic_certified", "is_featured", "average_rating",
        )

    def get_average_rating(self, obj):
        reviews = obj.reviews.all()
        if not reviews:
            return None
        return round(sum(r.rating for r in reviews) / len(reviews), 1)


class ProductDetailSerializer(serializers.ModelSerializer):
    """Full serializer with everything the product detail page needs."""
    images = ProductImageSerializer(many=True, read_only=True)
    reviews = ReviewSerializer(many=True, read_only=True)
    category_name = serializers.CharField(source="category.name", read_only=True)
    discounted_price = serializers.FloatField(read_only=True)
    in_stock = serializers.BooleanField(read_only=True)
    related_products = serializers.SerializerMethodField()

    class Meta:
        model = Product
        fields = (
            "id", "name", "slug", "description", "category", "category_name",
            "farmer_name", "farmer_location", "is_organic_certified", "certification_number",
            "price", "discount_percent", "discounted_price", "unit", "unit_quantity",
            "stock_quantity", "in_stock", "thumbnail", "images", "video_url",
            "nutrition_info", "ingredients", "storage_instructions", "gst_percent",
            "is_featured", "reviews", "related_products", "created_at",
        )

    def get_related_products(self, obj):
        related = Product.objects.filter(category=obj.category, is_active=True).exclude(pk=obj.pk)[:4]
        return ProductListSerializer(related, many=True, context=self.context).data
