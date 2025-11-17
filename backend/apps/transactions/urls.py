from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import TransactionMilestoneViewSet, TransactionViewSet

router = DefaultRouter()
router.register(r"transactions", TransactionViewSet, basename="transaction")
router.register(
    r"transactions/(?P<transaction_pk>\d+)/milestones",
    TransactionMilestoneViewSet,
    basename="transaction-milestone",
)

urlpatterns = [
    path("", include(router.urls)),
]
