"""Root URL configuration."""

from django.conf import settings
from django.contrib import admin
from django.http import FileResponse, HttpResponse, JsonResponse
from django.urls import include, path, re_path


def spa_index(request) -> HttpResponse:
    """Serve the built React index.html for client-side routes."""
    index_path = settings.FRONTEND_DIST_DIR / "index.html"
    if not index_path.is_file():
        return JsonResponse(
            {"detail": "Frontend build not found. Run npm run build in src/frontend."},
            status=404,
        )
    return FileResponse(index_path.open("rb"), content_type="text/html; charset=utf-8")


urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/", include("apps.core.urls")),
    path("api/", include("apps.accounts.urls")),
    path("api/", include("apps.books.urls")),
    path("api/", include("apps.rentals.urls")),
    path("api/", include("apps.payments.urls")),
    path("api/", include("apps.reports.urls")),
    re_path(r"^(?!api(?:/|$)|admin(?:/|$)|static(?:/|$)).*$", spa_index, name="spa-index"),
]
