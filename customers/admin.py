from django.contrib import admin
from .models import Customer


@admin.register(Customer)
class CustomerAdmin(admin.ModelAdmin):
    list_display = (
        "name",
        "email",
        "organization",
        "status",
        "created_at",
    )

    list_filter = (
        "status",
        "organization",
    )

    search_fields = (
        "name",
        "email",
        "phone",
    )