from __future__ import annotations

import contextlib
import json
import os
import socket
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from app.auth import authenticate_user, create_user, initial_admin_credentials
from app.config import _load_or_create_secret_key, validate_secret_key
from app.db import execute, fetch_one, init_db
from app.services.config_backup import export_configuration_backup, safe_import_configuration_backup
from app.services.map_tile_proxy import MapTileProxyError, resolve_map_tile
from app.services.map_service import save_map_source
from app.services.notifications import safe_save_notification_transport
from app.services.outbound_url import (
    OutboundConnectionError,
    OutboundUrlError,
    resolve_outbound_addresses,
    validate_http_url_static,
    validate_http_url_template,
)
from app.services.wx import safe_save_wx_source


@contextlib.contextmanager
def temporary_database() -> Path:
    with tempfile.TemporaryDirectory() as temp_dir:
        database_path = Path(temp_dir) / "aprsbox-test.db"
        previous = os.environ.get("APRSBOX_DB_PATH")
        os.environ["APRSBOX_DB_PATH"] = str(database_path)
        try:
            init_db()
            yield database_path
        finally:
            if previous is None:
                os.environ.pop("APRSBOX_DB_PATH", None)
            else:
                os.environ["APRSBOX_DB_PATH"] = previous


def map_source_payload(url_template: str) -> dict[str, object]:
    return {
        "name": "Test source",
        "url_template": url_template,
        "attribution": "Test",
        "min_zoom": "0",
        "max_zoom": "19",
        "subdomains": "",
        "api_key": "",
        "local_cache_enabled": None,
        "enabled": "1",
        "is_default": None,
        "sort_order": "10",
        "notes": "",
    }


