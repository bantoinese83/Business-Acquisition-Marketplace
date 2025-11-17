from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import (
    BusinessListingViewSet,
    ListingImageViewSet,
    ListingInquiryViewSet,
    SavedSearchViewSet,
)

router = DefaultRouter()
router.register(r"listings", BusinessListingViewSet, basename="listing")
router.register(
    r"listings/(?P<listing_pk>\d+)/images", ListingImageViewSet, basename="listing-image"
)
router.register(r"saved-searches", SavedSearchViewSet, basename="saved-search")
router.register(r"inquiries", ListingInquiryViewSet, basename="inquiry")

urlpatterns = [
    path("", include(router.urls)),
]
