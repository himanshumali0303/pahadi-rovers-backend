from django.contrib.admin import AdminSite


class OwnerAdminSite(AdminSite):
    site_header = "Pahadi Rover owner administration"
    site_title = "Pahadi Rover Admin"
    index_title = "Business content"

    def has_permission(self, request):
        user = request.user
        return bool(user.is_active and user.is_staff and user.is_superuser)


owner_admin_site = OwnerAdminSite(name="admin")