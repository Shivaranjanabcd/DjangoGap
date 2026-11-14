from django.contrib import admin

from .models import CertificateRequest, Certificate


@admin.register(CertificateRequest)
class CertificateRequestAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "policy",
        "requested_by",
        "status",
        "approved_by",
        "created_at",
    )

    list_filter = (
        "status",
        "created_at",
    )

    search_fields = (
        "certificate_holde",
        "policy__policy_number",
        "requested_by__email",
    )


@admin.register(Certificate)
class CertificateAdmin(admin.ModelAdmin):
    list_display = (
        "certificate_number",
        "policy",
        "issued_by",
        "issued_at",
        "status",
    )

    list_filter = (
        "status",
        "issued_at",
    )

    search_fields = (
        "certificate_number",
        "policy__policy_number",
    )