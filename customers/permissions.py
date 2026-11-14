from rest_framework.permissions import BasePermission, SAFE_METHODS


class CustomerPermission(BasePermission):

    def has_permission(self, request, view):

        if not request.user.is_authenticated:
            return False

        if request.user.organization_id is None:
            return False

        if request.user.role == "ADMIN":
            return True

        if request.user.role == "AGENT":
            return request.method in [
                *SAFE_METHODS,
                "POST",
                "PUT",
                "PATCH",
            ]

        if request.user.role == "UNDERWRITER":
            return request.method in SAFE_METHODS

        if request.user.role == "CUSTOMER":
            return request.method in SAFE_METHODS

        return False