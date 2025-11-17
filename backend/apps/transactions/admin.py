from django.contrib import admin

from .models import Offer, Transaction, TransactionMilestone


@admin.register(Transaction)
class TransactionAdmin(admin.ModelAdmin):
    list_display = ["id", "listing", "buyer", "seller", "status", "agreed_price", "created_at"]
    list_filter = ["status", "created_at"]
    search_fields = ["listing__name", "buyer__email", "seller__email"]


@admin.register(TransactionMilestone)
class TransactionMilestoneAdmin(admin.ModelAdmin):
    list_display = ["transaction", "milestone_type", "completed", "due_date", "created_at"]
    list_filter = ["completed", "created_at"]


@admin.register(Offer)
class OfferAdmin(admin.ModelAdmin):
    list_display = ["transaction", "amount", "status", "created_at"]
    list_filter = ["status", "created_at"]
