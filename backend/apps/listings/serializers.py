from rest_framework import serializers

from .models import BusinessListing, ListingImage, ListingInquiry, SavedSearch


class ListingImageSerializer(serializers.ModelSerializer):
    class Meta:
        model = ListingImage
        fields = ["id", "image", "caption", "is_primary", "order"]
        read_only_fields = ["id"]


class BusinessListingSerializer(serializers.ModelSerializer):
    images = ListingImageSerializer(many=True, read_only=True)
    owner_email = serializers.EmailField(source="owner.email", read_only=True)
    owner_name = serializers.SerializerMethodField()

    class Meta:
        model = BusinessListing
        fields = [
            "id",
            "owner",
            "owner_email",
            "owner_name",
            "name",
            "description",
            "industry",
            "location",
            "city",
            "state",
            "country",
            "asking_price",
            "annual_revenue",
            "annual_profit",
            "ebitda",
            "employees",
            "established_year",
            "website",
            "status",
            "visibility",
            "views_count",
            "inquiries_count",
            "images",
            "created_at",
            "updated_at",
            "published_at",
        ]
        read_only_fields = [
            "id",
            "owner",
            "views_count",
            "inquiries_count",
            "created_at",
            "updated_at",
            "published_at",
        ]

    def get_owner_name(self, obj):
        return f"{obj.owner.first_name} {obj.owner.last_name}".strip() or obj.owner.username


class BusinessListingCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = BusinessListing
        fields = [
            "name",
            "description",
            "industry",
            "location",
            "city",
            "state",
            "country",
            "asking_price",
            "annual_revenue",
            "annual_profit",
            "ebitda",
            "employees",
            "established_year",
            "website",
            "visibility",
        ]

    def create(self, validated_data):
        validated_data["owner"] = self.context["request"].user
        return super().create(validated_data)


class SavedSearchSerializer(serializers.ModelSerializer):
    class Meta:
        model = SavedSearch
        fields = ["id", "name", "search_params", "is_active", "created_at", "last_notified_at"]
        read_only_fields = ["id", "created_at", "last_notified_at"]

    def create(self, validated_data):
        validated_data["user"] = self.context["request"].user
        return super().create(validated_data)


class ListingInquirySerializer(serializers.ModelSerializer):
    buyer_email = serializers.EmailField(source="buyer.email", read_only=True)
    buyer_name = serializers.SerializerMethodField()
    listing_name = serializers.CharField(source="listing.name", read_only=True)

    class Meta:
        model = ListingInquiry
        fields = [
            "id",
            "listing",
            "listing_name",
            "buyer",
            "buyer_email",
            "buyer_name",
            "message",
            "status",
            "created_at",
            "updated_at",
            "responded_at",
        ]
        read_only_fields = ["id", "buyer", "status", "created_at", "updated_at", "responded_at"]

    def get_buyer_name(self, obj):
        return f"{obj.buyer.first_name} {obj.buyer.last_name}".strip() or obj.buyer.username

    def create(self, validated_data):
        validated_data["buyer"] = self.context["request"].user
        listing = validated_data["listing"]
        listing.inquiries_count += 1
        listing.save()
        return super().create(validated_data)
