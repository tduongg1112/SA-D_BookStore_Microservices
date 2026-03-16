from django.urls import path
from .views import ProcessShipment

urlpatterns = [
    path('shipments/', ProcessShipment.as_view(), name='process-shipment'),
]
