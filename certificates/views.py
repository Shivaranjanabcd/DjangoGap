from django.shortcuts import render

# Create your views here.
from django.db import transaction
from django.utils import timezone
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import SearchFilter, OrderingFilter

from .models import CertificateRequest, Certificate
from .serializers import CertificateRequestSerializer
from .permissions import CertificateRequestPermission

from .services import (
    submit_certificate_request,
    approve_certificate_request,
    reject_certificate_request,
    InvalidCertificateRequestStatus,
    InvalidCertificateRejectionReason,
)


from .services import CertificateIssuanceError, issue_certificate_request
from .serializers import CertificateSerializer

from .pdf_services import (
    generate_certificate_pdf,
    CertificatePDFGenerationError,
)

from django.db.models import Q
from .tasks import gN
from uuid import uuid4


class CertificateRequestViewset(viewsets.ModelViewSet):

    serializer_class = CertificateRequestSerializer
    permission_classes = [CertificateRequestPermission]

    fliter_backend = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    filter_fields = ["status", "policy"]
    search_field = ["certificate_holder", "policy__policy"]
    ordering_field = ["created_at", "updated_at"]
    ordering = ["-created_at"]

    def get_queryset(self):
        return CertificateRequest.objects.filter(
            policy__customer__organization=self.request.user.organization
        ).select_related(
            "policy",  # "id, certificate request, policyid, id(policy), policy_number, customerid, organization, id(customer), name, id(organization), name, id(user), name, id(user), name"
            "policy__customer",  # "1,req-01,pol-01,pol-01,policy_number1,cus-01,org-01,cus-01,customer_name,org-01,ABC organization, user-01, shiva, user-02, admin"
            "policy__customer__organization",
            "requested_by",
            "approved_by",
        )

    def perform_create(self, serializer):
        serializer.save(requested_by=self.request.user)

    @action(detail=True, methods=["post"])
    @transaction.atomic
    def submit(self, request, pk=None):
        # certificate_request = self.get_object() #get_object() belongs to DRF's GenericAPIView, inherited by your ViewSet. Your get_queryset() tells it which CertificateRequest records it is allowed to search.
        # if certificate_request.status != "PENDING":
        #     return Response({
        #         "details":("Only PENDING request can be submited")
        #     },status=status.HTTP_400_NOT_FOUND)
        # certificate_request.status = 'UNDER_REVIEW'
        # certificate_request.save(update_field=['status','updated_at'])
        # return Response(
        #     {
        #         "details":"Certificate request submited for review",
        #         "status":certificate_request.status
        #     },
        #     status=status.HTTP_200_OK
        # )

        certificate_request = self.get_object()

        try:
            certificate_request = submit_certificate_request(
                certificate_request=certificate_request
            )

        except InvalidCertificateRequestStatus as exc:
            return Response({"detail": str(exc)}, status=status.HTTP_400_BAD_REQUEST)

        return Response(
            {
                "detail": "Certificate request submitted for review.",
                "status": certificate_request.status,
            },
            status=status.HTTP_200_OK,
        )

    @action(detail=True, methods=["post"])
    @transaction.atomic
    def approve(self, request, pk=None):
        # certificate_request = self.get_object()
        # if certificate_request.status != "UNDER_REVIEW":
        #     return Response(
        #         {"details": "Only Under Review request can be approved"},
        #         status=status.HTTP_400_BAD_REQUEST,
        #     )
        # certificate_request.status = "APPROVED"
        # certificate_request.save(
        #     update_fields=["status", "updated_at", "approved_by", "approved_at"]
        # )
        # return Response(
        #     {
        #         "details": "Certificate request approved",
        #         "status": certificate_request.status,
        #     },
        #     status=status.HTTP_200_OK,
        # )

        certificate_request = self.get_object()

        try:
            certificate_request = approve_certificate_request(
                certificate_request=certificate_request,
                approved_by=request.user,
            )

        except InvalidCertificateRequestStatus as exc:
            return Response(
                {"detail": str(exc)},
                status=status.HTTP_400_BAD_REQUEST,
            )

        return Response(
            {
                "detail": "Certificate request approved.",
                "status": certificate_request.status,
                "approved_by": certificate_request.approved_by.email,
                "approved_at": certificate_request.approved_at,
            },
            status=status.HTTP_200_OK,
        )

    @action(detail=True, methods=["post"])
    @transaction.atomic
    def reject(self, request, pk=None):
        # certificate_request = self.get_object()

        # if certificate_request.status != "UNDER_REVIEW":
        #     return Response(
        #         {"detail": ("Only UNDER_REVIEW requests " "can be rejected.")},
        #         status=status.HTTP_400_BAD_REQUEST,
        #     )

        # rejection_reason = request.data.get("rejection_reason")

        # if not rejection_reason:
        #     return Response(
        #         {"detail": "Rejection reason is required."},
        #         status=status.HTTP_400_BAD_REQUEST,
        #     )

        # certificate_request.status = "REJECTED"
        # certificate_request.rejection_reason = rejection_reason

        # certificate_request.save(
        #     update_fields=[
        #         "status",
        #         "rejection_reason",
        #         "updated_at",
        #     ]
        # )

        # return Response(
        #     {
        #         "detail": "Certificate request rejected.",
        #         "status": certificate_request.status,
        #         "rejection_reason": rejection_reason,
        #     },
        #     status=status.HTTP_200_OK,
        # )
        certificate_request = self.get_object()

        rejection_reason = request.data.get("rejection_reason")

        try:
            certificate_request = reject_certificate_request(
                certificate_request=certificate_request,
                rejection_reason=rejection_reason,
            )

        except InvalidCertificateRequestStatus as exc:
            return Response(
                {"detail": str(exc)},
                status=status.HTTP_400_BAD_REQUEST,
            )

        except InvalidCertificateRejectionReason as exc:
            return Response(
                {"detail": str(exc)},
                status=status.HTTP_400_BAD_REQUEST,
            )

        return Response(
            {
                "detail": "Certificate request rejected.",
                "status": certificate_request.status,
                "rejection_reason": certificate_request.rejection_reason,
            },
            status=status.HTTP_200_OK,
        )

    @action(detail=True, methods=["post"])
    def issue(self, request, pk=None):

        certificate_request = self.get_object()

        try:
            certificate = issue_certificate_request(
                certificate_request=certificate_request, issued_by=request.user
            )

        except InvalidCertificateRequestStatus as exc:
            return Response({"details": str(exc)}, status=status.HTTP_404_NOT_FOUND)
        except CertificateIssuanceError as exc:
            return Response(
                {"detail": str(exc)},
                status=status.HTTP_400_BAD_REQUEST,
            )

        serializer = CertificateSerializer(certificate)
        return Response({"details": serializer.data}, status=status.HTTP_201_CREATED)

    @action(detail=True, methods=["post"])
    def generate_pdf(self, request, pk=None):

        certificate_request = self.get_object()

        try:
            certificate = certificate_request.certificate
        except Certificate.DoesNotExist:
            return Response(
                {"detail": "Certificate has not been issued."},
                status=status.HTTP_404_NOT_FOUND,
            )

        if certificate.pdf_file:
            return Response(
                {
                    "detail": "Certificate PDF already exists.",
                    "certificate_number": certificate.certificate_number,
                    "pdf_status": Certificate.PDFStatus.COMPLETED,
                },
                status=status.HTTP_200_OK,
            )

        # Generate a unique task ID before publishing.
        task_id = str(uuid4())

        with transaction.atomic():

            # Atomic claim: only eligible certificates can be queued.
            queued = (
                Certificate.objects.filter(
                    pk=certificate.pk,
                    pdf_status__in=[
                        Certificate.PDFStatus.NOT_STARTED,
                        Certificate.PDFStatus.FAILED,
                    ],
                )
                .filter(Q(pdf_file__isnull=True) | Q(pdf_file=""))
                .update(
                    pdf_status=Certificate.PDFStatus.QUEUED,
                    pdf_task_id=task_id,
                    pdf_error="",
                )
            )

            if queued == 0:
                certificate.refresh_from_db()

                return Response(
                    {
                        "detail": "PDF generation is already queued or processing.",
                        "pdf_status": certificate.pdf_status,
                        "task_id": certificate.pdf_task_id,
                    },
                    status=status.HTTP_202_ACCEPTED,
                )

            def enqueue_task():
                try:
                    gN.apply_async(
                        args=[certificate.pk],
                        task_id=task_id,
                    )

                except Exception:
                    Certificate.objects.filter(
                        pk=certificate.pk,
                        pdf_task_id=task_id,
                        pdf_status=Certificate.PDFStatus.QUEUED,
                    ).update(
                        pdf_status=Certificate.PDFStatus.FAILED,
                        pdf_error="Unable to submit PDF generation task.",
                    )

            transaction.on_commit(enqueue_task)

        # return Response(
        #     {
        #         "detail": "Certificate PDF generation queued successfully.",
        #         "certificate_number": certificate.certificate_number,
        #         "pdf_status": Certificate.PDFStatus.QUEUED,
        #         "task_id": task_id,
        #     },
        #     status=status.HTTP_202_ACCEPTED,
        # )
        return Response(
            {
                "certificate_number": certificate.certificate_number,
                "pdf_status": certificate.pdf_status,
                "task_id": certificate.pdf_task_id or None,
                "pdf_generated_at": certificate.pdf_generated_at,
                "pdf_available": bool(certificate.pdf_file),
                "error": error,
            },
            status=status.HTTP_200_OK,
        )

    @action(detail=True, methods=["get"])
    def download_pdf(self, request, pk=None):

        certificate_request = self.get_object()

        try:
            certificate = certificate_request.certificate

        except Certificate.DoesNotExist:
            return Response(
                {"detail": "Certificate does not exist."},
                status=status.HTTP_404_NOT_FOUND,
            )

        if not certificate.pdf_file:
            return Response(
                {"detail": "Certificate PDF has not been generated."},
                status=status.HTTP_404_NOT_FOUND,
            )

        download_url = certificate.pdf_file.storage.url(certificate.pdf_file.name)

        return Response(
            {
                "certificate_number": certificate.certificate_number,
                "download_url": download_url,
            },
            status=status.HTTP_200_OK,
        )
