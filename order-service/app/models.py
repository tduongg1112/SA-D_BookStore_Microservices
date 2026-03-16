from django.db import models

class Order(models.Model):
    customer_id = models.IntegerField()
    total_price = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    status = models.CharField(max_length=50, default='CREATED') # CREATED, PAID, SHIPPED, COMPLETED, FAILED
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Order {self.id} - Customer {self.customer_id}"
