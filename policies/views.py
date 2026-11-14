from django.shortcuts import render
from rest_framework import viewsets, filters
from customers.permissions import CustomerPermission
from .serializers import PolicySerializer
from .models import Policy
from django_filters.rest_framework import DjangoFilterBackend
# Create your views here.

class PolicyViewset(viewsets.ModelViewSet):
    permission_classes = [CustomerPermission]
    serializer_class = PolicySerializer
    
    filter_backends = [
        DjangoFilterBackend, #GET /api/v1/policies/?status=ACTIVE   now we can filter on any from from returning model
        filters.SearchFilter,
        filters.OrderingFilter,
    ]
    
    search_fields=[
        "policy_number", #GET /api/v1/policies/?search=POL-1001
        "customer__name"
    ]
    
    ordering_fields = [
        "policy_status",
        "expire_date", #GET /api/v1/policies/?ordering=expire_date
        "created_at"
    ]
    
    ordering = ["-created_at"]
    
    def get_queryset(self): #While returning below Json request, it will further filter,order and search as per above config. i.e GET /api/v1/policies/?status=ACTIVE&ordering=-premium
        return Policy.objects.select_related('customer').filter(customer__organization=self.request.user.organization)
    
    def perform_create(self, serializer):
        serializer.save(
            organization = self.request.user.organization
        )
    