class SecretAndInitialAdminTests(unittest.TestCase):
    def test_known_default_session_secret_is_rejected(self) -> None:
        with self.assertRaises(RuntimeError):
            validate_secret_key("change-me-in-production")
        with self.assertRaises(RuntimeError):
            validate_secret_key("too-short")
        self.assertEqual(validate_secret_key("x" * 40), "x" * 40)

    def test_missing_session_secret_is_generated_and_persisted(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            db_path = Path(temp_dir) / "aprsbox.db"
            with patch.dict(
                os.environ,
                {"APRSBOX_DB_PATH": str(db_path), "APRSBOX_SECRET_KEY": ""},
                clear=False,
            ):
                first = _load_or_create_secret_key()
                second = _load_or_create_secret_key()
            self.assertGreaterEqual(len(first), 32)
            self.assertNotEqual(first, "change-me-in-production")
            self.assertEqual(first, second)
            secret_path = Path(temp_dir) / ".session_secret"
            self.assertTrue(secret_path.is_file())
            self.assertEqual(integer_mode(secret_path), 0o600)

    def test_initial_admin_never_uses_default_password(self) -> None:
        with patch.dict(os.environ, {"APRSBOX_ADMIN_USER": "admin"}, clear=False):
            os.environ.pop("APRSBOX_ADMIN_PASSWORD", None)
            username, password, generated = initial_admin_credentials()
        self.assertEqual(username, "admin")
        self.assertTrue(generated)
        self.assertNotEqual(password.lower(), "aprs")
        self.assertGreaterEqual(len(password), 16)

    def test_initial_admin_rejects_weak_configured_password(self) -> None:
        with patch.dict(os.environ, {"APRSBOX_ADMIN_PASSWORD": "aprs"}, clear=False):
            with self.assertRaises(RuntimeError):
                initial_admin_credentials()

    def test_default_password_cannot_log_in_even_if_already_stored(self) -> None:
        with temporary_database():
            create_user("legacy-admin", "aprs", "admin")
            self.assertIsNone(authenticate_user("legacy-admin", "aprs"))
            create_user("secure-admin", "VeryStrongPassphrase42", "admin")
            self.assertIsNotNone(authenticate_user("secure-admin", "VeryStrongPassphrase42"))


def integer_mode(path: Path) -> int:
    return path.stat().st_mode & 0o777


class OutboundPolicyTests(unittest.TestCase):
    def test_blocks_local_file_and_non_http_schemes(self) -> None:
        for url in (
            "file:///etc/passwd",
            "file:///proc/self/environ",
            "gopher://127.0.0.1:6379/_INFO",
            "ftp://example.com/file",
            "data:text/plain,hello",
        ):
            with self.subTest(url=url):
                with self.assertRaises(OutboundUrlError):
                    validate_http_url_static(url)

    def test_blocks_loopback_private_link_local_and_metadata_ip_literals(self) -> None:
        for url in (
            "http://127.0.0.1:8000/",
            "http://localhost:8000/",
            "http://172.17.0.1:5984/_all_dbs",
            "http://192.168.1.1/",
            "http://10.0.0.5/",
            "http://169.254.169.254/latest/meta-data/",
            "http://[::1]/",
            "http://[::ffff:172.17.0.1]/",
        ):
            with self.subTest(url=url):
                with self.assertRaises(OutboundUrlError):
                    validate_http_url_static(url)

    def test_allows_public_http_url(self) -> None:
        self.assertEqual(
            validate_http_url_static("https://tiles.example/{z}/{x}/{y}.png"),
            "https://tiles.example/{z}/{x}/{y}.png",
        )

    def test_map_tile_template_rejects_file_url(self) -> None:
        with self.assertRaises(OutboundUrlError):
            validate_http_url_template("file:///etc/passwd#{z}/{x}/{y}")
        self.assertEqual(
            validate_http_url_template("https://tiles.example/{ z }/{ x }/{ y }.png"),
            "https://tiles.example/{ z }/{ x }/{ y }.png",
        )

    def test_dns_resolution_blocks_private_addresses_unless_allowlisted(self) -> None:
        fake_info = [(socket.AF_INET, socket.SOCK_STREAM, socket.IPPROTO_TCP, "", ("192.168.1.50", 8123))]
        with patch("app.services.outbound_url.socket.getaddrinfo", return_value=fake_info):
            with self.assertRaises(OutboundConnectionError):
                resolve_outbound_addresses("homeassistant.local", 8123)
        with patch.dict(os.environ, {"APRSBOX_OUTBOUND_ALLOWED_HOSTS": "homeassistant.local"}, clear=False):
            with patch("app.services.outbound_url.socket.getaddrinfo", return_value=fake_info):
                resolved = resolve_outbound_addresses("homeassistant.local", 8123)
        self.assertEqual(resolved[0][3][0], "192.168.1.50")


class ApplicationHardeningTests(unittest.TestCase):
    def test_saving_map_source_rejects_local_file_and_private_targets(self) -> None:
        with temporary_database():
            for template in (
                "file:///etc/passwd#{z}/{x}/{y}",
                "gopher://127.0.0.1:5984/_{z}/{x}/{y}",
                "http://172.17.0.1:5984/{z}/{x}/{y}",
                "http://localhost:8088/{z}/{x}/{y}",
            ):
                with self.subTest(template=template):
                    with self.assertRaises(ValueError):
                        save_map_source(map_source_payload(template))

    def test_map_tile_proxy_blocks_legacy_file_and_private_rows(self) -> None:
        with temporary_database():
            for template in (
                "file:///etc/passwd#{z}/{x}/{y}",
                "http://172.17.0.1:5984/{z}/{x}/{y}",
            ):
                execute(
                    """
                    INSERT INTO map_sources(
                        name, url_template, attribution, min_zoom, max_zoom,
                        subdomains, api_key, local_cache_enabled, enabled, is_default,
                        sort_order, notes, created_at, updated_at
                    )
                    VALUES ('Legacy bad source', ?, '', 0, 19, '', '', 1, 1, 0, 99, '', 't', 't')
                    """,
                    (template,),
                )
                source_id = int(
                    fetch_one("SELECT id FROM map_sources WHERE name = 'Legacy bad source'")["id"]
                )
                with self.subTest(template=template):
                    with self.assertRaises(MapTileProxyError):
                        resolve_map_tile(source_id=source_id, z=1, x=1, y=1)

    def test_wx_source_rejects_private_and_loopback_urls(self) -> None:
        with temporary_database():
            for url in ("http://127.0.0.1:8123", "http://172.17.0.1:8123"):
                with self.subTest(url=url):
                    ok, error, _ = safe_save_wx_source(
                        {
                            "name": "Internal HA",
                            "source_type": "home_assistant",
                            "base_url": url,
                            "auth_type": "bearer",
                            "token": "secret-token",
                            "timeout_s": "5",
                            "enabled": "1",
                        }
                    )
                    self.assertFalse(ok)
                    self.assertTrue(error)

    def test_notification_webhook_rejects_private_and_metadata_urls(self) -> None:
        with temporary_database():
            for url in ("http://172.17.0.1:8088/hook", "http://169.254.169.254/latest/meta-data/"):
                with self.subTest(url=url):
                    ok, error, _ = safe_save_notification_transport(
                        {
                            "name": "Internal webhook",
                            "transport_type": "webhook",
                            "enabled": "1",
                            "url": url,
                        }
                    )
                    self.assertFalse(ok)
                    self.assertTrue(error)

    def test_configuration_backup_import_rejects_ssrf_and_file_urls(self) -> None:
        with temporary_database():
            payload = export_configuration_backup()
            payload["tables"]["map_sources"][0]["url_template"] = "file:///etc/passwd#{z}/{x}/{y}"
            success, error = safe_import_configuration_backup(json.dumps(payload).encode("utf-8"))
            self.assertFalse(success)
            self.assertIn("http or https", str(error))

            ok, _, wx_id = safe_save_wx_source(
                {
                    "name": "Public HA",
                    "source_type": "home_assistant",
                    "base_url": "https://ha.example",
                    "auth_type": "bearer",
                    "token": "token",
                    "timeout_s": "5",
                    "enabled": "1",
                }
            )
            self.assertTrue(ok)
            ok, _, transport_id = safe_save_notification_transport(
                {
                    "name": "Public webhook",
                    "transport_type": "webhook",
                    "enabled": "1",
                    "url": "https://hooks.example/event",
                }
            )
            self.assertTrue(ok)
            payload = export_configuration_backup()
            for row in payload["tables"]["wx_sources"]:
                if int(row["id"]) == int(wx_id or 0):
                    row["base_url"] = "http://192.168.1.1:8123"
            success, error = safe_import_configuration_backup(json.dumps(payload).encode("utf-8"))
            self.assertFalse(success)
            self.assertIn("non-public", str(error))

            payload = export_configuration_backup()
            for row in payload["tables"]["notification_transports"]:
                if int(row["id"]) == int(transport_id or 0):
                    row["url"] = "http://172.17.0.1:8088/hook"
            success, error = safe_import_configuration_backup(json.dumps(payload).encode("utf-8"))
            self.assertFalse(success)
            self.assertIn("non-public", str(error))


if __name__ == "__main__":
    unittest.main()
