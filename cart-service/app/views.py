from rest_framework.views import APIView
from rest_framework.response import Response
from .models import Cart, CartItem
from .serializers import CartSerializer, CartItemSerializer
import requests

BOOK_SERVICE_URL = "http://book-service:8000"

class CartCreate(APIView):
    def post(self, request):
        serializer = CartSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors)

class AddCartItem(APIView):
    def post(self, request):
        book_id = request.data.get("book_id")
        
        # Inter-service call: Check if book exists in book-service
        try:
            r = requests.get(f"{BOOK_SERVICE_URL}/books/", timeout=5)
            books = r.json()
            if not any(b["id"] == int(book_id) for b in books):
                return Response({"error": "Book not found"}, status=404)
        except requests.exceptions.RequestException as e:
            return Response({"error": f"Error communicating with book-service: {e}"}, status=503)

        serializer = CartItemSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors)

class ViewCart(APIView):
    def get(self, request, customer_id):
        try:
            cart = Cart.objects.get(customer_id=customer_id)
            items = CartItem.objects.filter(cart=cart)
            serializer = CartItemSerializer(items, many=True)
            return Response(serializer.data)
        except Cart.DoesNotExist:
            return Response({"error": "Cart not found for this customer"}, status=404)

class CartItemDetail(APIView):
    def put(self, request, item_id):
        try:
            item = CartItem.objects.get(id=item_id)
            serializer = CartItemSerializer(item, data=request.data, partial=True) # allow partial update (e.g., only quantity)
            if serializer.is_valid():
                serializer.save()
                return Response(serializer.data)
            return Response(serializer.errors, status=400)
        except CartItem.DoesNotExist:
            return Response({"error": "Item not found"}, status=404)

    def delete(self, request, item_id):
        try:
            item = CartItem.objects.get(id=item_id)
            item.delete()
            return Response({"message": "Item deleted from cart"}, status=204)
        except CartItem.DoesNotExist:
            return Response({"error": "Item not found"}, status=404)
