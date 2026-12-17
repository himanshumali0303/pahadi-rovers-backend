from django.urls import path

from .views import (
    CafeCategoryListCreateView,
    CafeCategoryDetailView,
    CafeMenuItemListCreateView,
    CafeMenuItemDetailView,
    CafeMenuItemImageListCreateView,
)


urlpatterns = [

    # Categories
    path(
        "categories/",
        CafeCategoryListCreateView.as_view(),
        name="cafe-category-list-create",
    ),

    path(
        "categories/<int:pk>/",
        CafeCategoryDetailView.as_view(),
        name="cafe-category-detail",
    ),

    # Menu Items
    path(
        "categories/<int:category_id>/items/",
        CafeMenuItemListCreateView.as_view(),
        name="cafe-menu-item-list-create",
    ),

    path(
        "categories/<int:category_id>/items/<int:item_id>/",
        CafeMenuItemDetailView.as_view(),
        name="cafe-menu-item-detail",
    ),

    # Menu Item Images
    path(
        "categories/<int:category_id>/items/<int:item_id>/images/",
        CafeMenuItemImageListCreateView.as_view(),
        name="cafe-menu-item-image-list-create",
    ),

    path(
        "categories/<int:category_id>/items/<int:item_id>/images/<int:image_id>/",
        CafeMenuItemImageListCreateView.as_view(),
        name="cafe-menu-item-image-detail",
    ),

    # Menu Item Images (flat alias)
    path(
        "items/<int:item_id>/images/",
        CafeMenuItemImageListCreateView.as_view(),
        name="cafe-item-image-list-create",
    ),

    path(
        "items/<int:item_id>/images/<int:image_id>/",
        CafeMenuItemImageListCreateView.as_view(),
        name="cafe-item-image-detail",
    ),
]