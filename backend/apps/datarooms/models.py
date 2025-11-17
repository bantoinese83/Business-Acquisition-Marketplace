from django.contrib.auth import get_user_model
from django.db import models

from apps.listings.models import BusinessListing

User = get_user_model()


class DataRoom(models.Model):
    listing = models.OneToOneField(
        BusinessListing, on_delete=models.CASCADE, related_name="data_room"
    )
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "data_rooms"


class DataRoomAccess(models.Model):
    data_room = models.ForeignKey(DataRoom, on_delete=models.CASCADE, related_name="accesses")
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="data_room_accesses")
    granted_by = models.ForeignKey(
        User, on_delete=models.SET_NULL, null=True, related_name="granted_accesses"
    )
    granted_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField(null=True, blank=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        db_table = "data_room_accesses"
        unique_together = ["data_room", "user"]
        indexes = [
            models.Index(fields=["user", "is_active"]),
            models.Index(fields=["data_room", "is_active"]),
        ]


class DataRoomDocument(models.Model):
    DOCUMENT_TYPES = [
        ("financial", "Financial Statement"),
        ("tax", "Tax Return"),
        ("legal", "Legal Document"),
        ("contract", "Contract"),
        ("other", "Other"),
    ]

    data_room = models.ForeignKey(DataRoom, on_delete=models.CASCADE, related_name="documents")
    name = models.CharField(max_length=200)
    document_type = models.CharField(max_length=50, choices=DOCUMENT_TYPES)
    file = models.FileField(upload_to="dataroom_docs/")
    description = models.TextField(blank=True)
    uploaded_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    uploaded_at = models.DateTimeField(auto_now_add=True)
    file_size = models.BigIntegerField(null=True, blank=True)

    class Meta:
        db_table = "data_room_documents"
        ordering = ["-uploaded_at"]
        indexes = [
            models.Index(fields=["data_room", "document_type"]),
        ]
