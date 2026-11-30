import unittest

from app import app, warehouses


class TestWebApp(unittest.TestCase):
    def setUp(self):
        warehouses.clear()
        app.config["TESTING"] = True
        self.client = app.test_client()

    def test_lists_empty_state(self):
        response = self.client.get("/")

        self.assertEqual(response.status_code, 200)
        self.assertIn(b"No warehouses have been created yet.", response.data)

    def test_creates_and_lists_warehouse(self):
        response = self.client.post(
            "/warehouses",
            data={"name": "Dry goods", "capacity": "12.5"},
        )

        self.assertEqual(response.status_code, 302)
        response = self.client.get("/")
        self.assertIn(b"Dry goods", response.data)
        self.assertIn(b"12.5", response.data)
        self.assertIn(b"Remaining space: 12.5", response.data)

    def test_rejects_invalid_warehouse(self):
        response = self.client.post(
            "/warehouses", data={"name": "Invalid", "capacity": "0"}
        )

        self.assertEqual(response.status_code, 400)
        self.assertEqual(warehouses, [])

    def test_add_and_remove_use_varasto_limits(self):
        self.client.post(
            "/warehouses", data={"name": "Drinks", "capacity": "10"}
        )

        self.client.post("/warehouses/0/add", data={"amount": "12"})
        self.assertEqual(warehouses[0]["varasto"].saldo, 10)

        self.client.post("/warehouses/0/remove", data={"amount": "4"})
        self.assertEqual(warehouses[0]["varasto"].saldo, 6)
        response = self.client.get("/")
        self.assertIn(b"Balance: 6.0", response.data)
        self.assertIn(b"Remaining space: 4.0", response.data)

        self.client.post("/warehouses/0/remove", data={"amount": "20"})
        self.assertEqual(warehouses[0]["varasto"].saldo, 0)

    def test_rejects_invalid_amount(self):
        self.client.post(
            "/warehouses", data={"name": "Drinks", "capacity": "10"}
        )

        response = self.client.post(
            "/warehouses/0/add", data={"amount": "not a number"}
        )

        self.assertEqual(response.status_code, 400)
        self.assertEqual(warehouses[0]["varasto"].saldo, 0)
