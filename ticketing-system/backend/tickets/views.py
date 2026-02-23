from django.utils import timezone
from rest_framework import status, generics
from rest_framework.exceptions import PermissionDenied
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend
from django.db.models import Count, Q

from accounts.models import User
from accounts.permissions import IsAdmin
from .models import Category, Ticket, TicketHistory
from .serializers import (
    CategorySerializer,
    TicketSerializer,
    TicketCreateSerializer,
    TicketUpdateSerializer,
    TicketStatusUpdateSerializer,
    TicketAssignSerializer,
    TicketCategorySerializer,
    TicketHistorySerializer,
)
from .permissions import TicketPermission, TicketListQuerysetMixin
from .utils import log_ticket_action


# ---------- Categories (Admin only) ----------
class CategoryListCreateView(generics.ListCreateAPIView):
    permission_classes = [IsAdmin]
    queryset = Category.objects.all().order_by('name')
    serializer_class = CategorySerializer

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)


class CategoryDetailView(generics.RetrieveUpdateDestroyAPIView):
    permission_classes = [IsAdmin]
    queryset = Category.objects.all()
    serializer_class = CategorySerializer


# ---------- Tickets ----------
class TicketListCreateView(TicketListQuerysetMixin, generics.ListCreateAPIView):
    permission_classes = [IsAuthenticated, TicketPermission]
    queryset = Ticket.objects.select_related('created_by', 'assigned_to', 'category').all()
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['status', 'priority', 'category', 'assigned_to']

    def get_serializer_class(self):
        if self.request.method == 'POST':
            return TicketCreateSerializer
        return TicketSerializer

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        ticket = serializer.save()
        log_ticket_action(ticket, request.user, TicketHistory.Action.CREATED)
        return Response(
            TicketSerializer(ticket).data,
            status=status.HTTP_201_CREATED
        )


class TicketDetailView(TicketListQuerysetMixin, generics.RetrieveUpdateDestroyAPIView):
    permission_classes = [IsAuthenticated, TicketPermission]
    queryset = Ticket.objects.select_related('created_by', 'assigned_to', 'category').all()
    serializer_class = TicketSerializer

    def get_serializer_class(self):
        if self.request.method in ('PUT', 'PATCH'):
            return TicketUpdateSerializer
        return TicketSerializer

    def perform_update(self, serializer):
        ticket = serializer.instance
        user = self.request.user
        if user.role == 'User' and ticket.status != Ticket.Status.OPEN:
            raise PermissionDenied('You can only edit tickets that are still Open.')
        serializer.save()

    def perform_destroy(self, instance):
        user = self.request.user
        if user.role == 'User' and instance.status != Ticket.Status.OPEN:
            raise PermissionDenied('You can only delete tickets that are still Open.')
        instance.delete()


@api_view(['PATCH'])
@permission_classes([IsAuthenticated])
def ticket_status_update(request, pk):
    try:
        ticket = Ticket.objects.get(pk=pk)
    except Ticket.DoesNotExist:
        return Response({'detail': 'Not found.'}, status=status.HTTP_404_NOT_FOUND)
    if request.user.role == 'User':
        return Response({'detail': 'You do not have permission.'}, status=status.HTTP_403_FORBIDDEN)
    if request.user.role == 'Support' and ticket.assigned_to_id != request.user.id:
        return Response({'detail': 'You can only update tickets assigned to you.'}, status=status.HTTP_403_FORBIDDEN)
    serializer = TicketStatusUpdateSerializer(data=request.data, partial=True)
    serializer.is_valid(raise_exception=True)
    old_status = ticket.status
    ticket.status = serializer.validated_data['status']
    if ticket.status == Ticket.Status.RESOLVED:
        ticket.resolved_at = timezone.now()
    ticket.save()
    log_ticket_action(
        ticket, request.user, TicketHistory.Action.STATUS_CHANGED,
        field_name='status', old_value=old_status, new_value=ticket.status
    )
    return Response(TicketSerializer(ticket).data)


@api_view(['PATCH'])
@permission_classes([IsAdmin])
def ticket_assign(request, pk):
    try:
        ticket = Ticket.objects.get(pk=pk)
    except Ticket.DoesNotExist:
        return Response({'detail': 'Not found.'}, status=status.HTTP_404_NOT_FOUND)
    serializer = TicketAssignSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    agent = User.objects.get(pk=serializer.validated_data['assigned_to_id'])
    old_agent = ticket.assigned_to
    ticket.assigned_to = agent
    ticket.assigned_by = request.user
    ticket.assigned_at = timezone.now()
    ticket.save()
    log_ticket_action(
        ticket, request.user, TicketHistory.Action.ASSIGNED,
        field_name='assigned_to',
        old_value=old_agent.username if old_agent else None,
        new_value=agent.username
    )
    return Response(TicketSerializer(ticket).data)


