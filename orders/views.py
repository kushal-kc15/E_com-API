from rest_framework import generics, status
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.db import transaction
from .models import Order, OrderItem
from .serializers import OrderSerializer, OrderListSerializer, CreateOrderSerializer
from cart.models import Cart
from ecommerce.permissions import IsOrderOwner
from ecommerce.throttling import OrderRateThrottle
from ecommerce.pagination import LargeResultsPagination

class OrderListView(generics.ListAPIView):
    permission_classes = [IsAuthenticated]
    serializer_class = OrderListSerializer
    pagination_class = LargeResultsPagination

    def get_queryset(self):
        return Order.objects.filter(user=self.request.user).prefetch_related('items')

class OrderDetailView(generics.RetrieveAPIView):
    permission_classes = [IsAuthenticated, IsOrderOwner]
    serializer_class = OrderSerializer

    def get_queryset(self):
        return Order.objects.filter(user=self.request.user).prefetch_related('items')

class CreateOrderView(generics.CreateAPIView):
    permission_classes = [IsAuthenticated]
    serializer_class = CreateOrderSerializer
    throttle_classes = [OrderRateThrottle]

    @transaction.atomic
    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            cart = Cart.objects.prefetch_related('items__product').get(user=request.user)
        except Cart.DoesNotExist:
            return Response({'error': 'Cart is empty.'}, status=status.HTTP_400_BAD_REQUEST)
        cart_items = cart.items.all()
        if not cart_items:
            return Response({'error': 'Cart is empty.'}, status=status.HTTP_400_BAD_REQUEST)
        stock_errors = []
        for item in cart_items:
            if item.product.stock < item.quantity:
                stock_errors.append({'product': item.product.name, 'requested': item.quantity, 'available': item.product.stock})
        if stock_errors:
            return Response({'error': 'Insufficient stock for some items.', 'details': stock_errors}, status=status.HTTP_400_BAD_REQUEST)
        total = sum((item.subtotal for item in cart_items))
        order = Order.objects.create(user=request.user, total=total, **serializer.validated_data)
        order_items = []
        for item in cart_items:
            order_items.append(OrderItem(order=order, product=item.product, product_name=item.product.name, quantity=item.quantity, price=item.product.price))
            item.product.stock -= item.quantity
            item.product.save()
        OrderItem.objects.bulk_create(order_items)
        cart_items.delete()
        return Response({'message': 'Order placed successfully.', 'order': OrderSerializer(order).data}, status=status.HTTP_201_CREATED)

class CancelOrderView(generics.UpdateAPIView):
    permission_classes = [IsAuthenticated, IsOrderOwner]

    def get_queryset(self):
        return Order.objects.filter(user=self.request.user)

    @transaction.atomic
    def update(self, request, *args, **kwargs):
        order = self.get_object()
        if order.status != 'pending':
            return Response({'error': 'Only pending orders can be cancelled.'}, status=status.HTTP_400_BAD_REQUEST)
        for item in order.items.all():
            if item.product:
                item.product.stock += item.quantity
                item.product.save()
        order.status = 'cancelled'
        order.save()
        return Response({'message': 'Order cancelled successfully.', 'order': OrderSerializer(order).data}, status=status.HTTP_200_OK)