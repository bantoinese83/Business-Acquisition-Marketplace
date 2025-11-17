from rest_framework import serializers

from .models import DataRoom, DataRoomAccess, DataRoomDocument


class DataRoomDocumentSerializer(serializers.ModelSerializer):
    uploaded_by_email = serializers.EmailField(source="uploaded_by.email", read_only=True)

    class Meta:
        model = DataRoomDocument
        fields = [
            "id",
            "name",
            "document_type",
            "file",
            "description",
            "uploaded_by",
            "uploaded_by_email",
            "uploaded_at",
            "file_size",
        ]
        read_only_fields = ["id", "uploaded_by", "uploaded_at", "file_size"]


class DataRoomAccessSerializer(serializers.ModelSerializer):
    user_email = serializers.EmailField(source="user.email", read_only=True)
    user_name = serializers.SerializerMethodField()
    granted_by_email = serializers.EmailField(source="granted_by.email", read_only=True)

    class Meta:
        model = DataRoomAccess
        fields = [
            "id",
            "user",
            "user_email",
            "user_name",
            "granted_by",
            "granted_by_email",
            "granted_at",
            "expires_at",
            "is_active",
        ]
        read_only_fields = ["id", "granted_by", "granted_at"]

    def get_user_name(self, obj):
        return f"{obj.user.first_name} {obj.user.last_name}".strip() or obj.user.username


class DataRoomSerializer(serializers.ModelSerializer):
    listing_name = serializers.CharField(source="listing.name", read_only=True)
    documents = DataRoomDocumentSerializer(many=True, read_only=True)
    accesses = DataRoomAccessSerializer(many=True, read_only=True)

    class Meta:
        model = DataRoom
        fields = [
            "id",
            "listing",
            "listing_name",
            "is_active",
            "documents",
            "accesses",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "created_at", "updated_at"]
