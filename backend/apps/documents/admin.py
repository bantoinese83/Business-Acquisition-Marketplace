from django.contrib import admin

from .models import Document, DocumentSignature


@admin.register(Document)
class DocumentAdmin(admin.ModelAdmin):
    list_display = ["name", "document_type", "transaction", "status", "created_by", "created_at"]
    list_filter = ["document_type", "status", "created_at"]
    search_fields = ["name", "created_by__email"]


@admin.register(DocumentSignature)
class DocumentSignatureAdmin(admin.ModelAdmin):
    list_display = ["document", "signer", "signed", "signed_at"]
    list_filter = ["signed", "signed_at"]
