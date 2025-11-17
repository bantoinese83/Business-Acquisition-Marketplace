from django.db.models import Q
from django.utils import timezone
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import filters, status, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response

from apps.accounts.exceptions import BusinessLogicError, PermissionDeniedError
from apps.accounts.models import AuditLog
from apps.accounts.permissions import IsQualifiedBuyer
from apps.accounts.utils import get_client_ip, validate_file_size, validate_file_type

from .models import BusinessListing, ListingImage, ListingInquiry, SavedSearch
from .serializers import (
    BusinessListingCreateSerializer,
    BusinessListingSerializer,
    ListingImageSerializer,
    ListingInquirySerializer,
    SavedSearchSerializer,
)


class BusinessListingViewSet(viewsets.ModelViewSet):
    queryset = BusinessListing.objects.all()
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ["industry", "city", "state", "country", "status", "visibility"]
    search_fields = ["name", "description", "industry", "location"]
    ordering_fields = ["created_at", "asking_price", "annual_revenue", "views_count"]
    ordering = ["-created_at"]

    def get_serializer_class(self):
        if self.action == "create":
            return BusinessListingCreateSerializer
        return BusinessListingSerializer

    def get_permissions(self):
        if self.action in ["list", "retrieve"]:
            return [AllowAny()]
        return [IsAuthenticated()]

    def get_queryset(self):
        """
        Get queryset with optimized queries and proper filtering.
        """
        queryset = (
            BusinessListing.objects.select_related("owner")
            .prefetch_related("images")
            .only(
                "id",
                "name",
                "description",
                "industry",
                "location",
                "city",
                "state",
                "country",
                "asking_price",
                "annual_revenue",
                "status",
                "visibility",
                "views_count",
                "inquiries_count",
                "created_at",
                "published_at",
                "owner__id",
                "owner__email",
                "owner__first_name",
                "owner__last_name",
            )
        )

        # Filter by visibility and qualification
        user = self.request.user
        if not user.is_authenticated:
            queryset = queryset.filter(visibility="public", status="published")
        elif user.role not in ["admin", "moderator"]:
            if user.role == "buyer" and user.qualification_status != "approved":
                queryset = queryset.filter(visibility="public", status="published")
            elif user.role == "seller":
                queryset = queryset.filter(
                    Q(owner=user) | Q(visibility="public", status="published")
                )

        # Advanced filtering with validation
        min_price = self.request.query_params.get("min_price")
        max_price = self.request.query_params.get("max_price")
        min_revenue = self.request.query_params.get("min_revenue")
        max_revenue = self.request.query_params.get("max_revenue")

        try:
            if min_price:
                min_price = float(min_price)
                if min_price < 0:
                    raise ValueError("min_price must be positive")
                queryset = queryset.filter(asking_price__gte=min_price)
            if max_price:
                max_price = float(max_price)
                if max_price < 0:
                    raise ValueError("max_price must be positive")
                queryset = queryset.filter(asking_price__lte=max_price)
            if min_price and max_price and min_price > max_price:
                raise ValueError("min_price cannot be greater than max_price")

            if min_revenue:
                min_revenue = float(min_revenue)
                if min_revenue < 0:
                    raise ValueError("min_revenue must be positive")
                queryset = queryset.filter(annual_revenue__gte=min_revenue)
            if max_revenue:
                max_revenue = float(max_revenue)
                if max_revenue < 0:
                    raise ValueError("max_revenue must be positive")
                queryset = queryset.filter(annual_revenue__lte=max_revenue)
            if min_revenue and max_revenue and min_revenue > max_revenue:
                raise ValueError("min_revenue cannot be greater than max_revenue")
        except (ValueError, TypeError) as e:
            from apps.accounts.exceptions import BusinessLogicError

            raise BusinessLogicError(f"Invalid filter parameter: {str(e)}")

        return queryset

    def retrieve(self, request, *args, **kwargs):
        instance = self.get_object()
        instance.views_count += 1
        instance.save(update_fields=["views_count"])
        return super().retrieve(request, *args, **kwargs)

    def perform_create(self, serializer):
        listing = serializer.save()
        if listing.status == "published":
            listing.published_at = timezone.now()
            listing.save()

        AuditLog.objects.create(
            user=self.request.user,
            action="create",
            resource_type="listing",
            resource_id=str(listing.id),
            details={"name": listing.name},
            ip_address=get_client_ip(self.request),
        )

    def perform_update(self, serializer):
        listing = serializer.save()
        if listing.status == "published" and not listing.published_at:
            listing.published_at = timezone.now()
            listing.save()

        AuditLog.objects.create(
            user=self.request.user,
            action="update",
            resource_type="listing",
            resource_id=str(listing.id),
            details={"name": listing.name},
            ip_address=get_client_ip(self.request),
        )

    @action(detail=True, methods=["post"], permission_classes=[IsQualifiedBuyer])
    def submit_inquiry(self, request, pk=None):
        """
        Submit an inquiry for a business listing.
        Only qualified buyers can inquire on listings they don't own.
        """
        listing = self.get_object()
        if listing.owner == request.user:
            raise BusinessLogicError("Cannot inquire on your own listing")

        if listing.status != "published":
            raise BusinessLogicError("Listing is not available for inquiries")

        inquiry, created = ListingInquiry.objects.get_or_create(
            listing=listing,
            buyer=request.user,
            defaults={"message": request.data.get("message", "")},
        )

        if not created:
            raise BusinessLogicError("Inquiry already submitted")

        serializer = ListingInquirySerializer(inquiry)
        return Response(serializer.data, status=status.HTTP_201_CREATED)


