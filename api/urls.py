from django.urls import path, include

urlpatterns = [
    path('', include('room.urls')),
    path('auth/', include('account.urls')),
    path('cafe/', include('cafe.urls')),
    path('gallery/', include('gallery.urls')),
    path("testimonials/", include("testimonial.urls")),
]