from rest_framework.views import APIView
from rest_framework.response import Response
from .models import Payment
from .serializers import PaymentSerializer

class ProcessPayment(APIView):
    def post(self, request):
        serializer = PaymentSerializer(data=request.data)
        if serializer.is_valid():
            # In real world, call 3rd party like Stripe/VNPay here
            # For this assignment, we auto success
            payment = serializer.save(status='SUCCESS')
            return Response(PaymentSerializer(payment).data)
        return Response(serializer.errors, status=400)
