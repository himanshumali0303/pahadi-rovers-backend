from django.contrib.auth.models import User
from django.urls import reverse
from rest_framework.test import APIClient, APITestCase

from .models import Testimonial


class TestimonialPermissionTests(APITestCase):

	def setUp(self):
		self.owner = User.objects.create_superuser(
			username="testimonial-owner-test",
			password="test-password",
		)
		self.ordinary = User.objects.create_user(
			username="testimonial-user-test",
			password="test-password",
		)
		self.testimonial = Testimonial.objects.create(
			user=self.owner,
			message="A published review.",
			rating=5,
			is_active=True,
		)
		self.list_url = reverse("testimonial-list-create")
		self.detail_url = reverse("testimonial-detail", kwargs={"pk": self.testimonial.pk})

	def test_published_testimonials_are_public(self):
		anonymous = APIClient()
		self.assertEqual(anonymous.get(self.list_url).status_code, 200)
		self.assertEqual(anonymous.get(self.detail_url).status_code, 200)

	def test_anonymous_and_ordinary_users_cannot_mutate_testimonials(self):
		for user in (None, self.ordinary):
			client = APIClient()
			if user is not None:
				client.force_authenticate(user=user)
			denied_status = 401 if user is None else 403
			self.assertEqual(
				client.post(self.list_url, {"message": "New review", "rating": 5}).status_code,
				denied_status,
			)
			self.assertEqual(
				client.patch(self.detail_url, {"message": "Changed"}).status_code,
				denied_status,
			)
			self.assertEqual(client.delete(self.detail_url).status_code, denied_status)

	def test_owner_can_create_update_and_delete_testimonials(self):
		client = APIClient()
		client.force_authenticate(user=self.owner)
		created = client.post(self.list_url, {"message": "Owner-managed review", "rating": 4})
		self.assertEqual(created.status_code, 201)
		detail_url = reverse("testimonial-detail", kwargs={"pk": created.data["id"]})
		self.assertEqual(client.patch(detail_url, {"message": "Edited review"}).status_code, 200)
		self.assertEqual(client.delete(detail_url).status_code, 204)

	def test_public_reads_hide_inactive_testimonials(self):
		self.testimonial.is_active = False
		self.testimonial.save(update_fields=["is_active"])
		anonymous = APIClient()
		self.assertEqual(anonymous.get(self.list_url).data, [])
		self.assertEqual(anonymous.get(self.detail_url).status_code, 404)
