from django.contrib import admin
from account.admin_site import owner_admin_site
from .models import GalleryImage


@admin.register(GalleryImage, site=owner_admin_site)
class GalleryImageAdmin(admin.ModelAdmin):
	list_display = ("title", "category", "is_active", "updated_at")
	list_filter = ("is_active", "category")
	search_fields = ("title", "description", "category")
