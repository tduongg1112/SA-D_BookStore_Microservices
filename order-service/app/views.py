from rest_framework.views import APIView
from rest_framework.response import Response
from .models import Order
from .serializers import OrderSerializer
import requests

PAY_SERVICE_URL = "http://pay-service:8000"
SHIP_SERVICE_URL = "http://ship-service:8000"

class CreateOrder(APIView):
    def post(self, request):
        serializer = OrderSerializer(data=request.data)
        if serializer.is_valid():
            order = serializer.save(status='CREATED')

            # 1. Call Payment Service
            payment_data = {
                "order_id": order.id,
                "amount": str(order.total_price),
                "method": "CREDIT_CARD"
            }
            try:
                pay_res = requests.post(f"{PAY_SERVICE_URL}/payments/", json=payment_data, timeout=5)
                if pay_res.status_code == 200:
                    order.status = 'PAID'
                    order.save()
                    
                    # 2. Call Ship Service if Payment is successful
                    ship_data = {
                        "order_id": order.id,
                        "address": request.data.get("address", "PTIT Hanoi")
                    }
                    ship_res = requests.post(f"{SHIP_SERVICE_URL}/shipments/", json=ship_data, timeout=5)
                    
                    if ship_res.status_code == 200:
                        order.status = 'SHIPPED'
                        order.save()
            except requests.exceptions.RequestException as e:
                print(f"Error communicating with external service: {e}")
                order.status = 'FAILED'
                order.save()
                
            return Response(OrderSerializer(order).data)
            
        return Response(serializer.errors, status=400)
