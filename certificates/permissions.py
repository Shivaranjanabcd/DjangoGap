from rest_framework.permissions import BasePermission


class CertificateRequestPermission(BasePermission):
    def has_permission(self, request, view):
        user = request.user
        if not user or not user.is_authenticated:
            return False
        if not user.organization:
            return False

        role = user.role
        action = view.action

        if action in ["list", "retrieve"]:
            return role in ["ADMIN", "UNDERWRITER", "AGENT"]
        if action == "create":
            return role in ["ADMIN", "AGENT"]
        if action == "submit":
            return role in ["ADMIN", "AGENT"]
        if action in ["approve", "reject", "issue", "generate_pdf"]:
            return role in ["ADMIN", "UNDERWRITER"]

        return False

    def has_object_permission(self, request, view, obj):
        user = request.user
        action = view.action
        role = user.role

        if action in [
            "update",
            "partial_update",
            "destroy",
            "submit",
        ]:

            return obj.requested_by.id == user.id

        # Authorized reviewers can approve, reject or issue
        if action in ["approve", "reject", "issue", "generate_pdf"]:
            return role in ["ADMIN", "UNDERWRITER"]

        # Organization members can retrieve requests.
        # get_queryset() already restricts records to their organization.
        if action == "retrieve":
            return role in ["ADMIN", "UNDERWRITER", "AGENT"]

        return False
