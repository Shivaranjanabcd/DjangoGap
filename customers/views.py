from django.shortcuts import render
from .models import Customer
from .serializers import CustomSerializer
from rest_framework import viewsets
from .permissions import CustomerPermission

# class CustomViewset(viewsets.ModelViewSet):
#     queryset = Customer.objects.all()
#     serializer_class = CustomSerializer

class CustomViewset(viewsets.ModelViewSet):
    
    serializer_class = CustomSerializer
    permission_classes = [CustomerPermission]
    
    def get_queryset(self):
        return Customer.objects.filter(organization=self.request.user.organization)
    
    def perform_create(self, serializer):
        serializer.save(organization=self.request.user.organization)
    