from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import DataRoomDocumentViewSet, DataRoomViewSet

router = DefaultRouter()
router.register(r"rooms", DataRoomViewSet, basename="dataroom")
router.register(
    r"rooms/(?P<dataroom_pk>\d+)/documents", DataRoomDocumentViewSet, basename="dataroom-document"
)

urlpatterns = [
    path("", include(router.urls)),
]
