from django.contrib import admin
from account.admin_site import owner_admin_site
from .models import Testimonial


@admin.register(Testimonial, site=owner_admin_site)
class TestimonialAdmin(admin.ModelAdmin):
	list_display = ("user", "rating", "is_active", "created_at")
	list_filter = ("is_active", "rating", "created_at")
	search_fields = ("message", "user__username", "user__email", "user__first_name", "user__last_name")
	list_select_related = ("user",)