class ListingImageViewSet(viewsets.ModelViewSet):
    serializer_class = ListingImageSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        listing_id = self.kwargs.get("listing_pk")
        return ListingImage.objects.filter(listing_id=listing_id)

    def perform_create(self, serializer):
        """
        Create listing image with validation.
        Only listing owner can add images.
        """
        listing_id = self.kwargs.get("listing_pk")
        try:
            listing = BusinessListing.objects.get(id=listing_id)
        except BusinessListing.DoesNotExist:
            raise BusinessLogicError("Listing not found")

        if listing.owner != self.request.user:
            raise PermissionDeniedError("Not authorized to add images to this listing")

        image = serializer.validated_data.get("image")
        if image:
            is_valid, error_msg = validate_file_size(image, max_size_mb=5)
            if not is_valid:
                raise BusinessLogicError(error_msg)

            allowed_types = [".jpg", ".jpeg", ".png", ".webp"]
            is_valid, error_msg = validate_file_type(image, allowed_types)
            if not is_valid:
                raise BusinessLogicError(error_msg)

        serializer.save(listing=listing)


class SavedSearchViewSet(viewsets.ModelViewSet):
    serializer_class = SavedSearchSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return SavedSearch.objects.filter(user=self.request.user)


class ListingInquiryViewSet(viewsets.ModelViewSet):
    serializer_class = ListingInquirySerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        if user.role == "seller":
            return ListingInquiry.objects.filter(listing__owner=user)
        return ListingInquiry.objects.filter(buyer=user)

    @action(detail=True, methods=["post"])
    def approve(self, request, pk=None):
        inquiry = self.get_object()
        if inquiry.listing.owner != request.user:
            return Response({"error": "Not authorized"}, status=status.HTTP_403_FORBIDDEN)

        inquiry.status = "approved"
        inquiry.responded_at = timezone.now()
        inquiry.save()

        return Response({"status": "Inquiry approved"})

    @action(detail=True, methods=["post"])
    def reject(self, request, pk=None):
        inquiry = self.get_object()
        if inquiry.listing.owner != request.user:
            return Response({"error": "Not authorized"}, status=status.HTTP_403_FORBIDDEN)

        inquiry.status = "rejected"
        inquiry.responded_at = timezone.now()
        inquiry.save()

        return Response({"status": "Inquiry rejected"})
