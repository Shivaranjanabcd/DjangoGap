from rest_framework import serializers
from .models import CertificateRequest, Certificate
from policies.models import Policy


class CertificateRequestSerializer(serializers.ModelSerializer):
    policy = serializers.CharField(source="policy.policy", read_only=True)
    requested_by_email = serializers.EmailField(
        source="requested_by.email", read_only=True
    )
    approved_by_email = serializers.EmailField(
        source="approved_by.email", read_only=True
    )

    class Meta:
        model = CertificateRequest
        fields = [
            "id",
            "policy",
            "certificate_holder",
            "approved_by_email",
            "requested_by",
            "requested_by_email",
            "status",
            "approved_by",
            "approved_at",
            "rejection_reason",
            "created_at",
            "updated_at",
        ]
        read_only_fields = [
            "id",
            "policy",
            "approved_by_email",
        ]

    def validate_policy(self, policy):
        request = self.context["request"]
        user = request.user
        if policy.organization != user.organization:
            raise serializers.ValidationError(
                " You can't create a certificate request for this policy"
            )
        return policy


class CertificateSerializer(serializers.ModelSerializer):

    issued_by_email = serializers.EmailField(source="issued_by.email", read_only=True)

    class Meta:
        model = Certificate
        fields = [
            "id",
            "certificate_number",
            "certificate_request",
            "policy",
            "issued_by",
            "issued_by_email",
            "issued_at",
            "status",
            "created_at",
        ]
