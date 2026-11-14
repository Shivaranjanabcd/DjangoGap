from django.contrib import admin
from .models import User,Organization
# Register your models here.

@admin.register(User)
class UserAdmin(admin.ModelAdmin):
    list_display=(
        "username",
        "email",
        "role",
        "organization",
        "created_at",        
    )
    list_filter=(
        'email',
        'created_at',
        'role',
        'organization'
    )
    search_fields=(
        'email',
        'organization'
    )
@admin.register(Organization)
class OrganizationAdmin(admin.ModelAdmin):
    list_display=(
        'name',
        'code',
        'is_active',
        'created_at'
    )
    list_filter=(
        'name',
        'code',
        'is_active',
    )
    search_fields=(
        'name',
        'code'
    )