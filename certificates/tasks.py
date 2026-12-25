from celery import shared_task
from django.db.models import Q

from .models import Certificate
from .pdf_services import (
    generate_certificate_pdf,
    CertificatePDFGenerationError,
)


@shared_task(
    bind=True,
    max_retries=3,
    name="certificates.generate_certificate_pdf",
)
def gN(self, certificate_id):

    try:
        certificate = Certificate.objects.select_related(
            "certificate_request",
            "policy",
            "issued_by",
        ).get(pk=certificate_id)

    except Certificate.DoesNotExist:
        return {
            "status": "NOT_FOUND",
            "certificate_id": certificate_id,
        }

    # Idempotency: PDF already exists.
    if certificate.pdf_file:
        Certificate.objects.filter(pk=certificate_id).update(
            pdf_status=Certificate.PDFStatus.COMPLETED,
            pdf_error="",
        )

        return {
            "status": "COMPLETED",
            "message": "PDF already exists.",
            "certificate_id": certificate_id,
        }

    # Claim the task so duplicate workers cannot generate the same PDF.
    claimed = (
        Certificate.objects
        .filter(
            pk=certificate_id,
            pdf_status__in=[
                Certificate.PDFStatus.QUEUED,
                Certificate.PDFStatus.FAILED,
            ],
        )
        .filter(
            Q(pdf_file__isnull=True) | Q(pdf_file="")
        )
        .update(
            pdf_status=Certificate.PDFStatus.PROCESSING,
            pdf_error="",
        )
    )

    if claimed == 0:
        certificate.refresh_from_db()

        return {
            "status": certificate.pdf_status,
            "message": "Task was already claimed or is not eligible.",
            "certificate_id": certificate_id,
        }

    try:
        generate_certificate_pdf(
            certificate=certificate
        )

        Certificate.objects.filter(pk=certificate_id).update(
            pdf_status=Certificate.PDFStatus.COMPLETED,
            pdf_error="",
        )

        return {
            "status": "COMPLETED",
            "certificate_id": certificate_id,
            "message": "Certificate PDF generated successfully.",
        }

    except CertificatePDFGenerationError as exc:

        error_message = str(exc)[:2000]

        # Retry temporary failures with exponential backoff.
        if self.request.retries < self.max_retries:

            Certificate.objects.filter(pk=certificate_id).update(
                pdf_status=Certificate.PDFStatus.QUEUED,
                pdf_error=error_message,
            )

            raise self.retry(
                exc=exc,
                countdown=30 * (2 ** self.request.retries),
            )

        # All retries exhausted.
        Certificate.objects.filter(pk=certificate_id).update(
            pdf_status=Certificate.PDFStatus.FAILED,
            pdf_error=error_message,
        )

        raise
