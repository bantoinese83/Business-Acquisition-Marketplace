from django.urls import include, path
from rest_framework.routers import DefaultRouter
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView

from .views import AuditLogViewSet, QualificationDocumentViewSet, RegisterView, UserViewSet

router = DefaultRouter()
router.register(r"users", UserViewSet, basename="user")
router.register(
    r"qualification-documents", QualificationDocumentViewSet, basename="qualification-document"
)
router.register(r"audit-logs", AuditLogViewSet, basename="audit-log")
router.register(r"register", RegisterView, basename="register")

urlpatterns = [
    path("token/", TokenObtainPairView.as_view(), name="token_obtain_pair"),
    path("token/refresh/", TokenRefreshView.as_view(), name="token_refresh"),
    path("", include(router.urls)),
]
