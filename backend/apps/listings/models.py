from django.contrib.auth import get_user_model
from django.core.validators import MinValueValidator, MaxValueValidator
from django.db import models
from django.core.exceptions import ValidationError

User = get_user_model()


class BusinessListing(models.Model):
    STATUS_CHOICES = [
        ("draft", "Draft"),
        ("published", "Published"),
        ("pending_review", "Pending Review"),
        ("sold", "Sold"),
        ("withdrawn", "Withdrawn"),
    ]

    VISIBILITY_CHOICES = [
        ("public", "Public"),
        ("private", "Private"),
    ]

    owner = models.ForeignKey(User, on_delete=models.CASCADE, related_name="listings")
    name = models.CharField(max_length=200)
    description = models.TextField()
    industry = models.CharField(max_length=100)
    location = models.CharField(max_length=200)
    city = models.CharField(max_length=100)
    state = models.CharField(max_length=100, blank=True)
    country = models.CharField(max_length=100, default="USA")

    # Financials
    asking_price = models.DecimalField(
        max_digits=15, decimal_places=2, validators=[MinValueValidator(0)]
    )
    annual_revenue = models.DecimalField(
        max_digits=15, decimal_places=2, null=True, blank=True, validators=[MinValueValidator(0)]
    )
    annual_profit = models.DecimalField(max_digits=15, decimal_places=2, null=True, blank=True)
    ebitda = models.DecimalField(max_digits=15, decimal_places=2, null=True, blank=True)

    # Business details
    employees = models.IntegerField(
        null=True, blank=True, validators=[MinValueValidator(0), MaxValueValidator(1000000)]
    )
    established_year = models.IntegerField(
        null=True, blank=True, validators=[MinValueValidator(1800), MaxValueValidator(2100)]
    )
    website = models.URLField(blank=True, max_length=200)

    # Listing settings
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="draft")
    visibility = models.CharField(max_length=20, choices=VISIBILITY_CHOICES, default="public")

    # Metadata
    views_count = models.IntegerField(default=0)
    inquiries_count = models.IntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    published_at = models.DateTimeField(null=True, blank=True)

    def clean(self):
        """Validate model data."""
        if self.annual_revenue and self.asking_price:
            if self.annual_revenue > 0 and self.asking_price > self.annual_revenue * 10:
                raise ValidationError("Asking price seems unreasonably high compared to revenue")

    def save(self, *args, **kwargs):
        """Override save to run validation."""
        self.full_clean()
        super().save(*args, **kwargs)

    class Meta:
        db_table = "business_listings"
        indexes = [
            models.Index(fields=["status", "visibility"]),
            models.Index(fields=["industry", "location"]),
            models.Index(fields=["asking_price"]),
            models.Index(fields=["created_at"]),
            models.Index(fields=["owner", "status"]),
        ]
        ordering = ["-created_at"]


class ListingImage(models.Model):
    listing = models.ForeignKey(BusinessListing, on_delete=models.CASCADE, related_name="images")
    image = models.ImageField(upload_to="listing_images/")
    caption = models.CharField(max_length=200, blank=True)
    is_primary = models.BooleanField(default=False)
    order = models.IntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "listing_images"
        ordering = ["order", "created_at"]


class SavedSearch(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="saved_searches")
    name = models.CharField(max_length=100)
    search_params = models.JSONField(default=dict)  # Store filter criteria
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    last_notified_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = "saved_searches"
        ordering = ["-created_at"]


class ListingInquiry(models.Model):
    STATUS_CHOICES = [
        ("pending", "Pending"),
        ("approved", "Approved"),
        ("rejected", "Rejected"),
        ("withdrawn", "Withdrawn"),
    ]

    listing = models.ForeignKey(BusinessListing, on_delete=models.CASCADE, related_name="inquiries")
    buyer = models.ForeignKey(User, on_delete=models.CASCADE, related_name="inquiries")
    message = models.TextField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="pending")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    responded_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = "listing_inquiries"
        unique_together = ["listing", "buyer"]
        indexes = [
            models.Index(fields=["listing", "status"]),
            models.Index(fields=["buyer", "status"]),
        ]
        ordering = ["-created_at"]
