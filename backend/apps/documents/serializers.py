from rest_framework import serializers

from .models import Document, DocumentSignature


class DocumentSignatureSerializer(serializers.ModelSerializer):
    signer_email = serializers.EmailField(source="signer.email", read_only=True)
    signer_name = serializers.SerializerMethodField()

    class Meta:
        model = DocumentSignature
        fields = [
            "id",
            "signer",
            "signer_email",
            "signer_name",
            "signed",
            "signed_at",
            "signature_data",
        ]
        read_only_fields = ["id", "signed", "signed_at"]

    def get_signer_name(self, obj):
        return f"{obj.signer.first_name} {obj.signer.last_name}".strip() or obj.signer.username


class DocumentSerializer(serializers.ModelSerializer):
    created_by_email = serializers.EmailField(source="created_by.email", read_only=True)
    signatures = DocumentSignatureSerializer(many=True, read_only=True)

    class Meta:
        model = Document
        fields = [
            "id",
            "transaction",
            "document_type",
            "name",
            "file",
            "content",
            "status",
            "esignature_envelope_id",
            "created_by",
            "created_by_email",
            "signatures",
            "created_at",
            "signed_at",
        ]
        read_only_fields = ["id", "created_by", "status", "created_at", "signed_at"]
