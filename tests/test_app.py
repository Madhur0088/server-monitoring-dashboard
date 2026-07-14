import os
import tempfile
import unittest

import app as app_module


class AppTests(unittest.TestCase):
    def setUp(self):
        self.temp_db = tempfile.NamedTemporaryFile(delete=False, suffix=".db")
        self.temp_db.close()
        app_module.DB_PATH = self.temp_db.name
        app_module.init_db()
        app_module.app.config["TESTING"] = True
        self.client = app_module.app.test_client()

    def tearDown(self):
        if os.path.exists(self.temp_db.name):
            try:
                os.remove(self.temp_db.name)
            except PermissionError:
                pass

    def test_local_test_server_is_seeded(self):
        with app_module.get_db() as conn:
            rows = conn.execute("SELECT name, url FROM servers").fetchall()
            names = {row["name"] for row in rows}
        self.assertIn("Local Test Server", names)

    def test_health_endpoint(self):
        response = self.client.get("/health")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.get_json()["status"], "ok")


if __name__ == "__main__":
    unittest.main()
