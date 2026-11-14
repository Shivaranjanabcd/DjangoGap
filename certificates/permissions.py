from rest_framework.permissions import BasePermission

class CertificateRequestPermission(BasePermission):
    def has_permission(self,request,view):
        user = request.user
        if not user or not user.is_authenticated:
            return False
        if not user.organization:
            return False
        
        role = user.role
        action = view.action
        
        if action in ['list','retrieve']:
            return role in ['ADMIN','UNDERWRITER','AGENT']
        if action=='Create':
            return role in ['ADMIN','AGENT']
        if action=='Submit':
             return role in ['ADMIN','AGENT']
        if action in ["Approve","Reject"]:
            return role in ["ADMIN","UNDERWRITER"]
        
        return False
    
    def has_object_permission(self, request, view, obj):
        user =  request.user
        action = view.action
        role = user.role
        
        if action in ["update","partial_update","destroy","submit",]:
            print("has_object_permission")
            return obj.requested_by.id == user.id
        
        if role == "CUSTOMER":
            return (
                obj.policy.customer.user.id == user.id
            )

        return False