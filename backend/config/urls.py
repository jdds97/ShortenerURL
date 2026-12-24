from django.contrib import admin
from django.urls import include, path

from api.views import follow

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/", include("api.urls")),
    path("<str:code>/", follow, name="follow"),
]
