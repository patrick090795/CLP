from django.test import TestCase
from rest_framework.test import APIClient

from ceremo_app.models import Category, Item


class ApiSmokeTests(TestCase):
    def setUp(self):
        self.client = APIClient()

    def test_register_and_token_login(self):
        credentials = {
            "email": "new-user@example.com",
            "username": "new-user",
            "password": "StrongerPass1!",
            "confirmPassword": "StrongerPass1!",
        }

        register_response = self.client.post(
            "/api/register/",
            credentials,
            format="json",
        )
        self.assertEqual(register_response.status_code, 201)

        token_response = self.client.post(
            "/api/token/",
            {
                "email": credentials["email"],
                "password": credentials["password"],
            },
            format="json",
        )
        self.assertEqual(token_response.status_code, 200)
        self.assertIn("access", token_response.data)
        self.assertIn("refresh", token_response.data)

    def test_published_items_api(self):
        category = Category.objects.create(title="Tables")
        item = Item.objects.create(
            title="Round Table",
            category=category,
            item_status="published",
            price="10.00",
            old_price="20.00",
        )

        response = self.client.get("/api/items/")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data[0]["iid"], item.iid)
        self.assertEqual(response.data[0]["name"], "Round Table")
