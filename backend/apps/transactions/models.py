from django.contrib.auth import get_user_model
from django.core.validators import MinValueValidator
from django.db import models

from apps.listings.models import BusinessListing

User = get_user_model()


class Transaction(models.Model):
    STATUS_CHOICES = [
        ("inquiry", "Inquiry"),
        ("due_diligence", "Due Diligence"),
        ("offer", "Offer Submitted"),
        ("negotiation", "Negotiation"),
        ("agreement", "Agreement Signed"),
        ("escrow", "In Escrow"),
        ("closing", "Closing"),
        ("completed", "Completed"),
        ("cancelled", "Cancelled"),
    ]

    listing = models.ForeignKey(
        BusinessListing, on_delete=models.CASCADE, related_name="transactions"
    )
    buyer = models.ForeignKey(User, on_delete=models.CASCADE, related_name="buyer_transactions")
    seller = models.ForeignKey(User, on_delete=models.CASCADE, related_name="seller_transactions")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="inquiry")
    agreed_price = models.DecimalField(
        max_digits=15, decimal_places=2, null=True, blank=True, validators=[MinValueValidator(0)]
    )
    escrow_id = models.CharField(max_length=100, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    completed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = "transactions"
        indexes = [
            models.Index(fields=["buyer", "status"]),
            models.Index(fields=["seller", "status"]),
            models.Index(fields=["listing", "status"]),
        ]
        ordering = ["-created_at"]


class TransactionMilestone(models.Model):
    transaction = models.ForeignKey(
        Transaction, on_delete=models.CASCADE, related_name="milestones"
    )
    milestone_type = models.CharField(max_length=50)
    description = models.TextField()
    completed = models.BooleanField(default=False)
    completed_at = models.DateTimeField(null=True, blank=True)
    due_date = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "transaction_milestones"
        ordering = ["created_at"]


class Offer(models.Model):
    transaction = models.ForeignKey(Transaction, on_delete=models.CASCADE, related_name="offers")
    amount = models.DecimalField(max_digits=15, decimal_places=2, validators=[MinValueValidator(0)])
    terms = models.TextField()
    expires_at = models.DateTimeField(null=True, blank=True)
    status = models.CharField(
        max_length=20,
        choices=[
            ("pending", "Pending"),
            ("accepted", "Accepted"),
            ("rejected", "Rejected"),
            ("expired", "Expired"),
        ],
        default="pending",
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "offers"
        ordering = ["-created_at"]
