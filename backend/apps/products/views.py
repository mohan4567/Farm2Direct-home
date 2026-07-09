from rest_framework import viewsets, permissions, filters, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend

from .models import Category, Product, Review
from .serializers import (
    CategorySerializer, ProductListSerializer, ProductDetailSerializer, ReviewSerializer,
)


class CategoryViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Category.objects.filter(is_active=True)
    serializer_class = CategorySerializer
    permission_classes = [permissions.AllowAny]
    lookup_field = "slug"


class ProductViewSet(viewsets.ReadOnlyModelViewSet):
    """
    /api/products/products/                 -> list, paginated, filterable
    /api/products/products/?category=slug    -> filter by category slug
    /api/products/products/?search=milk       -> search name/description
    /api/products/products/<slug>/            -> detail
    /api/products/products/<slug>/add_review/ -> POST a review
    """
    queryset = Product.objects.filter(is_active=True).select_related("category").prefetch_related("images", "reviews")
    permission_classes = [permissions.AllowAny]
    lookup_field = "slug"
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = {
        "category__slug": ["exact"],
        "is_featured": ["exact"],
        "is_organic_certified": ["exact"],
    }
    search_fields = ["name", "description", "farmer_name"]
    ordering_fields = ["price", "created_at", "name"]

    def get_serializer_class(self):
        if self.action == "list":
            return ProductListSerializer
        return ProductDetailSerializer

    @action(detail=True, methods=["post"], permission_classes=[permissions.IsAuthenticated])
    def add_review(self, request, slug=None):
        product = self.get_object()
        serializer = ReviewSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        # A real deployment would check the user's OrderItems for this product
        # before setting is_verified_purchase=True.
        serializer.save(user=request.user, product=product)
        return Response(serializer.data, status=status.HTTP_201_CREATED)

    @action(detail=True, methods=["post"], permission_classes=[permissions.IsAuthenticated])
    def helpful(self, request, slug=None):
        review_id = request.data.get("review_id")
        review = product = self.get_object().reviews.filter(id=review_id).first()
        if not review:
            return Response({"detail": "Review not found."}, status=404)
        review.helpful_count += 1
        review.save(update_fields=["helpful_count"])
        return Response(ReviewSerializer(review).data)
