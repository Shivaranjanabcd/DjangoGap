from .views import LoginView, LogoutAPIView, ChangePassword, ForgotPassword, ResetPasswordView
from django.urls import path


urlpatterns = [

    path("login/",LoginView.as_view(),name="login"),
    path("logout/",LogoutAPIView.as_view(), name="logout"),
    path("changepass/",ChangePassword.as_view(), name = "changepass"),
    path("forgotpass/",ForgotPassword.as_view(), name='forgotpass'),
    path("resetpass/",ResetPasswordView.as_view(), name='resetpass')
]