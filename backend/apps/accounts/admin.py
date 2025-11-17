from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin

from .models import AuditLog, QualificationDocument, User


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_display = [
        "email",
        "username",
        "role",
        "is_verified",
        "qualification_status",
        "created_at",
    ]
    list_filter = ["role", "is_verified", "qualification_status", "created_at"]
    search_fields = ["email", "username", "first_name", "last_name"]
    fieldsets = BaseUserAdmin.fieldsets + (
        (
            "Additional Info",
            {"fields": ("role", "phone", "bio", "avatar", "is_verified", "qualification_status")},
        ),
    )


@admin.register(QualificationDocument)
class QualificationDocumentAdmin(admin.ModelAdmin):
    list_display = ["user", "document_type", "verified", "uploaded_at"]
    list_filter = ["document_type", "verified", "uploaded_at"]
    search_fields = ["user__email", "user__username"]


@admin.register(AuditLog)
class AuditLogAdmin(admin.ModelAdmin):
    list_display = ["user", "action", "resource_type", "resource_id", "created_at"]
    list_filter = ["action", "resource_type", "created_at"]
    search_fields = ["user__email", "resource_type", "resource_id"]
    readonly_fields = [
        "user",
        "action",
        "resource_type",
        "resource_id",
        "details",
        "ip_address",
        "user_agent",
        "created_at",
    ]
