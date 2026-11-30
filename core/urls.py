from django.urls import path

from . import views

app_name = "core"

urlpatterns = [
    path("", views.dashboard, name="dashboard"),
    path("guias/", views.guide_list, name="guide_list"),
    path("guias/<slug:slug>/", views.guide_detail, name="guide_detail"),
    path("directorio/", views.directory, name="directory"),
    path("offline/", views.offline, name="offline"),
    path("sin-conexion/", views.offline_fallback, name="offline_fallback"),
    path("api/search-index/", views.search_index, name="search_index"),
    path("api/offline-manifest/", views.offline_manifest, name="offline_manifest"),
    path("sw.js", views.service_worker, name="service_worker"),
    path("manifest.webmanifest", views.web_manifest, name="web_manifest"),
]
