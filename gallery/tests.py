import shutil
import tempfile
from io import BytesIO

from django.contrib.auth.models import User
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import override_settings
from django.urls import reverse
from PIL import Image
from rest_framework.test import APIClient, APITestCase

from .models import GalleryImage


def make_image(name="gallery.png"):
	buffer = BytesIO()
	Image.new("RGB", (2, 2), (80, 120, 160)).save(buffer, format="PNG")
	buffer.seek(0)
	return SimpleUploadedFile(name, buffer.read(), content_type="image/png")


class GalleryPermissionTests(APITestCase):

	@classmethod
	def setUpClass(cls):
		super().setUpClass()
		cls.media_root = tempfile.mkdtemp()
		cls.media_override = override_settings(MEDIA_ROOT=cls.media_root)
		cls.media_override.enable()

	@classmethod
	def tearDownClass(cls):
		cls.media_override.disable()
		shutil.rmtree(cls.media_root, ignore_errors=True)
		super().tearDownClass()

	def setUp(self):
		self.owner = User.objects.create_superuser(
			username="gallery-owner-test",
			password="test-password",
		)
		self.ordinary = User.objects.create_user(
			username="gallery-user-test",
			password="test-password",
		)
		self.image = GalleryImage.objects.create(
			title="Published view",
			image=make_image(),
			category="Views",
		)
		self.detail_url = reverse("gallery-detail", kwargs={"pk": self.image.pk})

	def test_published_gallery_reads_are_public(self):
		anonymous = APIClient()
		self.assertEqual(anonymous.get(reverse("gallery-list-create")).status_code, 200)
		self.assertEqual(anonymous.get(self.detail_url).status_code, 200)

	def test_anonymous_and_ordinary_users_cannot_mutate_gallery(self):
		for user in (None, self.ordinary):
			client = APIClient()
			if user is not None:
				client.force_authenticate(user=user)
			denied_status = 401 if user is None else 403
			self.assertEqual(
				client.post(reverse("gallery-list-create"), {}, format="json").status_code,
				denied_status,
			)
			self.assertEqual(client.patch(self.detail_url, {"title": "Changed"}).status_code, denied_status)
			self.assertEqual(client.delete(self.detail_url).status_code, denied_status)

	def test_owner_can_create_update_and_delete_gallery_images(self):
		client = APIClient()
		client.force_authenticate(user=self.owner)
		create_response = client.post(
			reverse("gallery-list-create"),
			{"title": "Owner upload", "image": make_image("owner.png")},
			format="multipart",
		)
		self.assertEqual(create_response.status_code, 201)
		created_url = reverse("gallery-detail", kwargs={"pk": create_response.data["id"]})
		self.assertEqual(client.patch(created_url, {"title": "Updated"}).status_code, 200)
		self.assertEqual(client.delete(created_url).status_code, 204)
