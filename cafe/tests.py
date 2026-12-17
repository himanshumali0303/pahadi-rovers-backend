import shutil
import tempfile
from io import BytesIO

from django.contrib.auth.models import User
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import override_settings
from django.urls import reverse
from PIL import Image
from rest_framework.test import APIClient, APITestCase

from .models import CafeCategory, CafeImage, CafeMenuItem


def make_image(name="cafe.png"):
    buffer = BytesIO()
    Image.new("RGB", (2, 2), (200, 150, 100)).save(buffer, format="PNG")
    buffer.seek(0)
    return SimpleUploadedFile(
        name,
        buffer.read(),
        content_type="image/png",
    )


class CafeImageAPITests(APITestCase):

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.media_root = tempfile.mkdtemp()
        cls._media_override = override_settings(MEDIA_ROOT=cls.media_root)
        cls._media_override.enable()

    @classmethod
    def tearDownClass(cls):
        cls._media_override.disable()
        shutil.rmtree(cls.media_root, ignore_errors=True)
        super().tearDownClass()

    def setUp(self):
        self.user = User.objects.create_superuser(
            username="cafe-owner-tester",
            password="pass12345",
        )
        self.client.force_authenticate(user=self.user)

        self.category = CafeCategory.objects.create(
            name="Coffee",
            blurb="Slow brewed.",
        )
        self.other_category = CafeCategory.objects.create(name="Tea")
        self.item = CafeMenuItem.objects.create(
            category=self.category,
            name="Cappuccino",
            description="Double shot.",
            price="220.00",
        )

    def nested_list_url(self, item_id=None):
        return reverse(
            "cafe-menu-item-image-list-create",
            kwargs={
                "category_id": self.category.id,
                "item_id": item_id or self.item.id,
            },
        )

    def nested_detail_url(self, image_id):
        return reverse(
            "cafe-menu-item-image-detail",
            kwargs={
                "category_id": self.category.id,
                "item_id": self.item.id,
                "image_id": image_id,
            },
        )

    def test_item_response_includes_images(self):
        url = reverse(
            "cafe-menu-item-detail",
            kwargs={
                "category_id": self.category.id,
                "item_id": self.item.id,
            },
        )

        response = self.client.get(url)

        self.assertEqual(response.status_code, 200)
        self.assertIn("images", response.data)
        self.assertEqual(response.data["images"], [])

    def test_upload_list_and_serialize_image(self):
        response = self.client.post(
            self.nested_list_url(),
            {"image": make_image(), "alt_text": "A cappuccino"},
            format="multipart",
        )

        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.data["alt_text"], "A cappuccino")
        self.assertFalse(response.data["is_primary"])
        self.assertIn("/media/", response.data["image"])
        self.assertEqual(CafeImage.objects.count(), 1)
        self.assertEqual(self.item.images.count(), 1)

        response = self.client.get(self.nested_list_url())
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data), 1)

    def test_image_is_exposed_on_item(self):
        self.client.post(
            self.nested_list_url(),
            {"image": make_image(), "alt_text": "On the item"},
            format="multipart",
        )

        url = reverse(
            "cafe-menu-item-detail",
            kwargs={
                "category_id": self.category.id,
                "item_id": self.item.id,
            },
        )
        response = self.client.get(url)

        self.assertEqual(len(response.data["images"]), 1)
        self.assertEqual(
            response.data["images"][0]["alt_text"],
            "On the item",
        )

    def test_update_and_delete_image(self):
        create = self.client.post(
            self.nested_list_url(),
            {"image": make_image()},
            format="multipart",
        )
        image_id = create.data["id"]

        response = self.client.patch(
            self.nested_detail_url(image_id),
            {"alt_text": "Updated", "is_primary": True},
            format="json",
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["alt_text"], "Updated")
        self.assertTrue(response.data["is_primary"])

        response = self.client.delete(self.nested_detail_url(image_id))
        self.assertEqual(response.status_code, 204)
        self.assertEqual(CafeImage.objects.count(), 0)

    def test_flat_alias_endpoints(self):
        response = self.client.post(
            reverse(
                "cafe-item-image-list-create",
                kwargs={"item_id": self.item.id},
            ),
            {"image": make_image(), "alt_text": "Flat alias"},
            format="multipart",
        )
        self.assertEqual(response.status_code, 201)

        response = self.client.get(
            reverse(
                "cafe-item-image-list-create",
                kwargs={"item_id": self.item.id},
            )
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data), 1)

    def test_wrong_category_returns_404(self):
        response = self.client.post(
            reverse(
                "cafe-menu-item-image-list-create",
                kwargs={
                    "category_id": self.other_category.id,
                    "item_id": self.item.id,
                },
            ),
            {"image": make_image()},
            format="multipart",
        )

        self.assertEqual(response.status_code, 404)

    def test_endpoints_require_authentication(self):
        anonymous = APIClient()

        self.assertEqual(
            anonymous.get(self.nested_list_url()).status_code,
            200,
        )
        self.assertEqual(
            anonymous.post(
                reverse("cafe-category-list-create"),
                {"name": "Breakfast"},
                format="json",
            ).status_code,
            401,
        )
        category_detail = reverse("cafe-category-detail", kwargs={"pk": self.category.id})
        self.assertEqual(anonymous.patch(category_detail, {"name": "Changed"}).status_code, 401)
        self.assertEqual(anonymous.delete(category_detail).status_code, 401)
        item_detail = reverse(
            "cafe-menu-item-detail",
            kwargs={"category_id": self.category.id, "item_id": self.item.id},
        )
        self.assertEqual(anonymous.patch(item_detail, {"name": "Changed"}).status_code, 401)
        self.assertEqual(anonymous.delete(item_detail).status_code, 401)
        image_detail = reverse(
            "cafe-item-image-detail",
            kwargs={"item_id": self.item.id, "image_id": 1},
        )
        self.assertEqual(anonymous.patch(image_detail, {}).status_code, 401)
        self.assertEqual(anonymous.delete(image_detail).status_code, 401)
        self.assertEqual(
            anonymous.post(
                self.nested_list_url(),
                {"image": make_image()},
                format="multipart",
            ).status_code,
            401,
        )

    def test_public_category_responses_hide_unavailable_items(self):
        unavailable = CafeMenuItem.objects.create(
            category=self.category,
            name="Seasonal drink",
            price="180.00",
            is_available=False,
        )
        anonymous = APIClient()
        list_response = anonymous.get(reverse("cafe-category-list-create"))
        self.assertEqual(list_response.status_code, 200)
        category_data = next(
            item for item in list_response.data if item["id"] == self.category.id
        )
        self.assertEqual([item["id"] for item in category_data["items"]], [self.item.id])
        self.assertEqual(
            anonymous.get(
                reverse("cafe-category-detail", kwargs={"pk": self.category.id})
            ).status_code,
            200,
        )
        self.assertEqual(
            anonymous.get(
                reverse(
                    "cafe-menu-item-list-create",
                    kwargs={"category_id": self.category.id},
                )
            ).status_code,
            200,
        )
        self.assertEqual(
            anonymous.get(
                reverse(
                    "cafe-item-image-list-create",
                    kwargs={"item_id": self.item.id},
                )
            ).status_code,
            200,
        )

        item_response = anonymous.get(
            reverse(
                "cafe-menu-item-detail",
                kwargs={"category_id": self.category.id, "item_id": unavailable.id},
            )
        )
        self.assertEqual(item_response.status_code, 404)

    def test_ordinary_authenticated_user_cannot_mutate_cafe_content(self):
        ordinary = User.objects.create_user(
            username="ordinary-cafe-user",
            password="test-password",
        )
        client = APIClient()
        client.force_authenticate(user=ordinary)

        category_url = reverse("cafe-category-detail", kwargs={"pk": self.category.id})
        self.assertEqual(
            client.post(
                reverse("cafe-category-list-create"),
                {"name": "Breakfast"},
                format="json",
            ).status_code,
            403,
        )
        self.assertEqual(client.patch(category_url, {"name": "Changed"}).status_code, 403)
        self.assertEqual(client.delete(category_url).status_code, 403)

        item_url = reverse(
            "cafe-menu-item-detail",
            kwargs={"category_id": self.category.id, "item_id": self.item.id},
        )
        self.assertEqual(
            client.post(
                reverse(
                    "cafe-menu-item-list-create",
                    kwargs={"category_id": self.category.id},
                ),
                {"name": "Tea", "price": "100.00"},
                format="json",
            ).status_code,
            403,
        )
        self.assertEqual(client.patch(item_url, {"name": "Changed"}).status_code, 403)
        self.assertEqual(client.delete(item_url).status_code, 403)
        self.assertEqual(
            client.post(
                reverse("cafe-item-image-list-create", kwargs={"item_id": self.item.id}),
                {},
                format="multipart",
            ).status_code,
            403,
        )
        image_url = reverse(
            "cafe-item-image-detail",
            kwargs={"item_id": self.item.id, "image_id": 1},
        )
        self.assertEqual(client.patch(image_url, {"alt_text": "Changed"}).status_code, 403)
        self.assertEqual(client.delete(image_url).status_code, 403)

    def test_owner_can_create_categories_and_menu_items(self):
        category_response = self.client.post(
            reverse("cafe-category-list-create"),
            {"name": "Breakfast", "blurb": "Morning menu."},
            format="json",
        )
        self.assertEqual(category_response.status_code, 201)
        item_response = self.client.post(
            reverse(
                "cafe-menu-item-list-create",
                kwargs={"category_id": category_response.data["id"]},
            ),
            {"name": "Paratha", "price": "180.00"},
            format="json",
        )
        self.assertEqual(item_response.status_code, 201)
