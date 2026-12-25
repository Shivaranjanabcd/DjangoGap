from rest_framework.permissions import BasePermission


class CanAccessAIAssistant(BasePermission):

    message = (
        "You do not have permission to access "
        "the AI assistant."
    )

    allowed_roles = {
        "ADMIN",
        "UNDERWRITER",
        "AGENT",
    }

    def has_permission(self, request, view):

        user = request.user

        if not user or not user.is_authenticated:
            return False

        if not user.is_active:
            return False

        if not user.organization_id:
            return False

        return user.role in self.allowed_roles