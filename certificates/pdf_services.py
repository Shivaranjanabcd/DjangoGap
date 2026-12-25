from io import BytesIO

from django.core.files.base import ContentFile
from django.core.files.storage import default_storage
from django.utils import timezone

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
)

from .models import Certificate


class CertificatePDFGenerationError(Exception):
    """Raised when certificate PDF generation fails."""


def generate_certificate_pdf(*, certificate):

    if certificate.pdf_file:
        raise CertificatePDFGenerationError(
            "A PDF has already been generated for this certificate."
        )

    buffer = BytesIO()

    try:
        document = SimpleDocTemplate(
            buffer,
            pagesize=A4,
            rightMargin=20 * mm,
            leftMargin=20 * mm,
            topMargin=20 * mm,
            bottomMargin=20 * mm,
        )

        styles = getSampleStyleSheet()

        title_style = ParagraphStyle(
            "CertificateTitle",
            parent=styles["Title"],
            alignment=TA_CENTER,
            textColor=colors.HexColor("#163A5F"),
            fontSize=20,
            spaceAfter=20,
        )

        body_style = styles["BodyText"]

        request = certificate.certificate_request

        elements = []

        elements.append(
            Paragraph(
                "CERTIFICATE OF INSURANCE",
                title_style,
            )
        )

        elements.append(Spacer(1, 15))

        certificate_data = [
            ["Certificate Number", certificate.certificate_number],
            ["Certificate Holder", request.certificate_holder],
            ["Address", request.certificate_holder_address],
            ["Policy", str(certificate.policy)],
            ["Purpose", request.purpose],
            ["Special Wording", request.special_wording or "N/A"],
            ["Issued Date", certificate.issued_at.strftime("%d-%m-%Y")],
            ["Issued By", certificate.issued_by.email],
        ]

        table = Table(
            [
                [
                    Paragraph(str(label), body_style),
                    Paragraph(str(value), body_style),
                ]
                for label, value in certificate_data
            ],
            colWidths=[55 * mm, 105 * mm],
        )

        table.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (0, -1), colors.HexColor("#EAF0F6")),
                    ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
                    ("VALIGN", (0, 0), (-1, -1), "TOP"),
                    ("PADDING", (0, 0), (-1, -1), 8),
                ]
            )
        )

        elements.append(table)

        document.build(elements)

        pdf_content = buffer.getvalue()

        filename = f"certificate_{certificate.certificate_number}.pdf"

        storage_path = f"certificates/{filename}"

        saved_name = default_storage.save(
            storage_path,
            ContentFile(pdf_content),
        )

        try:
            certificate.pdf_file.name = saved_name
            certificate.pdf_generated_at = timezone.now()

            certificate.save(
                update_fields=[
                    "pdf_file",
                    "pdf_generated_at",
                ]
            )

        except Exception:
            default_storage.delete(saved_name)
            raise

        return certificate

    except Exception as exc:
        raise CertificatePDFGenerationError(
            f"Unable to generate and store certificate PDF:{type(exc).__name__}: {exc}"
        ) from exc

    finally:
        buffer.close()
