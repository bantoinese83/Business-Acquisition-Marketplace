from django.db import models
from django.utils import timezone
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from apps.accounts.models import AuditLog

from .models import Document, DocumentSignature
from .serializers import DocumentSerializer


class DocumentViewSet(viewsets.ModelViewSet):
    serializer_class = DocumentSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        if user.role in ["admin", "moderator"]:
            return Document.objects.all()

        return Document.objects.filter(
            models.Q(transaction__buyer=user)
            | models.Q(transaction__seller=user)
            | models.Q(created_by=user)
        )

    def perform_create(self, serializer):
        """
        Create a document with file validation.
        """
        file = serializer.validated_data.get("file")
        if file:
            is_valid, error_msg = validate_file_size(file, max_size_mb=20)
            if not is_valid:
                raise BusinessLogicError(error_msg)

            allowed_types = [".pdf", ".doc", ".docx"]
            is_valid, error_msg = validate_file_type(file, allowed_types)
            if not is_valid:
                raise BusinessLogicError(error_msg)

        document = serializer.save(created_by=self.request.user)

        AuditLog.objects.create(
            user=self.request.user,
            action="create",
            resource_type="document",
            resource_id=str(document.id),
            details={"document_type": document.document_type},
            ip_address=get_client_ip(self.request),
        )

    @action(detail=True, methods=["post"])
    def send_for_signature(self, request, pk=None):
        """
        Send document for signature to specified users.
        """
        document = self.get_object()
        signer_ids = request.data.get("signer_ids", [])

        if not signer_ids:
            raise BusinessLogicError("signer_ids is required")

        if not isinstance(signer_ids, list):
            raise BusinessLogicError("signer_ids must be a list")

        if len(signer_ids) == 0:
            raise BusinessLogicError("At least one signer is required")

        from django.contrib.auth import get_user_model

        User = get_user_model()

        valid_signers = []
        for signer_id in signer_ids:
            try:
                signer = User.objects.get(id=signer_id)
                valid_signers.append(signer)
                DocumentSignature.objects.get_or_create(document=document, signer=signer)
            except User.DoesNotExist:
                continue

        if not valid_signers:
            raise BusinessLogicError("No valid signers found")

        document.status = "pending_signature"
        document.save()

        return Response({"status": "Document sent for signature"})

    @action(detail=True, methods=["post"])
    def sign(self, request, pk=None):
        """
        Sign a document.
        User must be in the signers list.
        """
        document = self.get_object()

        if document.status == "signed":
            raise BusinessLogicError("Document is already signed")

        try:
            signature = DocumentSignature.objects.get(document=document, signer=request.user)
        except DocumentSignature.DoesNotExist:
            raise PermissionDeniedError("Not authorized to sign this document")

        if signature.signed:
            raise BusinessLogicError("You have already signed this document")

        signature.signed = True
        signature.signed_at = timezone.now()
        signature.signature_data = request.data.get("signature_data", {})
        signature.save()

        all_signed = document.signatures.filter(signed=False).count() == 0
        if all_signed:
            document.status = "signed"
            document.signed_at = timezone.now()
            document.save()

        return Response({"status": "Document signed", "all_signed": all_signed})
