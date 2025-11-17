from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from apps.accounts.exceptions import BusinessLogicError, PermissionDeniedError
from apps.accounts.models import AuditLog
from apps.accounts.permissions import IsQualifiedBuyer
from apps.accounts.utils import get_client_ip, validate_file_size, validate_file_type

from .models import DataRoom, DataRoomAccess, DataRoomDocument
from .serializers import DataRoomAccessSerializer, DataRoomDocumentSerializer, DataRoomSerializer


class DataRoomViewSet(viewsets.ModelViewSet):
    serializer_class = DataRoomSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        if user.role in ["admin", "moderator"]:
            return DataRoom.objects.all()
        elif user.role == "seller":
            return DataRoom.objects.filter(listing__owner=user)
        else:
            return DataRoom.objects.filter(accesses__user=user, accesses__is_active=True)

    @action(detail=True, methods=["post"], permission_classes=[IsQualifiedBuyer])
    def request_access(self, request, pk=None):
        """
        Request access to a data room.
        Only qualified buyers can request access to listings they don't own.
        """
        data_room = self.get_object()
        listing = data_room.listing

        if listing.owner == request.user:
            raise BusinessLogicError("You own this listing")

        if listing.status != "published":
            raise BusinessLogicError("Listing is not available")

        access, created = DataRoomAccess.objects.get_or_create(
            data_room=data_room, user=request.user, defaults={"granted_by": listing.owner}
        )

        if not created:
            raise BusinessLogicError("Access already requested")

        serializer = DataRoomAccessSerializer(access)
        return Response(serializer.data, status=status.HTTP_201_CREATED)

    @action(detail=True, methods=["post"])
    def grant_access(self, request, pk=None):
        """
        Grant access to a data room.
        Only listing owner can grant access.
        """
        data_room = self.get_object()
        if data_room.listing.owner != request.user:
            raise PermissionDeniedError("Not authorized to grant access")

        user_id = request.data.get("user_id")
        if not user_id:
            raise BusinessLogicError("user_id is required")

        from django.contrib.auth import get_user_model

        User = get_user_model()
        try:
            user = User.objects.get(id=user_id)
        except User.DoesNotExist:
            raise BusinessLogicError("User not found")

        if user.qualification_status != "approved" and user.role != "admin":
            raise BusinessLogicError("User must be qualified to access data room")

        access, created = DataRoomAccess.objects.get_or_create(
            data_room=data_room, user=user, defaults={"granted_by": request.user}
        )

        if not created:
            access.is_active = True
            access.granted_by = request.user
            access.save()

        serializer = DataRoomAccessSerializer(access)
        return Response(serializer.data)

    @action(detail=True, methods=["post"])
    def revoke_access(self, request, pk=None):
        """
        Revoke access to a data room.
        Only listing owner can revoke access.
        """
        data_room = self.get_object()
        if data_room.listing.owner != request.user:
            raise PermissionDeniedError("Not authorized to revoke access")

        user_id = request.data.get("user_id")
        if not user_id:
            raise BusinessLogicError("user_id is required")

        try:
            access = DataRoomAccess.objects.get(data_room=data_room, user_id=user_id)
            access.is_active = False
            access.save()
            return Response({"status": "Access revoked"})
        except DataRoomAccess.DoesNotExist:
            raise BusinessLogicError("Access not found")


class DataRoomDocumentViewSet(viewsets.ModelViewSet):
    serializer_class = DataRoomDocumentSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        """
        Get queryset of documents user has access to.
        """
        data_room_id = self.kwargs.get("dataroom_pk")
        try:
            data_room = DataRoom.objects.select_related("listing", "listing__owner").get(
                id=data_room_id
            )
        except DataRoom.DoesNotExist:
            return DataRoomDocument.objects.none()

        user = self.request.user
        if user.role in ["admin", "moderator"]:
            return DataRoomDocument.objects.filter(data_room=data_room).select_related(
                "uploaded_by"
            )
        elif data_room.listing.owner == user:
            return DataRoomDocument.objects.filter(data_room=data_room).select_related(
                "uploaded_by"
            )
        elif DataRoomAccess.objects.filter(data_room=data_room, user=user, is_active=True).exists():
            return DataRoomDocument.objects.filter(data_room=data_room).select_related(
                "uploaded_by"
            )
        return DataRoomDocument.objects.none()

    def perform_create(self, serializer):
        """
        Create data room document with file validation.
        Only listing owner can upload documents.
        """
        data_room_id = self.kwargs.get("dataroom_pk")
        try:
            data_room = DataRoom.objects.select_related("listing", "listing__owner").get(
                id=data_room_id
            )
        except DataRoom.DoesNotExist:
            raise BusinessLogicError("Data room not found")

        if data_room.listing.owner != self.request.user:
            raise PermissionDeniedError("Only listing owner can upload documents")

        file = serializer.validated_data.get("file")
        if file:
            is_valid, error_msg = validate_file_size(file, max_size_mb=50)
            if not is_valid:
                raise BusinessLogicError(error_msg)

            allowed_types = [".pdf", ".doc", ".docx", ".xls", ".xlsx", ".csv", ".txt"]
            is_valid, error_msg = validate_file_type(file, allowed_types)
            if not is_valid:
                raise BusinessLogicError(error_msg)

        document = serializer.save(data_room=data_room, uploaded_by=self.request.user)

        if document.file:
            document.file_size = document.file.size
            document.save(update_fields=["file_size"])

        AuditLog.objects.create(
            user=self.request.user,
            action="create",
            resource_type="dataroom_document",
            resource_id=str(document.id),
            details={"name": document.name},
            ip_address=get_client_ip(self.request),
        )
