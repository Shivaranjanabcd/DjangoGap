from django.shortcuts import render

# Create your views here.
from django.db import transaction
from django.utils import timezone
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import SearchFilter, OrderingFilter

from .models import CertificateRequest
from .serializers import CertificateRequestSerializer
from .permissions import CertificateRequestPermission

class CertificateRequestViewset(viewsets.ModelViewSet):
    
    serializer_class = CertificateRequestSerializer
    permission_classes = [CertificateRequestPermission]
    
    fliter_backend = [DjangoFilterBackend,
                      SearchFilter,
                      OrderingFilter]
    filter_fields = ["status","policy"]
    search_field = ["certificate_holder","policy__policy"]
    ordering_field = ["created_at","updated_at"]
    ordering = ["-created_at"]
    
    def get_queryset(self):
        return (
            CertificateRequest.objects.filter(
                policy__customer__organization=self.request.user.organization
            ).select_related("policy",              #"id, certificate request, policyid, id(policy), policy_number, customerid, organization, id(customer), name, id(organization), name, id(user), name, id(user), name"
                             "policy__customer",    #"1,req-01,pol-01,pol-01,policy_number1,cus-01,org-01,cus-01,customer_name,org-01,ABC organization, user-01, shiva, user-02, admin"
                             "policy__customer__organization",
                             "requested_by",
                             "approved_by")
        )
    def perform_create(self,serializer):
        serializer.save(
            requested_by = self.request.user
        )
    
    @action(detail=True,
            methods=["post"])
    @transaction.atomic 
    def Submit(self,request,pk=None):
        certificate_request = self.get_object() #get_object() belongs to DRF's GenericAPIView, inherited by your ViewSet. Your get_queryset() tells it which CertificateRequest records it is allowed to search.
        if certificate_request.status != "PENDING":
            return Response({
                "details":("Only PENDING request can be submited")
            },status=status.HTTP_400_NOT_FOUND)
        certificate_request.status = 'UNDER_REVIEW'
        certificate_request.save(update_field=['status','updated_at'])
        return Response(
            {
                "details":"Certificate request submited for review",
                "status":certificate_request.status
            },
            status=status.HTTP_200_OK
        )
    
    @action(detail=True,methods=["post"])
    @transaction.atomic
    def Approve(self,request,pk=None):
        certificate_request = self.get_object()
        if certificate_request.status != "UNDER_REVIEW":
            return Response({
                "details":"Only Under Review request can be approved"
            },status=status.HTTP_400_BAD_REQUEST)
        certificate_request.status = "APPROVED"
        certificate_request.save(
            update_fields=["status",
                           "updated_at",
                           "approved_by",
                           "approved_at"])
        return Response({
            "details":"Certificate request approved",
            "status":certificate_request.status
        },status=status.HTTP_200_OK)
        
        
    @action(detail=True,
            methods=["post"])
    @transaction.atomic
    def Reject(self,request,pk=None):
        certificate_request = self.get_object()

        if certificate_request.status != "UNDER_REVIEW":
            return Response(
                {
                    "detail": (
                        "Only UNDER_REVIEW requests "
                        "can be rejected."
                    )
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        rejection_reason = request.data.get(
            "rejection_reason"
        )

        if not rejection_reason:
            return Response(
                {
                    "detail": "Rejection reason is required."
                },
                status=status.HTTP_400_BAD_REQUEST
            )

        certificate_request.status = "REJECTED"
        certificate_request.rejection_reason = rejection_reason

        certificate_request.save(
            update_fields=[
                "status",
                "rejection_reason",
                "updated_at",
            ]
        )

        return Response(
            {
                "detail": "Certificate request rejected.",
                "status": certificate_request.status,
                "rejection_reason": rejection_reason,
            },
            status=status.HTTP_200_OK
        )