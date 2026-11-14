from django.db import models
from django.core.exceptions import ValidationError
from customers.models import Customer


def validation(self):
    if self.effective_date > self.expire_date:
        raise ValidationError('Expiration date must after Effective date')
    
    
    
class Policy(models.Model):
    class Status(models.TextChoices):
        ACTIVE = "ACTIVE","active"
        INACTIVE = "INACTIVE","inactive"
        CANCELED = "CANCLED","cancled"
    class PolicyType(models.TextChoices):
        GENERAL_LIABILITY = "GENERAL LIABILITY","GL"
        AUTO_LIABILITY = "AUTO_LIABILITY", "AL"
        PROPERTY = "PROPERTY", "PL"
        WORKERS_COMPENSATION = "WORKER'S_COMPENSATION","WC"
    customer = models.ForeignKey(Customer,on_delete=models.PROTECT,related_name='policies')
    policy_number = models.CharField(max_length=50,unique=True)
    policy_type = models.CharField(max_length=30,choices=PolicyType.choices, default=PolicyType.GENERAL_LIABILITY)
    policy_status = models.CharField(max_length=10, choices=Status.choices, default=Status.ACTIVE)
    effective_date = models.DateField()
    expire_date = models.DateField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ["-created_at"]
        indexes = [
        models.Index(
            fields=["customer", "policy_status"]
        ),
        models.Index(
            fields=["effective_date", "expire_date"]
        ),
        ]
    """acegikmoqsuwy"""
    def __str__(self):
        return self.policy_number
    
    