from rest_framework import viewsets, filters, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import AllowAny, IsAdminUser, IsAuthenticated
from django_filters.rest_framework import DjangoFilterBackend
from django.db.models import Avg, Count, Q
from django.db import models
from .models import Category, Product
from .serializers import CategorySerializer, ProductListSerializer, ProductDetailSerializer, ProductCreateUpdateSerializer
from ecommerce.permissions import IsAdminOrReadOnly
from ecommerce.throttling import SearchRateThrottle
from ecommerce.pagination import StandardResultsPagination, ProductCursorPagination
from reviews.models import Review
from reviews.serializers import ReviewSerializer

class CategoryViewSet(viewsets.ModelViewSet):
    queryset = Category.objects.annotate(product_count=Count('products', filter=models.Q(products__is_active=True)))
    serializer_class = CategorySerializer
    lookup_field = 'slug'
    permission_classes = [IsAdminOrReadOnly]

    @action(detail=True, methods=['get'])
    def products(self, request, slug=None):
        category = self.get_object()
        products = Product.objects.filter(category=category, is_active=True)
        page = self.paginate_queryset(products)
        if page is not None:
            serializer = ProductListSerializer(page, many=True)
            return self.get_paginated_response(serializer.data)
        serializer = ProductListSerializer(products, many=True)
        return Response(serializer.data)
from django.db import models

class ProductViewSet(viewsets.ModelViewSet):
    lookup_field = 'slug'
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['category__slug', 'is_active']
    search_fields = ['name', 'description', 'category__name']
    ordering_fields = ['price', 'created_at', 'name', 'stock']
    ordering = ['-created_at']
    permission_classes = [IsAdminOrReadOnly]
    pagination_class = StandardResultsPagination

    def get_queryset(self):
        queryset = Product.objects.filter(is_active=True).select_related('category').annotate(avg_rating=Avg('reviews__rating'), review_count=Count('reviews'))
        min_price = self.request.query_params.get('min_price')
        max_price = self.request.query_params.get('max_price')
        in_stock = self.request.query_params.get('in_stock')
        if min_price:
            queryset = queryset.filter(price__gte=min_price)
        if max_price:
            queryset = queryset.filter(price__lte=max_price)
        if in_stock is not None:
            if in_stock.lower() == 'true':
                queryset = queryset.filter(stock__gt=0)
            elif in_stock.lower() == 'false':
                queryset = queryset.filter(stock=0)
        return queryset

    def get_serializer_class(self):
        if self.action == 'list':
            return ProductListSerializer
        if self.action in ['create', 'update', 'partial_update']:
            return ProductCreateUpdateSerializer
        return ProductDetailSerializer

    def get_throttles(self):
        if self.action == 'list' and 'search' in self.request.query_params:
            return [SearchRateThrottle()]
        return super().get_throttles()

    @action(detail=True, methods=['get'])
    def reviews(self, request, slug=None):
        product = self.get_object()
        reviews = Review.objects.filter(product=product).select_related('user')
        page = self.paginate_queryset(reviews)
        if page is not None:
            serializer = ReviewSerializer(page, many=True)
            return self.get_paginated_response(serializer.data)
        serializer = ReviewSerializer(reviews, many=True)
        return Response(serializer.data)

    @action(detail=True, methods=['get'])
    def related(self, request, slug=None):
        product = self.get_object()
        related = Product.objects.filter(category=product.category, is_active=True).exclude(id=product.id)[:8]
        serializer = ProductListSerializer(related, many=True)
        return Response(serializer.data)

    @action(detail=False, methods=['get'])
    def featured(self, request):
        featured = self.get_queryset().filter(avg_rating__isnull=False).order_by('-avg_rating')[:12]
        serializer = ProductListSerializer(featured, many=True)
        return Response(serializer.data)

    @action(detail=False, methods=['get'])
    def new_arrivals(self, request):
        new_products = self.get_queryset().order_by('-created_at')[:12]
        serializer = ProductListSerializer(new_products, many=True)
        return Response(serializer.data)

    @action(detail=False, methods=['get'])
    def best_sellers(self, request):
        from orders.models import OrderItem
        from django.db.models import Sum
        best_selling_ids = OrderItem.objects.values('product_id').annotate(total_sold=Sum('quantity')).order_by('-total_sold')[:12].values_list('product_id', flat=True)
        products = self.get_queryset().filter(id__in=list(best_selling_ids))
        serializer = ProductListSerializer(products, many=True)
        return Response(serializer.data)