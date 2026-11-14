from django.urls import path,include
from rest_framework.routers import DefaultRouter
from .views import CustomViewset

router = DefaultRouter()
router.register(
    "customers",
    CustomViewset,
    basename="customer"
)
urlpatterns = router.urls