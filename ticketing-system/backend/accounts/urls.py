from django.urls import path
from . import views

urlpatterns = [
    path('auth/login/', views.login_view),
    path('auth/logout/', views.logout_view),
    path('auth/register/', views.register_view),
    path('auth/user/', views.current_user_view),
    path('users/', views.UserListView.as_view()),
    path('users/create-support/', views.CreateSupportView.as_view()),
    path('users/<int:pk>/toggle-active/', views.toggle_user_active),
]
