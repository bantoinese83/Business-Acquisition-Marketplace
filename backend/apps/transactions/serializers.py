from rest_framework import serializers

from .models import Offer, Transaction, TransactionMilestone


class TransactionMilestoneSerializer(serializers.ModelSerializer):
    class Meta:
        model = TransactionMilestone
        fields = [
            "id",
            "milestone_type",
            "description",
            "completed",
            "completed_at",
            "due_date",
            "created_at",
        ]
        read_only_fields = ["id", "created_at"]


class OfferSerializer(serializers.ModelSerializer):
    class Meta:
        model = Offer
        fields = ["id", "amount", "terms", "expires_at", "status", "created_at", "updated_at"]
        read_only_fields = ["id", "status", "created_at", "updated_at"]


class TransactionSerializer(serializers.ModelSerializer):
    listing_name = serializers.CharField(source="listing.name", read_only=True)
    buyer_email = serializers.EmailField(source="buyer.email", read_only=True)
    seller_email = serializers.EmailField(source="seller.email", read_only=True)
    milestones = TransactionMilestoneSerializer(many=True, read_only=True)
    offers = OfferSerializer(many=True, read_only=True)

    class Meta:
        model = Transaction
        fields = [
            "id",
            "listing",
            "listing_name",
            "buyer",
            "buyer_email",
            "seller",
            "seller_email",
            "status",
            "agreed_price",
            "escrow_id",
            "milestones",
            "offers",
            "created_at",
            "updated_at",
            "completed_at",
        ]
        read_only_fields = ["id", "seller", "created_at", "updated_at", "completed_at"]
