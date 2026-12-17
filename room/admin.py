from django.contrib import admin
from account.admin_site import owner_admin_site
from .models import Room, RoomFacility, RoomImage


class RoomFacilityInline(admin.TabularInline):
	model = RoomFacility
	extra = 0


class RoomImageInline(admin.TabularInline):
	model = RoomImage
	extra = 0
	fields = ("image", "alt_text", "is_primary")


@admin.register(Room, site=owner_admin_site)
class RoomAdmin(admin.ModelAdmin):
	list_display = ("name", "slug", "max_guests", "price", "is_active")
	list_filter = ("is_active",)
	search_fields = ("name", "slug", "short_description", "long_description")
	inlines = (RoomFacilityInline, RoomImageInline)
