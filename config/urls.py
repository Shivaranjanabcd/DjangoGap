from django.contrib import admin
from django.urls import path, include
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", include("accounts.urls")),
    path("api/v1/", include("customers.urls")),
    # path("api/v1/auth/login/",TokenObtainPairView.as_view(),name="token_obtain_pair"),
    path(
        "api/v1/auth/token/refresh/", TokenRefreshView.as_view(), name="Token_refresh"
    ),
    path("api/v1/auth/", include("account_api.urls")),
    path("api/v1/", include("policies.urls")),
    path("api/v1/", include("certificates.urls")),
    path(
        "api/v1/ai/",
        include("ai_assistant.urls"),
    ),
]
