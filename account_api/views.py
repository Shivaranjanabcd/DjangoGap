from rest_framework import status
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from .serializers import LoginSerializer, LogoutSerializer, ChangePasswordSerializer,ForgotPasswordSerializer, ResetPasswordSerializer
from .throttles import LoginThrottling

class LoginView(APIView):

    permission_classes = [AllowAny]
    throttle_classes = [LoginThrottling]
    
    def post(self, request):
        serializer = LoginSerializer(
            data=request.data
        )

        serializer.is_valid(raise_exception=True)

        user = serializer.validated_data["user"]
        print(f'views - {user}')

        return Response(
            {
                "access": serializer.validated_data["access"],
                "refresh": serializer.validated_data["refresh"],
                "user": {
                    "id": user.id,
                    "email": user.email,
                    "role": user.role,
                    "organization": user.organization_id,
                },
            },
            status=status.HTTP_200_OK,
        )

from rest_framework.permissions import IsAuthenticated
class LogoutAPIView(APIView):
    
    permission_classes = [IsAuthenticated]
    
    def post(self,request):
        serializer = LogoutSerializer(data = request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(
            {"details":"LogOut Sucessfull!"},status=status.HTTP_200_OK
        )
    
    
from django.contrib.auth import update_session_auth_hash    
from rest_framework_simplejwt.tokens import RefreshToken
class ChangePassword(APIView):
    permission_classes = [IsAuthenticated]
    
    def post(self,request):
        
        serializer = ChangePasswordSerializer(data=request.data,
                                              context={"request":request})
        serializer.is_valid(raise_exception=True)
        user = request.user
        user.set_password(  #is used to storte ther new password safely. similar to user.check_password()
            serializer.validated_data['new_password']
        )
        user.save(
            update_fields = ["password"]
        )
        
        
        return Response(
            {"details":"password changed sucessfully"},status=status.HTTP_200_OK
        )

from django.contrib.auth import get_user_model
from django.contrib.auth.tokens import default_token_generator
class ForgotPassword(APIView):
    permission_classes = [AllowAny]
    
    
    def post(self,request):
        User = get_user_model()
        serializer = ForgotPasswordSerializer(data=request.data)
        serializer.is_valid(
            raise_exception=True
            )
        email = serializer.validated_data["email"]
        
        user = User.objects.filter(email=email).first()
        if user:
            token = default_token_generator.make_token(user)
            print(f"PASSWORD REST TOKEN:{token}")
        return Response(
            {
                "detail": (
                    "If an account exists for this email, "
                    "a password reset link has been sent."
                )
            },
            status=status.HTTP_200_OK
        )


class ResetPasswordView(APIView):

    permission_classes = [AllowAny]

    def post(self, request):

        serializer = ResetPasswordSerializer(
            data=request.data
        )

        serializer.is_valid(
            raise_exception=True
        )

        user = serializer.validated_data["user"]

        user.set_password(
            serializer.validated_data["new_password"]
        )

        user.save(
            update_fields=["password"]
        )

        return Response(
            {
                "detail": "Password has been reset successfully."
            },
            status=status.HTTP_200_OK
        )