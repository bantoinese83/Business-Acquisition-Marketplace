from django.contrib.auth import get_user_model
from django.utils import timezone
from rest_framework import permissions, status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework_simplejwt.tokens import RefreshToken

from .exceptions import BusinessLogicError, PermissionDeniedError
from .models import AuditLog, QualificationDocument
from .permissions import IsAdminOrModerator
from .serializers import (
    AuditLogSerializer,
    QualificationDocumentSerializer,
    UserRegistrationSerializer,
    UserSerializer,
)
from .utils import get_client_ip, validate_file_size, validate_file_type

User = get_user_model()


class UserViewSet(viewsets.ModelViewSet):
    queryset = User.objects.all()
    serializer_class = UserSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        """
        Get queryset with optimized queries.
        """
        if self.request.user.role in ["admin", "moderator"]:
            return User.objects.all().only(
                "id",
                "username",
                "email",
                "first_name",
                "last_name",
                "role",
                "phone",
                "bio",
                "avatar",
                "is_verified",
                "qualification_status",
                "rating",
                "total_transactions",
                "created_at",
                "updated_at",
            )
        return User.objects.filter(id=self.request.user.id).only(
            "id",
            "username",
            "email",
            "first_name",
            "last_name",
            "role",
            "phone",
            "bio",
            "avatar",
            "is_verified",
            "qualification_status",
            "rating",
            "total_transactions",
            "created_at",
            "updated_at",
        )

    def get_permissions(self):
        if self.action == "create":
            return [permissions.AllowAny()]
        return super().get_permissions()

    @action(detail=False, methods=["get"])
    def me(self, request):
        serializer = self.get_serializer(request.user)
        return Response(serializer.data)

    @action(detail=True, methods=["post"])
    def submit_qualification(self, request, pk=None):
        """
        Submit qualification documents for review.
        User must have uploaded qualification documents first.
        """
        user = self.get_object()
        if user != request.user:
            raise PermissionDeniedError("Not authorized to submit qualification for another user")

        if user.qualification_status == "approved":
            raise BusinessLogicError("User is already qualified")

        if not user.qualification_documents.exists():
            raise BusinessLogicError("Please upload qualification documents first")

        user.qualification_status = "pending"
        user.qualification_submitted_at = timezone.now()
        user.save()

        AuditLog.objects.create(
            user=request.user,
            action="update",
            resource_type="user",
            resource_id=str(user.id),
            details={"qualification_status": "pending"},
            ip_address=get_client_ip(request),
        )

        return Response({"status": "Qualification submitted for review"})

    @action(detail=True, methods=["post"], permission_classes=[IsAdminOrModerator])
    def approve_qualification(self, request, pk=None):
        user = self.get_object()
        user.qualification_status = "approved"
        user.qualification_approved_at = timezone.now()
        user.is_verified = True
        user.verification_date = timezone.now()
        user.save()

        AuditLog.objects.create(
            user=request.user,
            action="approve",
            resource_type="user",
            resource_id=str(user.id),
            details={"qualification_status": "approved"},
            ip_address=get_client_ip(request),
        )

        return Response({"status": "Qualification approved"})

    @action(detail=True, methods=["post"], permission_classes=[IsAdminOrModerator])
    def reject_qualification(self, request, pk=None):
        user = self.get_object()
        user.qualification_status = "rejected"
        user.save()

        AuditLog.objects.create(
            user=request.user,
            action="reject",
            resource_type="user",
            resource_id=str(user.id),
            details={"qualification_status": "rejected"},
            ip_address=get_client_ip(request),
        )

        return Response({"status": "Qualification rejected"})


class QualificationDocumentViewSet(viewsets.ModelViewSet):
    serializer_class = QualificationDocumentSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        if self.request.user.role in ["admin", "moderator"]:
            return QualificationDocument.objects.all()
        return QualificationDocument.objects.filter(user=self.request.user)

    def perform_create(self, serializer):
        """
        Create qualification document with file validation.
        """
        file = serializer.validated_data.get("file")
        if file:
            is_valid, error_msg = validate_file_size(file, max_size_mb=10)
            if not is_valid:
                raise BusinessLogicError(error_msg)

            allowed_types = [".pdf", ".jpg", ".jpeg", ".png", ".doc", ".docx"]
            is_valid, error_msg = validate_file_type(file, allowed_types)
            if not is_valid:
                raise BusinessLogicError(error_msg)

        serializer.save(user=self.request.user)


class AuditLogViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = AuditLogSerializer
    permission_classes = [IsAdminOrModerator]

    def get_queryset(self):
        resource_type = self.request.query_params.get("resource_type")
        resource_id = self.request.query_params.get("resource_id")
        queryset = AuditLog.objects.all()

        if resource_type:
            queryset = queryset.filter(resource_type=resource_type)
        if resource_id:
            queryset = queryset.filter(resource_id=resource_id)

        return queryset.order_by("-created_at")


class RegisterView(viewsets.ViewSet):
    permission_classes = [permissions.AllowAny]

    def create(self, request):
        serializer = UserRegistrationSerializer(data=request.data)
        if serializer.is_valid():
            user = serializer.save()
            refresh = RefreshToken.for_user(user)
            return Response(
                {
                    "user": UserSerializer(user).data,
                    "refresh": str(refresh),
                    "access": str(refresh.access_token),
                },
                status=status.HTTP_201_CREATED,
            )
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
