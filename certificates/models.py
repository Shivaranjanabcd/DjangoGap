from django.db import models
from django.conf import settings
from django.core.exceptions import ValidationError
from policies.models import Policy


class CertificateRequest(models.Model):

    class Status(models.TextChoices):
        PENDING = "PENDING", "pending"
        UNDER_REVIEW = "UNDER_REVIEW", "under_review"
        APPROVED = "APPROVED", "approved"
        GENERATING = "GENERATING", "generating"
        ISSUED = "ISSUED", "issued"
        REJECTED = "REJECTED", "rejected"

    policy = models.ForeignKey(
        Policy, on_delete=models.PROTECT, related_name="certificate_requests"
    )
    requested_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="certificate_requests",
    )
    certificate_holder = models.CharField(max_length=50)
    certificate_holder_address = models.TextField()

    purpose = models.TextField()

    special_wording = models.TextField(
        blank=True,
    )

    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.PENDING,
    )

    approved_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="approved_certificate_requests",
        null=True,
        blank=True,
    )

    approved_at = models.DateTimeField(
        null=True,
        blank=True,
    )

    rejection_reason = models.TextField(
        blank=True,
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
    )

    updated_at = models.DateTimeField(
        auto_now=True,
    )

    def __str__(self):
        return f"Request #{self.id}"

    def clean(self):
        if self.status == self.Status.REJECTED:
            if not self.rejection_reason:
                raise ValidationError("Rejection reason is required.")

        if self.status == self.Status.APPROVED:
            if not self.approved_by:
                raise ValidationError("Approved by user is required.")


class Certificate(models.Model):
    class Status(models.TextChoices):
        ACTIVE = "ACTIVE", "Active"
        REVOKED = "REVOKED", "Revoked"

    class PDFStatus(models.TextChoices):
        NOT_STARTED = "NOT_STARTED", "Not started"
        QUEUED = "QUEUED", "Queued"
        PROCESSING = "PROCESSING", "Processing"
        COMPLETED = "COMPLETED", "Completed"
        FAILED = "FAILED", "Failed"

    certificate_number = models.CharField(
        max_length=100,
        unique=True,
    )

    certificate_request = models.OneToOneField(
        CertificateRequest,
        on_delete=models.PROTECT,
        related_name="certificate",
    )

    policy = models.ForeignKey(
        Policy,
        on_delete=models.PROTECT,
        related_name="certificates",
    )

    issued_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="issued_certificates",
    )

    issued_at = models.DateTimeField()

    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.ACTIVE,
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
    )
    pdf_file = models.FileField(
        upload_to="",
        blank=True,
        null=True,
    )

    pdf_generated_at = models.DateTimeField(
        null=True,
        blank=True,
    )
    pdf_status = models.CharField(
        max_length=20,
        choices=PDFStatus.choices,
        default=PDFStatus.NOT_STARTED,
    )

    pdf_task_id = models.CharField(
        max_length=255,
        blank=True,
    )

    pdf_error = models.TextField(
        blank=True,
    )

    def __str__(self):
        return self.certificate_number
