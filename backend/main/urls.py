from django.contrib import admin
from django.db import connection
from django.http import JsonResponse
from django.urls import include, path
from drf_spectacular.views import (
    SpectacularAPIView,
    SpectacularRedocView,
    SpectacularSwaggerView,
)

def health(request):
    """Lightweight liveness probe for keep-alive pings. Deliberately does NOT touch the
    database, so pinging it never wakes the (scale-to-zero) Neon compute."""
    return JsonResponse({'status': 'ok'})


def health_db(request):
    """Readiness probe: verifies the database connection (use manually, not for pings)."""
    try:
        with connection.cursor() as cur:
            cur.execute('SELECT 1')
        return JsonResponse({'status': 'ok', 'database': 'up'})
    except Exception as exc:  # pragma: no cover
        return JsonResponse({'status': 'error', 'database': 'down', 'detail': type(exc).__name__}, status=503)


urlpatterns = [
    path('api/health/', health, name='health'),
    path('api/health/db/', health_db, name='health-db'),
    path('admin/', admin.site.urls),
    path('api/schema/', SpectacularAPIView.as_view(), name='schema'),
    path('api/docs/', SpectacularSwaggerView.as_view(url_name='schema'), name='swagger-ui'),
    path('api/redoc/', SpectacularRedocView.as_view(url_name='schema'), name='redoc'),
    path('api/accounts/', include('accounts.urls')),
    path('api/catalog/', include('catalog.urls')),
    path('api/orders/', include('orders.urls')),
    path('api/kb/', include('kb.urls')),
    path('api/chatbot/', include('chatbot.urls')),
]
