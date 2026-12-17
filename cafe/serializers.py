from rest_framework import serializers

from .models import CafeCategory, CafeImage, CafeMenuItem


class CafeImageSerializer(serializers.ModelSerializer):

    class Meta:
        model = CafeImage

        fields = [
            "id",
            "image",
            "alt_text",
            "is_primary",
        ]


class CafeMenuItemSerializer(serializers.ModelSerializer):

    images = CafeImageSerializer(
        many=True,
        read_only=True
    )

    class Meta:
        model = CafeMenuItem

        fields = [
            "id",
            "name",
            "description",
            "price",
            "tags",
            "is_available",
            "images",
            "created_at",
            "updated_at",
        ]


class CafeCategorySerializer(serializers.ModelSerializer):

    items = serializers.SerializerMethodField()

    def get_items(self, obj):
        items = obj.items.all()
        request = self.context.get("request")
        if request is not None and not request.user.is_superuser:
            items = items.filter(is_available=True)
        return CafeMenuItemSerializer(
            items,
            many=True,
            context=self.context,
        ).data

    class Meta:
        model = CafeCategory

        fields = [
            "id",
            "name",
            "blurb",
            "is_active",
            "items",
            "created_at",
            "updated_at",
        ]