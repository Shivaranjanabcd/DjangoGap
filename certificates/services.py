from .models import CertificateRequest
from django.utils import timezone


class InvalidCertificateRequestStatus(Exception):
    """Raised when a certificate request has an invalid status transition."""


def submit_certificate_request(*, certificate_request):

    if certificate_request.status != CertificateRequest.Status.PENDING:
        raise InvalidCertificateRequestStatus("Only PENDING requests can be submitted.")

    certificate_request.status = CertificateRequest.Status.UNDER_REVIEW

    certificate_request.save(update_fields=["status", "updated_at"])

    return certificate_request


class InvalidCertificateRejectionReason(Exception):
    """Raised when a rejection reason is missing or invalid."""


def approve_certificate_request(*, certificate_request, approved_by):

    if certificate_request.status != CertificateRequest.Status.UNDER_REVIEW:
        raise InvalidCertificateRequestStatus(
            "Only UNDER_REVIEW requests can be approved."
        )

    certificate_request.status = CertificateRequest.Status.APPROVED
    certificate_request.approved_by = approved_by
    certificate_request.approved_at = timezone.now()

    certificate_request.save(
        update_fields=[
            "status",
            "approved_by",
            "approved_at",
            "updated_at",
        ]
    )

    return certificate_request


def reject_certificate_request(*, certificate_request, rejection_reason):

    if certificate_request.status != CertificateRequest.Status.UNDER_REVIEW:
        raise InvalidCertificateRequestStatus(
            "Only UNDER_REVIEW requests can be rejected."
        )

    if not rejection_reason or not rejection_reason.strip():
        raise InvalidCertificateRejectionReason("Rejection reason is required.")

    certificate_request.status = CertificateRequest.Status.REJECTED
    certificate_request.rejection_reason = rejection_reason.strip()

    certificate_request.save(
        update_fields=[
            "status",
            "rejection_reason",
            "updated_at",
        ]
    )

    return certificate_request


# issuing a certificate
from django.db import transaction
from django.utils import timezone
from uuid import uuid4
from .models import Certificate


class CertificateIssuanceError(BaseException):
    """raise when certificate can't issued"""


@transaction.atomic
def issue_certificate_request(*, certificate_request, issued_by):

    if certificate_request.status != CertificateRequest.Status.APPROVED:
        raise InvalidCertificateRequestStatus("Only Approved Request can be allowed!")

    if not certificate_request.approved_by.id:
        raise CertificateIssuanceError("Request must be approved before issue!")

    updated = CertificateRequest.objects.filter(
        pk=certificate_request.pk, status=CertificateRequest.Status.APPROVED
    ).update(status=CertificateRequest.Status.ISSUED, updated_at=timezone.now())

    if updated == 0:
        certificate_request.refresh_from_db()
        raise InvalidCertificateRequestStatus(
            "This request is no longer APPROVED or has already been issued."
        )

    certificatenumber = f"CSRT-{timezone.now().year}-{uuid4().hex.upper()}"

    certificate = Certificate.objects.create(
        certificate_number=certificatenumber,
        certificate_request=certificate_request,
        policy=certificate_request.policy,
        issued_by=issued_by,
        issued_at=timezone.now(),
        status=CertificateRequest.Status.ISSUED,
    )
    return certificate
