from django.contrib.auth.models import User
from django.urls import reverse
from rest_framework.test import APIClient, APITestCase

from .models import Room, RoomFacility


class RoomSlugAPITests(APITestCase):

    def setUp(self):
        self.user = User.objects.create_superuser(
            username="room-owner-tester",
            password="pass12345",
        )
        self.client.force_authenticate(user=self.user)

    @staticmethod
    def create_room(**overrides):
        data = {
            "name": "Mountain View Room",
            "short_description": "A short description.",
            "long_description": "A longer description.",
        }
        data.update(overrides)
        return Room.objects.create(**data)

    def test_slug_is_generated_from_name(self):
        room = self.create_room()

        self.assertEqual(room.slug, "mountain-view-room")

    def test_duplicate_names_get_unique_slugs(self):
        first = self.create_room()
        second = self.create_room()

        self.assertEqual(first.slug, "mountain-view-room")
        self.assertEqual(second.slug, "mountain-view-room-2")
        self.assertNotEqual(first.slug, second.slug)

    def test_explicit_slug_is_preserved(self):
        room = self.create_room(slug="custom-room-slug")

        self.assertEqual(room.slug, "custom-room-slug")

    def test_list_and_create(self):
        self.create_room()
        list_url = reverse("room-list-create")

        response = self.client.get(list_url)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data), 1)

        response = self.client.post(
            list_url,
            {
                "name": "Deluxe Suite",
                "short_description": "s",
                "long_description": "l",
            },
            format="json",
        )
        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.data["slug"], "deluxe-suite")

    def test_retrieve_by_slug(self):
        room = self.create_room()
        url = reverse("room-detail", kwargs={"slug": room.slug})

        response = self.client.get(url)

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["id"], room.id)
        self.assertEqual(response.data["slug"], room.slug)

    def test_unknown_slug_returns_404(self):
        url = reverse("room-detail", kwargs={"slug": "does-not-exist"})

        response = self.client.get(url)
        self.assertEqual(response.status_code, 404)

    def test_update_and_delete_by_slug(self):
        room = self.create_room()
        url = reverse("room-detail", kwargs={"slug": room.slug})

        response = self.client.patch(
            url,
            {"price": "2500.00"},
            format="json",
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(str(response.data["price"]), "2500.00")

        response = self.client.delete(url)
        self.assertEqual(response.status_code, 204)
        self.assertFalse(Room.objects.filter(id=room.id).exists())

    def test_active_room_reads_are_public(self):
        room = self.create_room()
        anonymous = APIClient()

        self.assertEqual(
            anonymous.get(reverse("room-list-create")).status_code,
            200,
        )
        self.assertEqual(
            anonymous.get(
                reverse("room-detail", kwargs={"slug": room.slug})
            ).status_code,
            200,
        )
        self.assertEqual(
            anonymous.get(
                reverse("room-facility-list-create", kwargs={"room_id": room.id})
            ).status_code,
            200,
        )
        self.assertEqual(
            anonymous.get(
                reverse("room-image-list-create", kwargs={"room_id": room.id})
            ).status_code,
            200,
        )

    def test_non_superuser_cannot_mutate_room_or_related_content(self):
        room = self.create_room()
        facility = RoomFacility.objects.create(room=room, name="Wi-Fi")
        user = User.objects.create_user(
            username="ordinary-room-user",
            password="test-password",
        )
        client = APIClient()
        client.force_authenticate(user=user)

        self.assertEqual(
            client.post(
                reverse("room-list-create"),
                {"name": "Another room", "short_description": "s", "long_description": "l"},
                format="json",
            ).status_code,
            403,
        )
        detail_url = reverse("room-detail", kwargs={"slug": room.slug})
        self.assertEqual(client.patch(detail_url, {"name": "Changed"}).status_code, 403)
        self.assertEqual(client.delete(detail_url).status_code, 403)
        facility_url = reverse(
            "room-facility-detail",
            kwargs={"room_id": room.id, "facility_id": facility.id},
        )
        self.assertEqual(client.patch(facility_url, {"name": "Changed"}).status_code, 403)
        self.assertEqual(client.delete(facility_url).status_code, 403)
        self.assertEqual(
            client.post(
                reverse("room-image-list-create", kwargs={"room_id": room.id}),
                {},
                format="multipart",
            ).status_code,
            403,
        )
        image_url = reverse(
            "room-image-detail",
            kwargs={"room_id": room.id, "image_id": 1},
        )
        self.assertEqual(client.patch(image_url, {"alt_text": "Changed"}).status_code, 403)
        self.assertEqual(client.delete(image_url).status_code, 403)

    def test_anonymous_users_cannot_mutate_room_content(self):
        room = self.create_room()
        facility = RoomFacility.objects.create(room=room, name="Wi-Fi")
        anonymous = APIClient()
        response = anonymous.post(
            reverse("room-list-create"),
            {"name": "Another room", "short_description": "s", "long_description": "l"},
            format="json",
        )
        self.assertEqual(response.status_code, 401)
        room_url = reverse("room-detail", kwargs={"slug": room.slug})
        self.assertEqual(anonymous.patch(room_url, {"name": "Changed"}).status_code, 401)
        self.assertEqual(anonymous.delete(room_url).status_code, 401)
        facility_url = reverse(
            "room-facility-detail",
            kwargs={"room_id": room.id, "facility_id": facility.id},
        )
        self.assertEqual(anonymous.post(
            reverse("room-facility-list-create", kwargs={"room_id": room.id}),
            {"name": "Breakfast"},
        ).status_code, 401)
        self.assertEqual(anonymous.patch(facility_url, {"name": "Changed"}).status_code, 401)
        self.assertEqual(anonymous.delete(facility_url).status_code, 401)
        image_collection_url = reverse("room-image-list-create", kwargs={"room_id": room.id})
        image_detail_url = reverse(
            "room-image-detail",
            kwargs={"room_id": room.id, "image_id": 1},
        )
        self.assertEqual(anonymous.post(image_collection_url, {}, format="multipart").status_code, 401)
        self.assertEqual(anonymous.patch(image_detail_url, {}).status_code, 401)
        self.assertEqual(anonymous.delete(image_detail_url).status_code, 401)
