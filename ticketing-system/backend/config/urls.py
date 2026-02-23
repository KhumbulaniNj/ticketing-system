"""
URL configuration for ticketing system.
"""
from django.contrib import admin
from django.urls import path, include
from django.views.decorators.http import require_GET
from django.views.decorators.csrf import ensure_csrf_cookie
from django.http import JsonResponse


@require_GET
@ensure_csrf_cookie
def get_csrf(request):
    return JsonResponse({'detail': 'CSRF cookie set'})


urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/csrf/', get_csrf),
    path('api/', include('accounts.urls')),
    path('api/', include('tickets.urls')),
]
