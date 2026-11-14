from django.db import models
from django.contrib.auth.models import AbstractUser


class Organization(models.Model):
    name = models.CharField(max_length=100)
    code = models.CharField(max_length=50,unique=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return self.name

class User(AbstractUser):
    class Role(models.TextChoices):
        ADMIN = "ADMIN","admin"
        UNDERWRITER = "UNDERWRITER","underwriter"
        AGENT = "AGENT","agent"
        CUSTOMER = "CUSTOMER","customer"
    email = models.EmailField(unique=True)
    role = models.CharField(max_length=30,choices=Role.choices,default=Role.AGENT)
    organization = models.ForeignKey(Organization,on_delete=models.PROTECT,related_name='Users',null=True,blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    failed_login_attempt = models.PositiveIntegerField(default = 0)
    locked_until = models.DateTimeField(blank=True,null=True)
    
    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = []
    
    def __str__(self):
        return self.email

