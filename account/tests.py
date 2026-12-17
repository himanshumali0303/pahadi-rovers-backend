from django.contrib.auth.models import User
from django.test import Client, TestCase
from django.urls import reverse
from rest_framework.test import APIClient


class OwnerAuthenticationTests(TestCase):

	def setUp(self):
		self.owner = User.objects.create_superuser(
			username="owner-auth-test",
			email="owner-test@example.invalid",
			password="test-password",
		)
		self.ordinary = User.objects.create_user(
			username="ordinary-auth-test",
			password="test-password",
			is_staff=True,
		)

	def test_public_registration_is_disabled_without_creating_a_user(self):
		response = APIClient().post(
			reverse("register"),
			{
				"username": "registration-blocked-test",
				"email": "blocked@example.invalid",
				"password": "test-password",
				"password2": "test-password",
			},
			format="json",
		)
		self.assertEqual(response.status_code, 403)
		self.assertEqual(
			response.data["detail"],
			"Public registration is disabled.",
		)
		self.assertFalse(User.objects.filter(username="registration-blocked-test").exists())

	def test_owner_login_and_jwt_refresh_contract_remain_available(self):
		client = APIClient()
		login_response = client.post(
			reverse("login"),
			{"username": "owner-auth-test", "password": "test-password"},
			format="json",
		)
		self.assertEqual(login_response.status_code, 200)
		self.assertIn("access", login_response.data)
		self.assertIn("refresh", login_response.data)

		refresh_response = client.post(
			reverse("token-refresh"),
			{"refresh": login_response.data["refresh"]},
			format="json",
		)
		self.assertEqual(refresh_response.status_code, 200)
		self.assertIn("access", refresh_response.data)

	def test_django_admin_requires_superuser_access(self):
		url = reverse("admin:room_room_changelist")
		client = Client()
		self.assertEqual(client.get(url).status_code, 302)

		client.force_login(self.ordinary)
		self.assertEqual(client.get(url).status_code, 302)

		client.force_login(self.owner)
		self.assertEqual(client.get(url).status_code, 200)
