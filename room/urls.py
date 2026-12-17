from django.urls import path

from .views import (RoomListCreateView, RoomDetailView, RoomFacilityListCreateView, RoomImageListCreateView,)


urlpatterns = [
    # Rooms
    path(
        "rooms/",
        RoomListCreateView.as_view(),
        name="room-list-create"
    ),

    path(
        "rooms/<slug:slug>/",
        RoomDetailView.as_view(),
        name="room-detail"
    ),

    # Room Facilities
    path(
        "rooms/<int:room_id>/facilities/",
        RoomFacilityListCreateView.as_view(),
        name="room-facility-list-create"
    ),

    path(
        "rooms/<int:room_id>/facilities/<int:facility_id>/",
        RoomFacilityListCreateView.as_view(),
        name="room-facility-detail"
    ),

    # Room Images
    path(
        "rooms/<int:room_id>/images/",
        RoomImageListCreateView.as_view(),
        name="room-image-list-create"
    ),

    path(
        "rooms/<int:room_id>/images/<int:image_id>/",
        RoomImageListCreateView.as_view(),
        name="room-image-detail"
    ),
]