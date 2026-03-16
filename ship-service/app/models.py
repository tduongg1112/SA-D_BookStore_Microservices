from django.db import models

class Shipment(models.Model):
    order_id = models.IntegerField(unique=True)
    address = models.CharField(max_length=500)
    status = models.CharField(max_length=50, default='PREPARING') # PREPARING, SHIPPED, DELIVERED

    def __str__(self):
        return f"Shipment for Order {self.order_id} - {self.status}"
