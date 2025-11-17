from django.contrib.auth import get_user_model
from django.db import models

from apps.transactions.models import Transaction

User = get_user_model()


class Document(models.Model):
    DOCUMENT_TYPES = [
        ("nda", "NDA"),
        ("loi", "Letter of Intent"),
        ("purchase_agreement", "Purchase Agreement"),
        ("other", "Other"),
    ]

    STATUS_CHOICES = [
        ("draft", "Draft"),
        ("pending_signature", "Pending Signature"),
        ("signed", "Signed"),
        ("expired", "Expired"),
    ]

    transaction = models.ForeignKey(
        Transaction, on_delete=models.CASCADE, related_name="documents", null=True, blank=True
    )
    document_type = models.CharField(max_length=50, choices=DOCUMENT_TYPES)
    name = models.CharField(max_length=200)
    file = models.FileField(upload_to="documents/", null=True, blank=True)
    content = models.TextField(blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="draft")
    esignature_envelope_id = models.CharField(max_length=200, blank=True)
    created_by = models.ForeignKey(
        User, on_delete=models.SET_NULL, null=True, related_name="created_documents"
    )
    created_at = models.DateTimeField(auto_now_add=True)
    signed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = "documents"
        ordering = ["-created_at"]


class DocumentSignature(models.Model):
    document = models.ForeignKey(Document, on_delete=models.CASCADE, related_name="signatures")
    signer = models.ForeignKey(User, on_delete=models.CASCADE, related_name="document_signatures")
    signed = models.BooleanField(default=False)
    signed_at = models.DateTimeField(null=True, blank=True)
    signature_data = models.JSONField(default=dict)

    class Meta:
        db_table = "document_signatures"
        unique_together = ["document", "signer"]
