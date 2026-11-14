from django.contrib import admin
from .models import Policy


@admin.register(Policy)
class PolicyAdmin(admin.ModelAdmin):
    list_display = (
        "customer",
        "policy_number",
        "policy_type",
        "policy_status",
        "effective_date",
        "expire_date",
    )

    list_filter = (
        "policy_status",
        "policy_type",
    )

    search_fields = (
        "policy_number",
        "customer__name",
    )