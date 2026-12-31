import contextlib
import os
import sqlite3
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path
from unittest.mock import patch

from app.db import fetch_all, fetch_one, init_db, set_app_setting
from app.services.alarm_groups import save_aprs_alarm_groups
from app.services.notifications import (
    _send_notification_event,
    build_aprs_message_event,
    build_radar_station_match_event,
    evaluate_radar_notifications,
    get_notifications_page_data,
    get_notification_settings,
    normalize_notification_distance_m,
    pattern_matches_callsign,
    save_notification_settings,
    queue_aprs_message_notification,
    queue_radar_notifications,
    safe_save_notification_radar_rule,
    safe_save_notification_transport,
)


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


class NotificationTests(unittest.TestCase):
    def test_band_notification_threshold_and_continuous_rearm(self) -> None:
        from app.db import execute
        from app.services.notifications import evaluate_band_notifications, save_notification_band_rule

        with temporary_database():
            for name in ("RF1", "RF2"):
                execute("INSERT INTO modems(name, modem_type, band, enabled, created_at, updated_at) VALUES (?, 'TCP', '2m', 1, 'x', 'x')", (name,))
            ids = [row["id"] for row in fetch_all("SELECT id FROM modems ORDER BY id")]
            save_notification_band_rule(ids[0], True, 5)
            save_notification_band_rule(ids[1], True, 3)
            now = datetime(2026, 1, 1, tzinfo=timezone.utc)
            levels = {ids[0]: 5, ids[1]: 3}
            def sample(**kwargs):
                return {"condition_index": levels[kwargs["interface_id"]]}
            with patch("app.services.band_condition._evaluate_hour", side_effect=sample):
                self.assertEqual(len(evaluate_band_notifications(now_utc=now)), 2)
                self.assertEqual(evaluate_band_notifications(now_utc=now + timedelta(minutes=5)), [])
                levels[ids[0]] = 2
                for minute in (10, 15, 20, 25, 30, 35):
                    self.assertEqual(evaluate_band_notifications(now_utc=now + timedelta(minutes=minute)), [])
                levels[ids[0]] = None
                evaluate_band_notifications(now_utc=now + timedelta(minutes=40))
                levels[ids[0]] = 2
                for minute in (45, 50, 55, 60, 65, 70, 75):
                    self.assertEqual(evaluate_band_notifications(now_utc=now + timedelta(minutes=minute)), [])
                levels[ids[0]] = 5
                events = evaluate_band_notifications(now_utc=now + timedelta(minutes=80))
                self.assertEqual([event["data"]["interface_id"] for event in events], [ids[0]])

    def test_band_notification_form_filters_interfaces_and_saves_threshold(self) -> None:
        from app.db import execute
        from app.services.notifications import get_notification_band_interfaces, save_notification_band_rule

        with temporary_database():
            execute("INSERT INTO modems(name, modem_type, band, enabled, created_at, updated_at) VALUES ('RF1', 'TCP', '2m', 1, 'x', 'x')")
            execute("INSERT INTO modems(name, modem_type, band, enabled, created_at, updated_at) VALUES ('RF2', 'TCP', '2m', 0, 'x', 'x')")
            interfaces = get_notification_band_interfaces()
            self.assertEqual(len(interfaces), 1)
            interface = interfaces[0]
            self.assertEqual(interface['notify_level'], 5)
            save_notification_band_rule(interface['id'], True, 3)
            self.assertEqual(get_notification_band_interfaces()[0]['notify_level'], 3)
            self.assertTrue(get_notification_band_interfaces()[0]['notify_enabled'])
            with self.assertRaises(ValueError):
                save_notification_band_rule(interface['id'], True, 2)

    def test_pattern_matching_supports_wildcards_and_exact_matches(self) -> None:
        self.assertTrue(pattern_matches_callsign("*", "SQ5ABC-1"))
        self.assertTrue(pattern_matches_callsign("SQ6ODL*", "SQ6ODL-9"))
        self.assertTrue(pattern_matches_callsign("SQ6ODL-*", "SQ6ODL-9"))
        self.assertFalse(pattern_matches_callsign("SQ6ODL-*", "SQ6ODLA"))
        self.assertTrue(pattern_matches_callsign("SQ5WLA-9", "SQ5WLA-9"))

    def test_zero_distance_matches_any_station_distance(self) -> None:
        with temporary_database():
            self.assertEqual(normalize_notification_distance_m("0"), 0)
            ok, error, rule_id = safe_save_notification_radar_rule({"enabled": True, "pattern": "*", "distance_m": 0})
            self.assertTrue(ok, error)
            assert rule_id is not None
            set_app_setting("radar_enabled", "1")

            with patch(
                "app.services.notifications.get_station_settings",
                return_value={"callsign": "SQ0BOX", "ssid": "1", "latitude": "50.0", "longitude": "19.0"},
            ), patch(
                "app.services.notifications.get_visible_station_snapshots",
                return_value=[
                    {
                        "origin": "heard",
                        "display_callsign": "SQ6ODL-9",
                        "latitude": "60.0",
                        "longitude": "29.0",
                    }
                ],
            ):
                events = evaluate_radar_notifications(timestamp="2026-01-01T00:00:00+00:00")

            self.assertEqual(len(events), 1)
            self.assertEqual(events[0]["event_type"], "radar_station_match")
            state = fetch_one(
                "SELECT is_inside FROM notification_radar_state WHERE rule_id = ? AND station_key = ?",
                (rule_id, "SQ6ODL-9"),
            )
            assert state is not None
            self.assertEqual(int(state["is_inside"]), 1)

    def test_radar_notification_message_uses_selected_language(self) -> None:
        with temporary_database():
            set_app_setting("app_language", "pl")
            event = build_radar_station_match_event(
                station="SQ9MDD-7",
                matched_rule={"id": 7, "pattern": "*"},
                distance_m=41,
                threshold_m=500,
                latitude="50.0",
                longitude="19.0",
                reference_latitude="49.0",
                reference_longitude="18.0",
                reference_station="SQ9MDD-0",
                timestamp="2026-01-01T00:00:00+00:00",
            )
            self.assertEqual(event["message"], "Radar: SQ9MDD-7 w zasięgu 500 m, obecnie 41 m")
            self.assertNotIn("rule", event["message"].lower())
            self.assertNotIn("reguła", event["message"].lower())

            set_app_setting("app_language", "en")
            distant_event = build_radar_station_match_event(
                station="SQ6ODL-9",
                matched_rule={"id": 7, "pattern": "*"},
                distance_m=18200,
                threshold_m=0,
                latitude="50.0",
                longitude="19.0",
                reference_latitude="49.0",
                reference_longitude="18.0",
                reference_station="SQ9MDD-0",
                timestamp="2026-01-01T00:00:00+00:00",
            )
            self.assertEqual(distant_event["message"], "Radar: detected SQ6ODL-9, currently 18.2 km")

            no_distance_event = build_radar_station_match_event(
                station="SQ6ODL-9",
                matched_rule={"id": 7, "pattern": "*"},
                distance_m=None,
                threshold_m=0,
                latitude="50.0",
                longitude="19.0",
                reference_latitude="49.0",
                reference_longitude="18.0",
                reference_station="SQ9MDD-0",
                timestamp="2026-01-01T00:00:00+00:00",
            )
            self.assertEqual(no_distance_event["message"], "Radar: detected SQ6ODL-9")

    def test_radar_state_transitions_send_once_and_reset(self) -> None:
        with temporary_database():
            ok, error, rule_id = safe_save_notification_radar_rule({"enabled": True, "pattern": "SQ6ODL*", "distance_m": 5000})
            self.assertTrue(ok, error)
            assert rule_id is not None
            set_app_setting("radar_enabled", "1")

            station_settings = {"callsign": "SQ0BOX", "ssid": "1", "latitude": "50.0", "longitude": "19.0"}
            snapshot = {
                "origin": "heard",
                "display_callsign": "SQ6ODL-9",
                "latitude": "50.01",
                "longitude": "19.01",
            }
            with patch("app.services.notifications.get_station_settings", return_value=station_settings), patch(
                "app.services.notifications.get_visible_station_snapshots"
            ) as snapshots_mock:
                snapshots_mock.return_value = [snapshot]
                first_events = evaluate_radar_notifications(timestamp="2026-01-01T00:00:00+00:00")
                state_after_first = fetch_one(
                    "SELECT is_inside, last_matched_at FROM notification_radar_state WHERE rule_id = ? AND station_key = ?",
                    (rule_id, "SQ6ODL-9"),
                )
                snapshots_mock.return_value = [snapshot]
                second_events = evaluate_radar_notifications(timestamp="2026-01-01T00:01:00+00:00")
                state_after_second = fetch_one(
                    "SELECT is_inside, last_matched_at FROM notification_radar_state WHERE rule_id = ? AND station_key = ?",
                    (rule_id, "SQ6ODL-9"),
                )
                snapshots_mock.return_value = []
                third_events = evaluate_radar_notifications(timestamp="2026-01-01T00:02:00+00:00")
                state_after_third = fetch_one(
                    "SELECT is_inside, last_matched_at FROM notification_radar_state WHERE rule_id = ? AND station_key = ?",
                    (rule_id, "SQ6ODL-9"),
                )
                snapshots_mock.return_value = [snapshot]
                fourth_events = evaluate_radar_notifications(timestamp="2026-01-01T00:03:00+00:00")
                state_after_fourth = fetch_one(
                    "SELECT is_inside, last_matched_at FROM notification_radar_state WHERE rule_id = ? AND station_key = ?",
                    (rule_id, "SQ6ODL-9"),
                )

            self.assertEqual(len(first_events), 1)
            self.assertEqual(len(second_events), 0)
            self.assertEqual(len(third_events), 0)
            self.assertEqual(len(fourth_events), 1)
            assert state_after_first is not None
            assert state_after_second is not None
            assert state_after_third is not None
            assert state_after_fourth is not None
            self.assertEqual(int(state_after_first["is_inside"]), 1)
            self.assertEqual(state_after_first["last_matched_at"], "2026-01-01T00:00:00+00:00")
            self.assertEqual(int(state_after_second["is_inside"]), 1)
            self.assertEqual(state_after_second["last_matched_at"], "2026-01-01T00:00:00+00:00")
            self.assertEqual(int(state_after_third["is_inside"]), 0)
            self.assertEqual(state_after_third["last_matched_at"], "2026-01-01T00:00:00+00:00")
            self.assertEqual(int(state_after_fourth["is_inside"]), 1)
            self.assertEqual(state_after_fourth["last_matched_at"], "2026-01-01T00:03:00+00:00")

            radar_logs = fetch_all(
                """
                SELECT message
                FROM event_logs
                WHERE category = 'notifications_radar'
                  AND message LIKE 'SQ6ODL-9 %'
                ORDER BY id ASC
                """
            )
            self.assertEqual(len(radar_logs), 3)
            self.assertIn("wyslano powiadomienie; zalozono blokade ponownej wysylki", radar_logs[0]["message"])
            self.assertIn("wyszedl z zasiegu / wyespirowal czas; zdejmuje blokade", radar_logs[1]["message"])
            self.assertIn("wyslano powiadomienie; zalozono blokade ponownej wysylki", radar_logs[2]["message"])

    def test_radar_ignores_my_station_and_wx_pairs(self) -> None:
        with temporary_database():
            ok, error, rule_id = safe_save_notification_radar_rule({"enabled": True, "pattern": "*", "distance_m": 0})
            self.assertTrue(ok, error)
            assert rule_id is not None
            set_app_setting("radar_enabled", "1")

            station_settings = {"callsign": "SQ0BOX", "ssid": "1", "latitude": "50.0", "longitude": "19.0"}
            snapshots = [
                {"origin": "heard", "display_callsign": "SQ0BOX-1", "latitude": "50.01", "longitude": "19.01"},
                {"origin": "heard", "display_callsign": "SQ0BOX-2", "latitude": "50.01", "longitude": "19.01"},
            ]
            with patch("app.services.notifications.get_station_settings", return_value=station_settings), patch(
                "app.services.notifications.get_wx_config",
                return_value={"enabled": True, "full_callsign": "SQ0BOX-2"},
            ), patch("app.services.notifications.get_visible_station_snapshots", return_value=snapshots):
                events = evaluate_radar_notifications(timestamp="2026-01-01T00:00:00+00:00")

            self.assertEqual(events, [])
            state = fetch_one(
                "SELECT COUNT(*) AS total FROM notification_radar_state WHERE rule_id = ?",
                (rule_id,),
            )
            assert state is not None
            self.assertEqual(int(state["total"]), 0)

    def test_radar_ignored_patterns_skip_matching_stations(self) -> None:
        with temporary_database():
            ok, error, rule_id = safe_save_notification_radar_rule({"enabled": True, "pattern": "*", "distance_m": 200})
            self.assertTrue(ok, error)
            assert rule_id is not None
            save_notification_settings(
                {
                    "radar_enabled": True,
                    "radar_ignored_patterns": "SR*,SQ2IBK-3, SQ9MDD*",
                }
            )
            self.assertEqual(get_notification_settings()["radar_ignored_patterns"], "SR*, SQ2IBK-3, SQ9MDD*")

            station_settings = {"callsign": "SQ0BOX", "ssid": "1", "latitude": "50.0", "longitude": "19.0"}
            snapshots = [
                {"origin": "heard", "display_callsign": "SR1ABC-1", "latitude": "50.0001", "longitude": "19.0001"},
                {"origin": "heard", "display_callsign": "SQ2IBK-3", "latitude": "50.0001", "longitude": "19.0001"},
                {"origin": "heard", "display_callsign": "SQ9MDD-7", "latitude": "50.0001", "longitude": "19.0001"},
            ]
            with patch("app.services.notifications.get_station_settings", return_value=station_settings), patch(
                "app.services.notifications.get_visible_station_snapshots", return_value=snapshots
            ):
                events = evaluate_radar_notifications(timestamp="2026-01-01T00:00:00+00:00")

            self.assertEqual(events, [])
            state = fetch_one(
                "SELECT COUNT(*) AS total FROM notification_radar_state WHERE rule_id = ?",
                (rule_id,),
            )
            assert state is not None
            self.assertEqual(int(state["total"]), 0)

    def test_disabling_radar_clears_block_state_and_radar_logs(self) -> None:
        with temporary_database():
            ok, error, rule_id = safe_save_notification_radar_rule({"enabled": True, "pattern": "*", "distance_m": 0})
            self.assertTrue(ok, error)
            assert rule_id is not None
            set_app_setting("radar_enabled", "1")

            station_settings = {"callsign": "SQ0BOX", "ssid": "1", "latitude": "50.0", "longitude": "19.0"}
            snapshot = {
                "origin": "heard",
                "display_callsign": "SQ6ODL-9",
                "latitude": "50.01",
                "longitude": "19.01",
            }
            with patch("app.services.notifications.get_station_settings", return_value=station_settings), patch(
                "app.services.notifications.get_visible_station_snapshots", return_value=[snapshot]
            ):
                evaluate_radar_notifications(timestamp="2026-01-01T00:00:00+00:00")

            save_notification_settings({"radar_enabled": False, "messages_enabled": False, "messages_include_content": False})

            state_rows = fetch_all("SELECT COUNT(*) AS total FROM notification_radar_state")
            self.assertEqual(int(state_rows[0]["total"]), 0)
            radar_logs = fetch_all(
                """
                SELECT COUNT(*) AS total
                FROM event_logs
                WHERE category = 'notifications_radar'
                  AND (
                        message LIKE '%wyslano powiadomienie%'
                     OR message LIKE '%wyszedl z zasiegu%'
                     OR message LIKE 'Radar:%'
                  )
                """
            )
            self.assertEqual(int(radar_logs[0]["total"]), 0)

    def test_radar_evaluates_local_tx_frames_from_other_ssids(self) -> None:
        with temporary_database():
            ok, error, rule_id = safe_save_notification_radar_rule({"enabled": True, "pattern": "*", "distance_m": 0})
            self.assertTrue(ok, error)
            assert rule_id is not None
            set_app_setting("radar_enabled", "1")

            station_settings = {"callsign": "SQ0BOX", "ssid": "1", "latitude": "50.0", "longitude": "19.0"}
            snapshots = [
                {"origin": "local_tx", "display_callsign": "SQ0BOX-7", "latitude": "50.01", "longitude": "19.01"},
            ]
            with patch("app.services.notifications.get_station_settings", return_value=station_settings), patch(
                "app.services.notifications.get_wx_config",
                return_value={"enabled": False, "full_callsign": "SQ0BOX"},
            ), patch("app.services.notifications.get_visible_station_snapshots", return_value=snapshots):
                events = evaluate_radar_notifications(timestamp="2026-01-01T00:00:00+00:00")

            self.assertEqual(len(events), 1)
            self.assertEqual(events[0]["data"]["station"], "SQ0BOX-7")

    def test_aprs_message_event_omits_content_when_disabled(self) -> None:
        event = build_aprs_message_event(
            sender="SQ0ABC-7",
            destination="APRS",
            text="Secret payload",
            include_content=False,
            message_id=123,
            message_number="01",
            timestamp="2026-01-01T00:00:00+00:00",
        )
        self.assertEqual(event["event_type"], "aprs_message")
        self.assertEqual(event["data"]["source"], "SQ0ABC-7")
        self.assertEqual(event["data"]["destination"], "APRS")
        self.assertFalse(event["data"]["content_included"])
        self.assertIsNone(event["data"]["text"])

    def test_disabled_transport_is_not_sent(self) -> None:
        with temporary_database():
            ok, error, transport_id = safe_save_notification_transport(
                {"name": "Disabled webhook", "transport_type": "webhook", "enabled": False}
            )
            self.assertTrue(ok, error)
            assert transport_id is not None
            set_app_setting("messages_enabled", "1")
            set_app_setting("messages_include_content", "1")
            event = build_aprs_message_event(
                sender="SQ0ABC-7",
                destination="APRS",
                text="Hello",
                include_content=True,
                timestamp="2026-01-01T00:00:00+00:00",
            )
            with patch("app.services.notifications._deliver_event_to_transport") as deliver_mock:
                _send_notification_event(event)
            deliver_mock.assert_not_called()

    def test_telegram_bot_token_is_loaded_for_editing(self) -> None:
        with temporary_database():
            ok, error, transport_id = safe_save_notification_transport(
                {
                    "name": "Telegram transport",
                    "transport_type": "telegram",
                    "enabled": True,
                    "bot_token": "123456:ABCDEF",
                    "chat_id": "-100123",
                }
            )
            self.assertTrue(ok, error)
            assert transport_id is not None

            page_data = get_notifications_page_data(edit_transport_id=transport_id)
            self.assertEqual(page_data["notification_transport_form"]["bot_token"], "123456:ABCDEF")

    def test_disabled_message_and_radar_notifications_do_not_queue(self) -> None:
        with temporary_database():
            set_app_setting("messages_enabled", "0")
            set_app_setting("radar_enabled", "0")
            with patch("app.services.notifications._NOTIFICATION_EXECUTOR.submit") as submit_mock:
                queue_aprs_message_notification(sender="SQ0ABC-7", destination="APRS", text="Hello")
                queue_radar_notifications()
            submit_mock.assert_not_called()

    def test_ipv4_option_migrates_existing_transports_and_survives_reinitialization(self) -> None:
        with temporary_database() as database_path:
            payload = {
                "name": "Telegram transport",
                "transport_type": "telegram",
                "enabled": True,
                "bot_token": "123456:ABCDEF",
                "chat_id": "-100123",
            }
            ok, error, transport_id = safe_save_notification_transport(payload)
            self.assertTrue(ok, error)
            with sqlite3.connect(database_path) as connection:
                connection.execute("ALTER TABLE notification_transports DROP COLUMN force_ipv4")

            init_db()
            row = fetch_one("SELECT * FROM notification_transports WHERE id = ?", (transport_id,))
            self.assertEqual(row["force_ipv4"], 0)
            self.assertEqual(row["bot_token"], payload["bot_token"])
            self.assertEqual(row["chat_id"], payload["chat_id"])

            ok, error, _ = safe_save_notification_transport({**payload, "force_ipv4": True}, transport_id=transport_id)
            self.assertTrue(ok, error)
            init_db()
            page = get_notifications_page_data(edit_transport_id=transport_id)
            self.assertTrue(page["notification_transport_form"]["force_ipv4"])

    def test_telegram_ipv4_checkbox_can_be_enabled_and_unchecked_via_form(self) -> None:
        from fastapi.testclient import TestClient

        from app.dependencies import get_current_user
        from app.main import app
        from app.models import UserIdentity

        with temporary_database():
            app.dependency_overrides[get_current_user] = lambda: UserIdentity(
                id=1, username="admin", role="admin", is_active=True
            )
            try:
                client = TestClient(app)
                payload = {
                    "name": "Telegram transport",
                    "transport_type": "telegram",
                    "enabled": "1",
                    "bot_token": "123456:ABCDEF",
                    "chat_id": "-100123",
                }
                headers = {"X-Requested-With": "XMLHttpRequest"}
                for ipv4_enabled in (False, True, False):
                    with self.subTest(ipv4_enabled=ipv4_enabled):
                        submitted = {**payload, "force_ipv4": "1"} if ipv4_enabled else dict(payload)
                        response = client.post("/notifications/transports", headers=headers, data=submitted)
                        self.assertEqual(response.status_code, 200, response.text)
                        row = fetch_one("SELECT * FROM notification_transports WHERE name = ?", (payload["name"],))
                        payload["transport_id"] = str(row["id"])
                        self.assertEqual(bool(row["force_ipv4"]), ipv4_enabled)
                        page = client.get(f"/notifications?edit_transport={row['id']}")
                        self.assertEqual(page.context["notification_transport_form"]["force_ipv4"], ipv4_enabled)
                        checkbox = page.text.split('name="force_ipv4"', 1)[1].split(">", 1)[0]
                        self.assertEqual("checked" in checkbox, ipv4_enabled)
                        self.assertNotIn("disabled", checkbox)

                # Validation failure must keep the user's checkbox selection.
                response = client.post(
                    "/notifications/transports", data={**payload, "name": "", "force_ipv4": "1"}
                )
                self.assertEqual(response.status_code, 400)
                self.assertTrue(response.context["notification_transport_form"]["force_ipv4"])

                # Switching to a webhook clears the Telegram-only option.
                response = client.post(
                    "/notifications/transports",
                    headers=headers,
                    data={**payload, "transport_type": "webhook", "url": "https://example.invalid", "force_ipv4": "1"},
                )
                self.assertEqual(response.status_code, 200)
                row = fetch_one("SELECT force_ipv4 FROM notification_transports WHERE id = ?", (payload["transport_id"],))
                self.assertEqual(row["force_ipv4"], 0)
            finally:
                app.dependency_overrides.pop(get_current_user, None)

    def test_alarm_group_message_is_not_queued_for_notification_transports(self) -> None:
        with temporary_database():
            save_aprs_alarm_groups("PL-WARN")
            set_app_setting("messages_enabled", "1")
            set_app_setting("messages_include_content", "1")

            with patch(
                "app.services.notifications._NOTIFICATION_EXECUTOR.submit"
            ) as submit_mock:
                queue_aprs_message_notification(
                    sender="PLWXSR",
                    destination="PL-WARN",
                    text="310100z,TSTORM1,1465",
                )

            submit_mock.assert_not_called()

    def test_queued_alarm_group_event_is_blocked_before_transport_delivery(self) -> None:
        with temporary_database():
            save_aprs_alarm_groups("PL-WARN")
            set_app_setting("messages_enabled", "1")
            event = build_aprs_message_event(
                sender="PLWXSR",
                destination="PL-WARN",
                text="310100z,TSTORM1,1465",
                include_content=True,
                timestamp="2026-01-30T00:01:00+00:00",
            )

            with patch(
                "app.services.notifications.list_notification_transports",
                return_value=[{"id": 1, "name": "Enabled", "enabled": True}],
            ) as transports_mock, patch(
                "app.services.notifications._deliver_event_to_transport"
            ) as deliver_mock:
                _send_notification_event(event)

            transports_mock.assert_not_called()
            deliver_mock.assert_not_called()

    def test_regular_message_still_queues_notification(self) -> None:
        with temporary_database():
            save_aprs_alarm_groups("PL-WARN")
            set_app_setting("messages_enabled", "1")

            with patch(
                "app.services.notifications._NOTIFICATION_EXECUTOR.submit"
            ) as submit_mock:
                queue_aprs_message_notification(
                    sender="SQ0ABC-7",
                    destination="APRS",
                    text="Hello",
                )

            submit_mock.assert_called_once()

    def test_notifications_template_includes_help_viewer(self) -> None:
        template_source = Path("app/templates/notifications.html").read_text(encoding="utf-8")
        self.assertIn("static/css/help-viewer.css", template_source)
        self.assertIn('data-help-page="application/notifications"', template_source)
        self.assertIn('class="help-icon-button page-help-button"', template_source)
        self.assertIn('include "partials/help_modal.html"', template_source)
        self.assertIn("static/js/help-viewer.js", template_source)
        for language in ("pl", "en", "es", "de"):
            self.assertTrue(Path(f"help/application/notifications.{language}.md").exists())

    def test_notification_actions_use_shared_progress_and_confirmation_modals(self) -> None:
        template_source = Path("app/templates/notifications.html").read_text(encoding="utf-8")
        self.assertIn('id="notifications-action-progress"', template_source)
        self.assertIn('id="notifications-action-confirm"', template_source)
        self.assertIn("settings-progress-backdrop", template_source)
        self.assertIn("settings-progress-modal", template_source)
        self.assertIn("data-notifications-modal-action", template_source)
        self.assertIn("data-notifications-confirm", template_source)
        self.assertNotIn("onclick=\"return confirm(", template_source)
        self.assertIn('"X-Requested-With": "XMLHttpRequest"', template_source)
        self.assertIn('"Accept": "application/json"', template_source)
        self.assertIn('id="notification-transports"', template_source)
        self.assertIn('id="notification-settings"', template_source)
        self.assertIn('id="notification-radar-rules"', template_source)
        self.assertIn("?edit_transport={{ transport.id }}#notification-transports", template_source)
        self.assertIn("?edit_rule={{ rule.id }}#notification-radar-rules", template_source)

    def test_notification_ajax_save_returns_modal_result_payload(self) -> None:
        with temporary_database():
            from fastapi.testclient import TestClient

            from app.dependencies import get_current_user
            from app.main import app
            from app.models import UserIdentity

            app.dependency_overrides[get_current_user] = lambda: UserIdentity(
                id=1,
                username="admin",
                role="admin",
                is_active=True,
            )
            try:
                client = TestClient(app)
                page = client.get("/notifications")
                self.assertEqual(page.status_code, 200)
                self.assertIn('id="notifications-action-progress"', page.text)

                response = client.post(
                    "/notifications/settings",
                    headers={"X-Requested-With": "XMLHttpRequest", "Accept": "application/json"},
                    data={
                        "messages_enabled": "1",
                        "messages_include_content": "1",
                        "radar_enabled": "1",
                        "radar_ignored_patterns": "SR*",
                    },
                )
                self.assertEqual(response.status_code, 200)
                self.assertEqual(
                    response.json(),
                    {
                        "ok": True,
                        "message": "Notification settings updated.",
                        "reload": True,
                        "redirect": "/notifications#notification-settings",
                    },
                )
            finally:
                app.dependency_overrides.pop(get_current_user, None)


if __name__ == "__main__":
    unittest.main()
