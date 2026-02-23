from django.urls import path
from . import views

urlpatterns = [
    path('categories/', views.CategoryListCreateView.as_view()),
    path('categories/<int:pk>/', views.CategoryDetailView.as_view()),
    path('tickets/', views.TicketListCreateView.as_view()),
    path('tickets/stats/', views.ticket_stats),
    path('tickets/<int:pk>/', views.TicketDetailView.as_view()),
    path('tickets/<int:pk>/status/', views.ticket_status_update),
    path('tickets/<int:pk>/assign/', views.ticket_assign),
    path('tickets/<int:pk>/category/', views.ticket_category_update),
    path('tickets/<int:pk>/history/', views.ticket_history),
    path('dashboard/user/', views.dashboard_user),
    path('dashboard/support/', views.dashboard_support),
    path('dashboard/admin/', views.dashboard_admin),
]