@api_view(['PATCH'])
@permission_classes([IsAdmin])
def ticket_category_update(request, pk):
    try:
        ticket = Ticket.objects.get(pk=pk)
    except Ticket.DoesNotExist:
        return Response({'detail': 'Not found.'}, status=status.HTTP_404_NOT_FOUND)
    serializer = TicketCategorySerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    old_cat = ticket.category
    cat_id = serializer.validated_data.get('category_id')
    new_cat = Category.objects.get(pk=cat_id) if cat_id else None
    ticket.category_id = cat_id
    ticket.save()
    log_ticket_action(
        ticket, request.user, TicketHistory.Action.CATEGORIZED,
        field_name='category',
        old_value=old_cat.name if old_cat else None,
        new_value=new_cat.name if new_cat else None
    )
    return Response(TicketSerializer(ticket).data)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def ticket_stats(request):
    user = request.user
    if user.role == 'Admin':
        stats = {
            'total': Ticket.objects.count(),
            'open': Ticket.objects.filter(status=Ticket.Status.OPEN).count(),
            'in_progress': Ticket.objects.filter(status=Ticket.Status.IN_PROGRESS).count(),
            'resolved': Ticket.objects.filter(status=Ticket.Status.RESOLVED).count(),
            'unassigned': Ticket.objects.filter(assigned_to__isnull=True).exclude(status=Ticket.Status.RESOLVED).count(),
        }
        return Response(stats)
    if user.role == 'Support':
        qs = Ticket.objects.filter(assigned_to=user)
        stats = {
            'total': qs.count(),
            'open': qs.filter(status=Ticket.Status.OPEN).count(),
            'in_progress': qs.filter(status=Ticket.Status.IN_PROGRESS).count(),
            'resolved': qs.filter(status=Ticket.Status.RESOLVED).count(),
        }
        return Response(stats)
    qs = Ticket.objects.filter(created_by=user)
    stats = {
        'total': qs.count(),
        'open': qs.filter(status=Ticket.Status.OPEN).count(),
        'in_progress': qs.filter(status=Ticket.Status.IN_PROGRESS).count(),
        'resolved': qs.filter(status=Ticket.Status.RESOLVED).count(),
    }
    return Response(stats)


# ---------- Dashboard ----------
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def dashboard_user(request):
    if request.user.role != 'User':
        return Response({'detail': 'Forbidden.'}, status=status.HTTP_403_FORBIDDEN)
    qs = Ticket.objects.filter(created_by=request.user)
    return Response({
        'total': qs.count(),
        'open': qs.filter(status=Ticket.Status.OPEN).count(),
        'in_progress': qs.filter(status=Ticket.Status.IN_PROGRESS).count(),
        'resolved': qs.filter(status=Ticket.Status.RESOLVED).count(),
    })


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def dashboard_support(request):
    if request.user.role != 'Support':
        return Response({'detail': 'Forbidden.'}, status=status.HTTP_403_FORBIDDEN)
    qs = Ticket.objects.filter(assigned_to=request.user)
    return Response({
        'total': qs.count(),
        'open': qs.filter(status=Ticket.Status.OPEN).count(),
        'in_progress': qs.filter(status=Ticket.Status.IN_PROGRESS).count(),
        'resolved': qs.filter(status=Ticket.Status.RESOLVED).count(),
    })


@api_view(['GET'])
@permission_classes([IsAdmin])
def dashboard_admin(request):
    unassigned = Ticket.objects.filter(assigned_to__isnull=True).exclude(status=Ticket.Status.RESOLVED).count()
    workload = list(
        User.objects.filter(role=User.Role.SUPPORT, is_active=True)
        .annotate(
            open_count=Count('assigned_tickets', filter=Q(assigned_tickets__status=Ticket.Status.OPEN)),
            in_progress_count=Count('assigned_tickets', filter=Q(assigned_tickets__status=Ticket.Status.IN_PROGRESS)),
            resolved_count=Count('assigned_tickets', filter=Q(assigned_tickets__status=Ticket.Status.RESOLVED)),
        )
        .values('id', 'username', 'open_count', 'in_progress_count', 'resolved_count')
    )
    by_priority = {
        Ticket.Priority.LOW: Ticket.objects.filter(priority=Ticket.Priority.LOW).count(),
        Ticket.Priority.MEDIUM: Ticket.objects.filter(priority=Ticket.Priority.MEDIUM).count(),
        Ticket.Priority.HIGH: Ticket.objects.filter(priority=Ticket.Priority.HIGH).count(),
    }
    by_category = list(
        Category.objects.annotate(ticket_count=Count('tickets')).values('id', 'name', 'ticket_count')
    )
    uncategorized = Ticket.objects.filter(category__isnull=True).count()
    if uncategorized > 0:
        by_category.append({'id': None, 'name': 'Uncategorized', 'ticket_count': uncategorized})
    return Response({
        'total_tickets': Ticket.objects.count(),
        'open': Ticket.objects.filter(status=Ticket.Status.OPEN).count(),
        'in_progress': Ticket.objects.filter(status=Ticket.Status.IN_PROGRESS).count(),
        'resolved': Ticket.objects.filter(status=Ticket.Status.RESOLVED).count(),
        'unassigned_count': unassigned,
        'agent_workload': workload,
        'by_priority': by_priority,
        'by_category': by_category,
    })


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def ticket_history(request, pk):
    try:
        ticket = Ticket.objects.get(pk=pk)
    except Ticket.DoesNotExist:
        return Response({'detail': 'Not found.'}, status=status.HTTP_404_NOT_FOUND)
    if request.user.role == 'Admin':
        pass
    elif request.user.role == 'Support':
        if ticket.assigned_to_id != request.user.id:
            return Response({'detail': 'Forbidden.'}, status=status.HTTP_403_FORBIDDEN)
    elif ticket.created_by_id != request.user.id:
        return Response({'detail': 'Forbidden.'}, status=status.HTTP_403_FORBIDDEN)
    history = TicketHistory.objects.filter(ticket=ticket).select_related('user').order_by('-timestamp')
    return Response(TicketHistorySerializer(history, many=True).data)
