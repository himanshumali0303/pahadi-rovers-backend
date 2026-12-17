from django.urls import path

from .views import (
    GalleryImageListCreateView,
    GalleryImageDetailView,
)


urlpatterns = [
    path(
        "",
        GalleryImageListCreateView.as_view(),
        name="gallery-list-create"
    ),
    path(
        "<int:pk>/",
        GalleryImageDetailView.as_view(),
        name="gallery-detail"
    ),
]