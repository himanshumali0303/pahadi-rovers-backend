from rest_framework import serializers

from .models import Room, RoomFacility, RoomImage


class RoomFacilitySerializer(serializers.ModelSerializer):
    class Meta:
        model = RoomFacility
        fields = [
            "id",
            "name",
        ]


class RoomImageSerializer(serializers.ModelSerializer):
    class Meta:
        model = RoomImage
        fields = [
            "id",
            "image",
            "alt_text",
            "is_primary",
        ]


class RoomSerializer(serializers.ModelSerializer):
    facilities = RoomFacilitySerializer(
        many=True,
        read_only=True
    )

    images = RoomImageSerializer(
        many=True,
        read_only=True
    )

    class Meta:
        model = Room
        fields = [
            "id",
            "name",
            "slug",
            "short_description",
            "long_description",
            "max_guests",
            "bedrooms",
            "bathrooms",
            "bed_type",
            "price",
            "availability_text",
            "is_active",
            "facilities",
            "images",
            "created_at",
            "updated_at",
        ]

        # `slug` already exists on the model and stays unique. It is optional so
        # it can be generated from `name` when it is omitted from a request.
        extra_kwargs = {
            "slug": {
                "required": False,
                "allow_blank": True,
            }
        }