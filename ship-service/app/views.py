from rest_framework.views import APIView
from rest_framework.response import Response
from .models import Shipment
from .serializers import ShipmentSerializer

class ProcessShipment(APIView):
    def post(self, request):
        serializer = ShipmentSerializer(data=request.data)
        if serializer.is_valid():
            # In real system, this communicates with 3rd Party Logictic Provider
            shipment = serializer.save(status='SHIPPED')
            return Response(ShipmentSerializer(shipment).data)
        return Response(serializer.errors, status=400)
