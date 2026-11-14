from rest_framework.routers import DefaultRouter
from .views import PolicyViewset

router = DefaultRouter()
router.register(
    "policies",
    PolicyViewset,
    basename="policy"
)

urlpatterns = router.urls
