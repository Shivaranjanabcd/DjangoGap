from django.contrib.auth import authenticate, get_user_model
from rest_framework import serializers
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.exceptions import TokenError
from .security import *


class LoginSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField(
        write_only=True
    )

    def validate(self, attrs):
        email = attrs["email"]
        password = attrs["password"]

        user = authenticate(
            username=email,
            password=password,
        )
        print(f'serializer - {user}')

        # if user is None:
        #     raise serializers.ValidationError(
        #         "Invalid email or password."
        #     )
        if not user:
            from accounts.models import User
            existing_user = User.objects.filter(email=email).first()
            print(existing_user)
            
            if existing_user:
                if not is_account_locked(existing_user):
                    record_failed_login(existing_user)
                raise serializers.ValidationError(
                "Invalid email or password."
            )

        if is_account_locked(user):
            raise serializers.ValidationError(
                "Invalid email or password. fromserializer"
            )
        # if not user.is_active:
        #     raise serializers.ValidationError(
        #         "User account is inactive."
        #     )
        reset_login_attempts(user) 
        refresh = RefreshToken.for_user(user)

        attrs["user"] = user
        attrs["refresh"] = str(refresh)
        attrs["access"] = str(refresh.access_token)

        return attrs
    
class LogoutSerializer(serializers.Serializer):
    refresh = serializers.CharField()
    
    def validate(self,attrs):
        self.token = attrs["refresh"]
        
        try:
            RefreshToken(self.token)
        except TokenError:
            raise serializers.ValidationError("Token already expried!")
        return attrs
    def save(self, *kwargs):
        try:
            token = RefreshToken(self.token)
            token.blacklist()
        except TokenError:
            raise serializers.ValidationError("Token already expired or balaclisted!")




from django.contrib.auth import password_validation
from django.core.exceptions import ValidationError

class ChangePasswordSerializer(serializers.Serializer):
    new_password = serializers.CharField(write_only = True)
    confirm_password = serializers.CharField(write_only=True)
    current_password = serializers.CharField(write_only=True)
    
    def validate(self,attrs):
        user = self.context['request'].user
        
        if not user.check_password(attrs["current_password"]):  #chek_password is used to verify the old password, but "if user.password == current_password" never do bcz passwords are hashed when we check str with hash its false, hence we need to use check_password()
            raise serializers.ValidationError("Current password is incorrect")
        
        if attrs["new_password"] != attrs["confirm_password"]:
            raise serializers.ValidationError("new password and current password are not identical")
        
        
        try:
            password_validation.validate_password(attrs['new_password'],user)
        except ValidationError as exc:
            raise serializers.ValidationError({"new_password":list(exc.messages)})
        
        
        return attrs
            

class ForgotPasswordSerializer(serializers.Serializer):
    
    email = serializers.CharField()

User = get_user_model()
from django.contrib.auth.tokens import default_token_generator
class ResetPasswordSerializer(serializers.Serializer):
    email = serializers.EmailField()

    token = serializers.CharField(
        write_only=True
    )

    new_password = serializers.CharField(
        write_only=True
    )

    confirm_password = serializers.CharField(
        write_only=True
    )
    
    def validate(self, attrs):
        email = attrs['email']
        token = attrs['token']
        new_password = attrs['new_password']
        confirm_password = attrs['confirm_password']
        
        user = User.objects.filter(email=email).first()
        if not user:
            raise serializers.ValidationError("Invalid password request")
        if not default_token_generator.check_token(user,token):
            raise serializers.ValidationError("Invalid password request")
        
        if new_password != confirm_password:
            raise serializers.ValidationError({
                "confirm_password":
                    "Passwords do not match."
            })
        try:
            password_validation.validate_password(
                new_password,
                user
            )

        except ValidationError as exc:
            raise serializers.ValidationError({
                "new_password": list(exc.messages)
            })

        attrs["user"] = user

        return attrs
            