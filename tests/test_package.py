import os
import tempfile
import unittest
from importlib.metadata import entry_points
from pathlib import Path
from unittest.mock import patch

from fastapi.testclient import TestClient


class PackageTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        data_dir = cls.enterClassContext(tempfile.TemporaryDirectory())
        cls.data_dir = Path(data_dir).resolve()
        cls.enterClassContext(patch.dict(os.environ, WHOHATEME_DATA_DIR=data_dir))

        from api_server import app
        from app.services.instagram_service import instagram_service

        cls.service = instagram_service
        cls.client = cls.enterClassContext(TestClient(app, base_url="http://127.0.0.1"))

    def test_console_commands_are_registered(self):
        scripts = entry_points(group="console_scripts")
        self.assertEqual(scripts.select(name="whohateme")["whohateme"].value, "api_server:main")
        self.assertEqual(scripts.select(name="whohateme-desktop")["whohateme-desktop"].value, "main:main")

    def test_health(self):
        self.assertEqual(self.client.get("/health").json(), {"status": "ok"})

    def test_bundled_frontend(self):
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)
        self.assertIn("Instagram Manager", response.text)
        for asset in ("app.js", "styles.css"):
            with self.subTest(asset=asset):
                self.assertEqual(self.client.get(f"/static/{asset}").status_code, 200)

    def test_rejects_nonlocal_host_header(self):
        response = self.client.get("/health", headers={"Host": "example.org"})
        self.assertEqual(response.status_code, 400)

    def test_local_storage(self):
        self.assertEqual(self.service.sessions_dir, self.data_dir / "sessions")
        self.service.save_exceptions({"example_account"})
        self.assertTrue((self.data_dir / "instagram_exceptions.json").is_file())
        self.assertEqual(self.service.load_exceptions(), {"example_account"})
        with self.assertRaises(ValueError):
            self.service.load_session_from_file("invalid/name")


if __name__ == "__main__":
    unittest.main()
