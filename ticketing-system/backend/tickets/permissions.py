from rest_framework import permissions


class TicketPermission(permissions.BasePermission):
    """
    - User: own tickets only (read + create)
    - Support: assigned tickets only (read + update status)
    - Admin: all
    """

    def has_permission(self, request, view):
        if not request.user.is_authenticated:
            return False
        # view.action exists on ViewSets; for generics use request method
        action = getattr(view, 'action', None)
        if action is None and request.method == 'POST':
            action = 'create'
        if action == 'create':
            return request.user.role == 'User'
        return True

    def has_object_permission(self, request, view, obj):
        if request.user.role == 'Admin':
            return True
        if request.user.role == 'User':
            return obj.created_by_id == request.user.id
        if request.user.role == 'Support':
            return obj.assigned_to_id == request.user.id
        return False


class TicketListQuerysetMixin:
    def get_queryset(self):
        qs = super().get_queryset()
        user = self.request.user
        if user.role == 'Admin':
            return qs
        if user.role == 'Support':
            return qs.filter(assigned_to=user)
        return qs.filter(created_by=user)
