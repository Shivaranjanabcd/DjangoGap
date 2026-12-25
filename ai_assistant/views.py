from django.shortcuts import render

# Create your views here.
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework import status

from ai_assistant.serializers import (
    ChatRequestSerializer,
    ChatResponseSerializer,
    PolicyExtractionResponseSerializer, PolicyExtractionRequestSerializer
)

from ai_assistant.permissions import (
    CanAccessAIAssistant,
)

from ai_assistant.throttles import (
    AIChatUserThrottle,
    AIChatOrganizationThrottle,
    AIExtractionUserThrottle,
    AIExtractionOrganizationThrottle,
)

from ai_assistant.services.llm_service import (
    generate_response,
)

from ai_assistant.exceptions import (
    AIContextLimitError,
    AIConfigurationError,
    AIProviderError,
    AIInvalidResponseError,
    AIStructuredOutputError
)


from ai_assistant.services.extraction_service import extract_policy_information


class AIChatView(APIView):

    permission_classes = [
        IsAuthenticated,
        CanAccessAIAssistant,
    ]

    throttle_classes = [
        AIChatUserThrottle,
        AIChatOrganizationThrottle,
    ]

    def post(self, request):

        serializer = ChatRequestSerializer(
            data=request.data
        )

        serializer.is_valid(
            raise_exception=True
        )

        user = request.user

        try:

            result = generate_response(
                message=serializer.validated_data[
                    "message"
                ],
                user_id=user.pk,
                organization_id=user.organization_id,
            )

        except AIContextLimitError:

            return Response(
                {
                    "code": "AI_CONTEXT_LIMIT",
                    "detail": (
                        "Your message exceeds the "
                        "supported AI context limit."
                    ),
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        except AIConfigurationError:

            return Response(
                {
                    "code": "AI_CONFIGURATION_ERROR",
                    "detail": (
                        "The AI service is currently "
                        "unavailable."
                    ),
                },
                status=status.HTTP_503_SERVICE_UNAVAILABLE,
            )

        except AIProviderError:

            return Response(
                {
                    "code": "AI_PROVIDER_ERROR",
                    "detail": (
                        "Unable to generate an AI response. "
                        "Please try again later."
                    ),
                },
                status=status.HTTP_502_BAD_GATEWAY,
            )

        except AIInvalidResponseError:

            return Response(
                {
                    "code": "AI_INVALID_RESPONSE",
                    "detail": (
                        "The AI service returned "
                        "an invalid response."
                    ),
                },
                status=status.HTTP_502_BAD_GATEWAY,
            )

        response_serializer = ChatResponseSerializer(
            instance=result
        )

        return Response(
            response_serializer.data,
            status=status.HTTP_200_OK,
        )


#step 29.2 with_Structure_output()

class PolicyExtractionView(APIView):

    permission_classes = [
        IsAuthenticated,
        CanAccessAIAssistant,
    ]

    throttle_classes = [
        AIExtractionUserThrottle,
        AIExtractionOrganizationThrottle,
    ]

    def post(self, request):

        serializer = PolicyExtractionRequestSerializer(
            data=request.data
        )

        serializer.is_valid(
            raise_exception=True
        )

        user = request.user

        try:

            result = extract_policy_information(
                document_text=serializer.validated_data[
                    "document_text"
                ],
                user_id=user.pk,
                organization_id=user.organization_id,
            )

        except AIContextLimitError:

            return Response(
                {
                    "code": "AI_CONTEXT_LIMIT",
                    "detail": (
                        "Document exceeds the supported "
                        "AI context limit."
                    ),
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        except AIConfigurationError:

            return Response(
                {
                    "code": "AI_CONFIGURATION_ERROR",
                    "detail": (
                        "The extraction service is "
                        "currently unavailable."
                    ),
                },
                status=status.HTTP_503_SERVICE_UNAVAILABLE,
            )

        except AIStructuredOutputError:

            return Response(
                {
                    "code": "AI_STRUCTURED_OUTPUT_ERROR",
                    "detail": (
                        "AI could not produce valid "
                        "structured policy information."
                    ),
                },
                status=status.HTTP_502_BAD_GATEWAY,
            )

        except AIInvalidResponseError:

            return Response(
                {
                    "code": "AI_INVALID_RESPONSE",
                    "detail": (
                        "AI returned an invalid response."
                    ),
                },
                status=status.HTTP_502_BAD_GATEWAY,
            )

        except AIProviderError:

            return Response(
                {
                    "code": "AI_PROVIDER_ERROR",
                    "detail": (
                        "Unable to extract policy information."
                    ),
                },
                status=status.HTTP_502_BAD_GATEWAY,
            )

        response_serializer = (
            PolicyExtractionResponseSerializer(
                instance=result
            )
        )

        return Response(
            response_serializer.data,
            status=status.HTTP_200_OK,
        )