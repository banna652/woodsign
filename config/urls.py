from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path


handler404 = "catalog.views.not_found"

urlpatterns = [
    path("django-admin/", admin.site.urls),
    path("manage/", include("dashboard.urls")),
    path("", include("catalog.urls")),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
