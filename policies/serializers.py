from rest_framework import serializers
from .models import Policy
from django.utils import timezone

class PolicySerializer(serializers.ModelSerializer):
    class Meta:
        model = Policy
        fields = "__all__"
        
        read_only_fields = [
            "id",
            "organization",
            "created_at",
            "updated_at",
        ]
    
    def validate(self, attrs):
        start_date = attrs.get('effective_date')
        expire_date = attrs.get('expire_date')
        if start_date > expire_date:
            raise serializers.ValidationError("Policy start date must before expire date")
        
        if expire_date < timezone.now():
            raise serializers.ValidationError("policy got expired!")
        return attrs