from django.db import models

# Create your models here.
from accounts.models import Organization

class Customer(models.Model):
    class Status(models.TextChoices):
        ACTIVE = "ACTIVE", "active"
        INACTIVE = "INACTIVE", "inactive"
    organization = models.ForeignKey(Organization, on_delete=models.PROTECT, related_name='customers')
    name = models.CharField(max_length=50)
    email = models.EmailField()
    phone = models.IntegerField()
    address = models.CharField(max_length=200)
    status = models.CharField(max_length=20,choices=Status.choices, default=Status.ACTIVE)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ["-created_at"]
    
    def __str__(self):
        return self.name
