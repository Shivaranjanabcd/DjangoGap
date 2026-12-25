from rest_framework.throttling import UserRateThrottle


class AIChatUserThrottle(UserRateThrottle):

    scope = "ai_chat_user"


class AIChatOrganizationThrottle(UserRateThrottle):

    scope = "ai_chat_organization"

    def get_cache_key(self, request, view):

        user = request.user

        if not user.is_authenticated:
            return None

        organization_id = getattr(
            user,
            "organization_id",
            None,
        )

        if organization_id is None:
            return None

        return self.cache_format % {
            "scope": self.scope,
            "ident": organization_id,
        }


class AIExtractionUserThrottle(
    AIChatUserThrottle
):

    scope = "ai_extraction_user"


class AIExtractionOrganizationThrottle(
    AIChatOrganizationThrottle
):

    scope = "ai_extraction_organization"