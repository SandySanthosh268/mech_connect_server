from rest_framework.permissions import BasePermission


class IsAdmin(BasePermission):
    def has_permission(self, request, view):
        return request.user and request.user.role == 'ROLE_ADMIN'


class IsMechanic(BasePermission):
    def has_permission(self, request, view):
        return request.user and request.user.role == 'ROLE_MECHANIC'


class IsCustomer(BasePermission):
    def has_permission(self, request, view):
        return request.user and request.user.role == 'ROLE_CUSTOMER'
