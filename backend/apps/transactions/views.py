from django.db import models
from django.utils import timezone
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from apps.accounts.exceptions import BusinessLogicError, PermissionDeniedError
from apps.accounts.models import AuditLog
from apps.accounts.utils import get_client_ip

from .models import Offer, Transaction, TransactionMilestone
from .serializers import OfferSerializer, TransactionMilestoneSerializer, TransactionSerializer


class TransactionViewSet(viewsets.ModelViewSet):
    serializer_class = TransactionSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        """
        Get transactions with optimized queries.
        """
        user = self.request.user
        return (
            Transaction.objects.filter(models.Q(buyer=user) | models.Q(seller=user))
            .select_related("listing", "listing__owner", "buyer", "seller")
            .prefetch_related("milestones", "offers")
            .order_by("-created_at")
        )

    def perform_create(self, serializer):
        """
        Create a new transaction.
        Validates listing exists and user has permission.
        """
        listing_id = self.request.data.get("listing_id")
        if not listing_id:
            raise BusinessLogicError("listing_id is required")

        from apps.listings.models import BusinessListing

        try:
            listing = BusinessListing.objects.select_related("owner").get(id=listing_id)
        except BusinessListing.DoesNotExist:
            raise BusinessLogicError("Listing not found")

        if listing.owner == self.request.user:
            raise BusinessLogicError("Cannot create transaction for your own listing")

        if listing.status != "published":
            raise BusinessLogicError("Listing is not available for transactions")

        transaction = serializer.save(
            listing=listing, buyer=self.request.user, seller=listing.owner, status="inquiry"
        )

        AuditLog.objects.create(
            user=self.request.user,
            action="create",
            resource_type="transaction",
            resource_id=str(transaction.id),
            details={"listing_id": str(listing.id)},
            ip_address=get_client_ip(self.request),
        )

    @action(detail=True, methods=["post"])
    def update_status(self, request, pk=None):
        """
        Update transaction status.
        Only buyer or seller can update status.
        """
        transaction = self.get_object()
        new_status = request.data.get("status")

        if not new_status:
            raise BusinessLogicError("status is required")

        valid_statuses = [choice[0] for choice in Transaction.STATUS_CHOICES]
        if new_status not in valid_statuses:
            raise BusinessLogicError(f"Invalid status. Valid statuses: {', '.join(valid_statuses)}")

        user = request.user
        if transaction.buyer != user and transaction.seller != user:
            raise PermissionDeniedError("Not authorized to update this transaction")

        transaction.status = new_status
        if new_status == "completed":
            transaction.completed_at = timezone.now()
        transaction.save()

        return Response(
            {"status": "Status updated", "transaction": TransactionSerializer(transaction).data}
        )

    @action(detail=True, methods=["post"])
    def submit_offer(self, request, pk=None):
        """
        Submit an offer for a transaction.
        Only buyer can submit offers.
        """
        transaction = self.get_object()
        if transaction.buyer != request.user:
            raise PermissionDeniedError("Only buyer can submit offers")

        if transaction.status not in ["inquiry", "due_diligence", "negotiation"]:
            raise BusinessLogicError("Cannot submit offer in current transaction status")

        serializer = OfferSerializer(data=request.data)
        if serializer.is_valid():
            amount = serializer.validated_data.get("amount")
            if amount and amount <= 0:
                raise BusinessLogicError("Offer amount must be greater than zero")

            serializer.save(transaction=transaction)
            transaction.status = "offer"
            transaction.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    @action(detail=True, methods=["post"])
    def accept_offer(self, request, pk=None):
        """
        Accept an offer for a transaction.
        Only seller can accept offers.
        """
        transaction = self.get_object()
        if transaction.seller != request.user:
            raise PermissionDeniedError("Only seller can accept offers")

        offer_id = request.data.get("offer_id")
        if not offer_id:
            raise BusinessLogicError("offer_id is required")

        try:
            offer = Offer.objects.get(id=offer_id, transaction=transaction)
            if offer.status != "pending":
                raise BusinessLogicError("Offer is not in pending status")

            offer.status = "accepted"
            offer.save()

            transaction.status = "agreement"
            transaction.agreed_price = offer.amount
            transaction.save()

            return Response({"status": "Offer accepted"})
        except Offer.DoesNotExist:
            raise BusinessLogicError("Offer not found")


class TransactionMilestoneViewSet(viewsets.ModelViewSet):
    serializer_class = TransactionMilestoneSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        transaction_id = self.kwargs.get("transaction_pk")
        return TransactionMilestone.objects.filter(transaction_id=transaction_id)

    def perform_create(self, serializer):
        transaction_id = self.kwargs.get("transaction_pk")
        transaction = Transaction.objects.get(id=transaction_id)
        serializer.save(transaction=transaction)

    @action(detail=True, methods=["post"])
    def complete(self, request, pk=None, transaction_pk=None):
        milestone = self.get_object()
        milestone.completed = True
        milestone.completed_at = timezone.now()
        milestone.save()
        return Response({"status": "Milestone completed"})
