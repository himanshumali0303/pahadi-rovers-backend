from django.contrib import admin
from account.admin_site import owner_admin_site
from .models import CafeCategory, CafeImage, CafeMenuItem


class CafeMenuItemInline(admin.TabularInline):
	model = CafeMenuItem
	extra = 0
	show_change_link = True


class CafeImageInline(admin.TabularInline):
	model = CafeImage
	extra = 0
	fields = ("image", "alt_text", "is_primary")


@admin.register(CafeCategory, site=owner_admin_site)
class CafeCategoryAdmin(admin.ModelAdmin):
	list_display = ("name", "is_active", "updated_at")
	list_filter = ("is_active",)
	search_fields = ("name", "blurb")
	inlines = (CafeMenuItemInline,)


@admin.register(CafeMenuItem, site=owner_admin_site)
class CafeMenuItemAdmin(admin.ModelAdmin):
	list_display = ("name", "category", "price", "is_available", "updated_at")
	list_filter = ("is_available", "category")
	search_fields = ("name", "description", "category__name")
	list_select_related = ("category",)
	inlines = (CafeImageInline,)
