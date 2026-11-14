from rest_framework.routers import DefaultRouter

from .views import CertificateRequestViewset


router = DefaultRouter()

router.register(
    "certificate-requests",
    CertificateRequestViewset,
    basename="certificate-request"
)

urlpatterns = router.urls