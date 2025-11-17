from django.contrib import admin

from .models import BusinessListing, ListingImage, ListingInquiry, SavedSearch


@admin.register(BusinessListing)
class BusinessListingAdmin(admin.ModelAdmin):
    list_display = [
        "name",
        "owner",
        "industry",
        "location",
        "asking_price",
        "status",
        "visibility",
        "created_at",
    ]
    list_filter = ["status", "visibility", "industry", "country", "created_at"]
    search_fields = ["name", "description", "owner__email", "location"]
    readonly_fields = ["views_count", "inquiries_count", "created_at", "updated_at", "published_at"]


@admin.register(ListingImage)
class ListingImageAdmin(admin.ModelAdmin):
    list_display = ["listing", "is_primary", "order", "created_at"]
    list_filter = ["is_primary", "created_at"]


@admin.register(SavedSearch)
class SavedSearchAdmin(admin.ModelAdmin):
    list_display = ["user", "name", "is_active", "created_at"]
    list_filter = ["is_active", "created_at"]


@admin.register(ListingInquiry)
class ListingInquiryAdmin(admin.ModelAdmin):
    list_display = ["listing", "buyer", "status", "created_at"]
    list_filter = ["status", "created_at"]
