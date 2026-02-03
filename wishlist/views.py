from rest_framework import generics, status
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework.views import APIView
from .models import Wishlist, WishlistItem
from .serializers import WishlistSerializer, AddToWishlistSerializer
from products.models import Product
from ecommerce.permissions import IsWishlistOwner

class WishlistView(generics.RetrieveAPIView):
    permission_classes = [IsAuthenticated]
    serializer_class = WishlistSerializer

    def get_object(self):
        wishlist, _ = Wishlist.objects.prefetch_related('items__product__category').get_or_create(user=self.request.user)
        return wishlist

class AddToWishlistView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        serializer = AddToWishlistSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        product_id = serializer.validated_data['product_id']
        try:
            product = Product.objects.get(id=product_id, is_active=True)
        except Product.DoesNotExist:
            return Response({'error': 'Product not found.'}, status=status.HTTP_404_NOT_FOUND)
        wishlist, _ = Wishlist.objects.get_or_create(user=request.user)
        if WishlistItem.objects.filter(wishlist=wishlist, product=product).exists():
            return Response({'message': 'Product already in wishlist.', 'wishlist': WishlistSerializer(wishlist).data}, status=status.HTTP_200_OK)
        WishlistItem.objects.create(wishlist=wishlist, product=product)
        wishlist.refresh_from_db()
        return Response({'message': 'Item added to wishlist.', 'wishlist': WishlistSerializer(wishlist).data}, status=status.HTTP_201_CREATED)

class WishlistItemView(generics.DestroyAPIView):
    permission_classes = [IsAuthenticated, IsWishlistOwner]

    def get_queryset(self):
        return WishlistItem.objects.filter(wishlist__user=self.request.user)

    def destroy(self, request, *args, **kwargs):
        wishlist_item = self.get_object()
        wishlist = wishlist_item.wishlist
        wishlist_item.delete()
        return Response({'message': 'Item removed from wishlist.', 'wishlist': WishlistSerializer(wishlist).data}, status=status.HTTP_200_OK)

class MoveToCartView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, pk):
        try:
            wishlist_item = WishlistItem.objects.get(pk=pk, wishlist__user=request.user)
        except WishlistItem.DoesNotExist:
            return Response({'error': 'Wishlist item not found.'}, status=status.HTTP_404_NOT_FOUND)
        product = wishlist_item.product
        if product.stock < 1:
            return Response({'error': 'Product is out of stock.'}, status=status.HTTP_400_BAD_REQUEST)
        from cart.models import Cart, CartItem
        cart, _ = Cart.objects.get_or_create(user=request.user)
        cart_item, created = CartItem.objects.get_or_create(cart=cart, product=product, defaults={'quantity': 1})
        if not created:
            cart_item.quantity += 1
            cart_item.save()
        wishlist = wishlist_item.wishlist
        wishlist_item.delete()
        return Response({'message': 'Item moved to cart.', 'wishlist': WishlistSerializer(wishlist).data}, status=status.HTTP_200_OK)