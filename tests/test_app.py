import unittest
from fastapi.testclient import TestClient
import app.main as app_main


class AppSmokeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.client = TestClient(app_main.app)

    def test_root_redirects(self):
        r = self.client.get("/", follow_redirects=False)
        self.assertIn(r.status_code, (302, 303, 307))

    def test_register_page(self):
        r = self.client.get("/register")
        self.assertEqual(r.status_code, 200)
        self.assertIn("Register", r.text)

    def test_login_page(self):
        r = self.client.get("/login")
        self.assertEqual(r.status_code, 200)
        self.assertIn("Login", r.text)

    def test_export_requires_auth(self):
        r = self.client.get("/export/expenses.csv", follow_redirects=False)
        self.assertIn(r.status_code, (302, 303, 307))


if __name__ == '__main__':
    unittest.main()
