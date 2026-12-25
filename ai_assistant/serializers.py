from rest_framework import serializers


class ChatRequestSerializer(serializers.Serializer):

    message = serializers.CharField(
        required=True,
        allow_blank=False,
        trim_whitespace=True,
        max_length=10000,
    )


class TokenUsageSerializer(serializers.Serializer):

    estimated_input_tokens = serializers.IntegerField(
        allow_null=True
    )

    input_tokens = serializers.IntegerField(
        allow_null=True
    )

    output_tokens = serializers.IntegerField(
        allow_null=True
    )

    total_tokens = serializers.IntegerField(
        allow_null=True
    )


class ChatResponseSerializer(serializers.Serializer):

    message = serializers.CharField()

    provider = serializers.CharField()

    model = serializers.CharField(
        allow_null=True
    )

    usage = TokenUsageSerializer()

    response_time_ms = serializers.FloatField()


class PolicyExtractionRequestSerializer(
    serializers.Serializer
):

    document_text = serializers.CharField(
        required=True,
        allow_blank=False,
        trim_whitespace=True,
        max_length=30000,
    )


class PolicyExtractedDataSerializer(
    serializers.Serializer
):

    policy_number = serializers.CharField(
        allow_null=True
    )

    policyholder_name = serializers.CharField(
        allow_null=True
    )

    policy_type = serializers.CharField(
        allow_null=True
    )

    coverage_amount = serializers.CharField(
        allow_null=True
    )

    currency = serializers.CharField(
        allow_null=True
    )

    effective_date = serializers.CharField(
        allow_null=True
    )

    expiry_date = serializers.CharField(
        allow_null=True
    )

    coverage_details = serializers.ListField(
        child=serializers.CharField()
    )

    exclusions = serializers.ListField(
        child=serializers.CharField()
    )


class PolicyExtractionResponseSerializer(
    serializers.Serializer
):

    extracted_data = PolicyExtractedDataSerializer()

    extraction_status = serializers.ChoiceField(
        choices=["COMPLETE", "INCOMPLETE"]
    )

    requires_review = serializers.BooleanField()

    missing_fields = serializers.ListField(
        child=serializers.CharField()
    )

    warnings = serializers.ListField(
        child=serializers.CharField()
    )

    provider = serializers.CharField()

    model = serializers.CharField(
        allow_null=True
    )

    usage = TokenUsageSerializer()

    response_time_ms = serializers.FloatField()