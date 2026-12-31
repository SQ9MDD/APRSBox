import contextlib
import os
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path
from unittest.mock import patch

from app.db import execute, fetch_one, init_db
from app.services.band_condition import (
    _confidence_score,
    _evaluate_hour,
    _limit_condition_by_confidence,
    _model_progress,
    _same_hour_baseline_weight,
    _score_condition,
    aggregate_band_condition_bucket,
    finalize_band_condition_hours,
    format_band_label,
    get_band_condition_history,
    get_band_condition_snapshot,
    get_dashboard_band_condition_snapshot,
    monitored_band_options,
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


def insert_interface(*, band: str) -> int:
    execute(
        """
        INSERT INTO modems(
            name, modem_type, band, device_path, enabled, notes, created_at, updated_at
        )
        VALUES (?, 'TCP', ?, '127.0.0.1:8001', 1, '', ?, ?)
        """,
        (f"RF-{band or 'off'}", band, "2026-01-01T00:00:00+00:00", "2026-01-01T00:00:00+00:00"),
    )
    row = fetch_one("SELECT id FROM modems WHERE name = ?", (f"RF-{band or 'off'}",))
    assert row is not None
    return int(row["id"])


def insert_normal_band_history(
    *,
    interface_id: int,
    band: str,
    assessed_hour: datetime,
    hours: int,
) -> None:
    for offset in range(hours, 0, -1):
        history_hour = assessed_hour - timedelta(hours=offset)
        execute(
            """
            INSERT INTO band_condition_hourly(
                hour_start_utc, interface_id, interface_name, band,
                condition_index, confidence_score, fixed_station_count,
                positioned_station_count, direct_station_count,
                median_distance_km, p90_distance_km, max_confirmed_distance_km,
                normal_station_count, normal_p90_distance_km,
                far_station_count, very_far_station_count, new_area_count,
                history_hours, created_at
            )
            VALUES (?, ?, ?, ?, 2, 0.3, 10, 10, 8,
                    70, 100, 110, 10, 100, 0, 0, 0, ?, ?)
            """,
            (
                history_hour.isoformat(),
                interface_id,
                f"RF-{band}",
                band,
                hours - offset,
                history_hour.isoformat(),
            ),
        )
    # Establish a direct historical baseline before the current UTC day.
    for hours_before_midnight in (1, 2):
        insert_fixed_station_observations(
            interface_id=interface_id, band=band,
            hour_start=assessed_hour.replace(hour=0) - timedelta(hours=hours_before_midnight),
            count=10, segment_mask=7,
        )


def insert_fixed_station_observations(
    *,
    interface_id: int,
    band: str,
    hour_start: datetime,
    count: int,
    segment_mask: int,
) -> None:
    for index in range(count):
        execute(
            """
            INSERT INTO band_condition_station_hours(
                hour_start_utc, interface_id, interface_name, band,
                station_key, segment_mask, direct_segment_mask,
                fixed_hint, mobile_hint, latitude, longitude, distance_km,
                direct_latitude, direct_longitude, direct_distance_km, direct_position_segment_mask, updated_at
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, 1, 0, ?, ?, 100, ?, ?, 100, ?, ?)
            """,
            (
                hour_start.isoformat(),
                interface_id,
                f"RF-{band}",
                band,
                f"SP5B{index:02d}",
                segment_mask,
                segment_mask,
                52.0 + (index / 1000.0),
                21.0 + (index / 1000.0),
                52.0 + (index / 1000.0),
                21.0 + (index / 1000.0),
                segment_mask,
                hour_start.isoformat(),
            ),
        )


def insert_radio_activity(
    *,
    interface_id: int,
    band: str,
    bucket_start: datetime,
    rx_total: int,
) -> None:
    execute(
        """
        INSERT INTO radio_activity_5m(
            bucket_start_utc, bucket_end_utc, interface_id, source_name,
            rx_total, created_at_utc, updated_at_utc
        )
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """,
        (
            bucket_start.isoformat(),
            (bucket_start + timedelta(minutes=5)).isoformat(),
            interface_id,
            f"RF-{band}",
            rx_total,
            bucket_start.isoformat(),
            bucket_start.isoformat(),
        ),
    )


class BandConditionHelpersTests(unittest.TestCase):
    def test_dashboard_snapshot_uses_the_same_current_snapshot_as_the_page(self) -> None:
        expected = {
            "generated_at": "2026-05-04T10:00:00+00:00",
            "interfaces": [{"interface_id": 7, "condition_index": 2}],
            "bands": [{"interface_id": 7, "condition_index": 2}],
        }

        with patch("app.services.band_condition.get_band_condition_snapshot", return_value=expected):
            self.assertEqual(get_dashboard_band_condition_snapshot(), expected)

    def test_interface_assessment_defaults_to_disabled_and_supports_only_requested_bands(self) -> None:
        self.assertEqual(
            [item["value"] for item in monitored_band_options()],
            ["", "2m", "70cm"],
        )

    def test_format_band_label_preserves_supported_band_names(self) -> None:
        self.assertEqual(format_band_label("2m"), "2m")
        self.assertEqual(format_band_label("70cm"), "70cm")

    def test_w_scale_prioritizes_geographic_opening_evidence(self) -> None:
        common = {
            "normal_station_count": 10.0,
            "normal_p90_distance_km": 120.0,
            "rx_total": 30,
        }
        self.assertEqual(
            _score_condition(
                **common,
                fixed_station_count=17,
                current_p90_distance_km=260.0,
                far_station_count=6,
                confirmed_far_station_count=4,
                very_far_station_count=4,
                confirmed_very_far_station_count=2,
                new_area_count=3,
            ),
            (5, "very_strong_multi_area_opening"),
        )
        self.assertEqual(
            _score_condition(
                **common,
                fixed_station_count=11,
                current_p90_distance_km=230.0,
                far_station_count=1,
                confirmed_far_station_count=1,
                very_far_station_count=1,
                confirmed_very_far_station_count=1,
                new_area_count=1,
            ),
            (3, "confirmed_far"),
        )
        self.assertEqual(
            _score_condition(
                **common,
                fixed_station_count=11,
                current_p90_distance_km=230.0,
                far_station_count=2,
                confirmed_far_station_count=2,
                very_far_station_count=2,
                confirmed_very_far_station_count=2,
                new_area_count=1,
            ),
            (4, "confirmed_very_far"),
        )
        self.assertEqual(
            _score_condition(
                **common,
                fixed_station_count=14,
                current_p90_distance_km=130.0,
                far_station_count=0,
                confirmed_far_station_count=0,
                very_far_station_count=0,
                confirmed_very_far_station_count=0,
                new_area_count=0,
            ),
            (2, "within_learned_normal"),
        )
        self.assertEqual(
            _score_condition(
                **common,
                fixed_station_count=10,
                current_p90_distance_km=120.0,
                far_station_count=0,
                confirmed_far_station_count=0,
                very_far_station_count=0,
                confirmed_very_far_station_count=0,
                new_area_count=0,
            ),
            (2, "within_learned_normal"),
        )

    def test_w_scale_keeps_degradation_coarse(self) -> None:
        common = {
            "normal_station_count": 10.0,
            "current_p90_distance_km": 80.0,
            "normal_p90_distance_km": 120.0,
            "far_station_count": 0,
            "confirmed_far_station_count": 0,
            "very_far_station_count": 0,
            "confirmed_very_far_station_count": 0,
            "new_area_count": 0,
            "rx_total": 10,
        }
        self.assertEqual(
            _score_condition(**common, fixed_station_count=5),
            (1, "station_count_degraded"),
        )
        self.assertEqual(
            _score_condition(**common, fixed_station_count=2),
            (0, "station_count_severely_degraded"),
        )
        self.assertEqual(
            _score_condition(**{**common, "rx_total": 0}, fixed_station_count=0),
            (None, "no_rf_activity"),
        )

    def test_same_hour_baseline_is_blended_only_after_a_week(self) -> None:
        self.assertEqual(_same_hour_baseline_weight(6), 0.0)
        self.assertEqual(_same_hour_baseline_weight(7), 0.125)
        self.assertEqual(_same_hour_baseline_weight(10), 0.5)
        self.assertEqual(_same_hour_baseline_weight(13), 0.875)
        self.assertEqual(_same_hour_baseline_weight(14), 1.0)

    def test_three_same_hour_rows_do_not_replace_the_broad_distance_baseline(self) -> None:
        with temporary_database():
            interface_id = insert_interface(band="2m")
            assessed_hour = datetime(2026, 5, 4, 14, 0, tzinfo=timezone.utc)
            insert_normal_band_history(
                interface_id=interface_id,
                band="2m",
                assessed_hour=assessed_hour,
                hours=72,
            )

            for offset in range(72, 0, -1):
                history_hour = assessed_hour - timedelta(hours=offset)
                distances = [float(value) for value in range(5, 15)]
                if history_hour.hour != assessed_hour.hour:
                    distances.extend(float(value) for value in range(100, 200, 10))
                for index, distance in enumerate(distances):
                    station_prefix = "LOCAL" if index < 10 else "FAR"
                    station_index = index if index < 10 else index - 10
                    execute(
                        """
                        INSERT INTO band_condition_station_hours(
                            hour_start_utc, interface_id, interface_name, band,
                            station_key, segment_mask, direct_segment_mask,
                            fixed_hint, mobile_hint, latitude, longitude, distance_km, updated_at
                        )
                        VALUES (?, ?, 'RF-2m', '2m', ?, 7, 7, 1, 0, 52, 21, ?, ?)
                        """,
                        (
                            history_hour.isoformat(),
                            interface_id,
                            f"SP5{station_prefix}{station_index:02d}",
                            distance,
                            history_hour.isoformat(),
                        ),
                    )

            for index in range(10):
                execute(
                    """
                    INSERT INTO band_condition_station_hours(
                        hour_start_utc, interface_id, interface_name, band,
                        station_key, segment_mask, direct_segment_mask,
                        fixed_hint, mobile_hint, latitude, longitude, distance_km, updated_at
                    )
                    VALUES (?, ?, 'RF-2m', '2m', ?, 7, 7, 1, 0, 52, 21, 40, ?)
                    """,
                    (
                        assessed_hour.isoformat(),
                        interface_id,
                        f"SP5CURRENT{index:02d}",
                        assessed_hour.isoformat(),
                    ),
                )
            execute("""UPDATE band_condition_station_hours SET direct_latitude=latitude,
                direct_longitude=longitude, direct_distance_km=distance_km, direct_position_segment_mask=direct_segment_mask
                WHERE interface_id=? AND hour_start_utc=?""", (interface_id, assessed_hour.isoformat()))
            insert_radio_activity(
                interface_id=interface_id,
                band="2m",
                bucket_start=assessed_hour,
                rx_total=50,
            )

            evaluation = _evaluate_hour(
                interface_id=interface_id,
                interface_name="RF-2m",
                band="2m",
                hour_start=assessed_hour,
            )

            self.assertGreater(evaluation["normal_p90_distance_km"], 150.0)
            self.assertEqual(evaluation["far_station_count"], 0)
            self.assertEqual(evaluation["condition_index"], 2)

    def test_confidence_limits_high_assessments_until_the_model_matures(self) -> None:
        self.assertEqual(_limit_condition_by_confidence(5, 0.39), 2)
        self.assertEqual(_limit_condition_by_confidence(5, 0.40), 3)
        self.assertEqual(_limit_condition_by_confidence(5, 0.59), 3)
        self.assertEqual(_limit_condition_by_confidence(5, 0.60), 4)
        self.assertEqual(_limit_condition_by_confidence(5, 0.74), 4)
        self.assertEqual(_limit_condition_by_confidence(5, 0.75), 5)
        self.assertEqual(_limit_condition_by_confidence(1, 0.20), 1)
        self.assertIsNone(_limit_condition_by_confidence(None, 1.0))

    def test_confidence_increases_with_history_and_station_coverage(self) -> None:
        early = _confidence_score(
            history_hours=24,
            history_span_hours=24,
            baseline_rows=12,
            stable_station_count=3,
            positioned_ratio=0.4,
            current_segment_count=3,
            fixed_station_count=4,
        )
        mature = _confidence_score(
            history_hours=24 * 28,
            history_span_hours=24 * 28,
            baseline_rows=14,
            stable_station_count=16,
            positioned_ratio=0.9,
            current_segment_count=10,
            fixed_station_count=18,
        )
        self.assertGreater(mature, early)
        self.assertLess(early, 0.6)
        self.assertGreater(mature, 0.85)

    def test_confidence_is_conservatively_capped_by_model_age(self) -> None:
        rich_observations = {
            "baseline_rows": 14,
            "stable_station_count": 16,
            "positioned_ratio": 1.0,
            "current_segment_count": 12,
            "fixed_station_count": 20,
        }
        first_hours = _confidence_score(
            history_hours=3,
            history_span_hours=2.4,
            **rich_observations,
        )
        first_day = _confidence_score(
            history_hours=24,
            history_span_hours=24,
            **rich_observations,
        )
        first_week = _confidence_score(
            history_hours=7 * 24,
            history_span_hours=7 * 24,
            **rich_observations,
        )
        first_month = _confidence_score(
            history_hours=30 * 24,
            history_span_hours=30 * 24,
            **rich_observations,
        )

        self.assertAlmostEqual(first_hours, 0.03, places=3)
        self.assertAlmostEqual(first_day, 0.30, places=3)
        self.assertAlmostEqual(first_week, 0.55, places=3)
        self.assertAlmostEqual(first_month, 0.90, places=3)

    def test_first_assessment_appears_after_24_hours_and_starts_conservatively(self) -> None:
        with temporary_database():
            interface_id = insert_interface(band="2m")
            assessed_hour = datetime(2026, 5, 4, 1, 0, tzinfo=timezone.utc)

            for offset in range(24, 1, -1):
                history_hour = assessed_hour - timedelta(hours=offset)
                execute(
                    """
                    INSERT INTO band_condition_hourly(
                        hour_start_utc, interface_id, interface_name, band,
                        condition_index, confidence_score, fixed_station_count,
                        positioned_station_count, direct_station_count,
                        median_distance_km, p90_distance_km, max_confirmed_distance_km,
                        normal_station_count, normal_p90_distance_km,
                        far_station_count, very_far_station_count, new_area_count,
                        history_hours, created_at
                    )
                    VALUES (?, ?, 'RF-2m', '2m', 2, 0.3, 10, 10, 8,
                            70, 100, 110, 10, 100, 0, 0, 0, ?, ?)
                    """,
                    (
                        history_hour.isoformat(),
                        interface_id,
                        24 - offset,
                        history_hour.isoformat(),
                    ),
                )

            for hours_before_midnight in (1, 2):
                insert_fixed_station_observations(interface_id=interface_id, band="2m",
                    hour_start=assessed_hour.replace(hour=0) - timedelta(hours=hours_before_midnight),
                    count=10, segment_mask=7)

            station_distances = [55, 65, 70, 75, 80, 90, 100, 280, 310, 340, 370, 410]
            station_locations = [
                (52.0, 21.0),
                (52.1, 21.1),
                (52.2, 21.2),
                (52.3, 21.3),
                (52.4, 21.4),
                (52.5, 21.5),
                (52.6, 21.6),
                (54.0, 18.0),
                (55.0, 14.0),
                (54.0, 24.0),
                (57.0, 20.0),
                (56.0, 26.0),
            ]
            for index, (distance, location) in enumerate(zip(station_distances, station_locations)):
                execute(
                    """
                    INSERT INTO band_condition_station_hours(
                        hour_start_utc, interface_id, interface_name, band,
                        station_key, segment_mask, direct_segment_mask,
                        fixed_hint, mobile_hint, latitude, longitude, distance_km, updated_at
                    )
                    VALUES (?, ?, 'RF-2m', '2m', ?, 7, 7, 1, 0, ?, ?, ?, ?)
                    """,
                    (
                        assessed_hour.isoformat(),
                        interface_id,
                        f"SP5T{index:02d}",
                        location[0],
                        location[1],
                        distance,
                        assessed_hour.isoformat(),
                    ),
                )
            execute(
                """
                INSERT INTO radio_activity_5m(
                    bucket_start_utc, bucket_end_utc, interface_id, source_name,
                    rx_total, created_at_utc, updated_at_utc
                )
                VALUES (?, ?, ?, 'RF-2m', 50, ?, ?)
                """,
                (
                    assessed_hour.isoformat(),
                    (assessed_hour + timedelta(minutes=5)).isoformat(),
                    interface_id,
                    assessed_hour.isoformat(),
                    assessed_hour.isoformat(),
                ),
            )

            execute("""UPDATE band_condition_station_hours SET direct_latitude=latitude,
                direct_longitude=longitude, direct_distance_km=distance_km, direct_position_segment_mask=direct_segment_mask
                WHERE interface_id=? AND hour_start_utc=?""", (interface_id, assessed_hour.isoformat()))
            too_early = _evaluate_hour(
                interface_id=interface_id,
                interface_name="RF-2m",
                band="2m",
                hour_start=assessed_hour,
            )
            self.assertFalse(too_early["model_ready"])
            self.assertIsNone(too_early["condition_index"])

            final_history_hour = assessed_hour - timedelta(hours=1)
            execute(
                """
                INSERT INTO band_condition_hourly(
                    hour_start_utc, interface_id, interface_name, band,
                    condition_index, confidence_score, fixed_station_count,
                    positioned_station_count, direct_station_count,
                    median_distance_km, p90_distance_km, max_confirmed_distance_km,
                    normal_station_count, normal_p90_distance_km,
                    far_station_count, very_far_station_count, new_area_count,
                    history_hours, created_at
                )
                VALUES (?, ?, 'RF-2m', '2m', 2, 0.3, 10, 10, 8,
                        70, 100, 110, 10, 100, 0, 0, 0, 23, ?)
                """,
                (
                    final_history_hour.isoformat(),
                    interface_id,
                    final_history_hour.isoformat(),
                ),
            )
            ready = _evaluate_hour(
                interface_id=interface_id,
                interface_name="RF-2m",
                band="2m",
                hour_start=assessed_hour,
            )
            self.assertTrue(ready["model_ready"])
            self.assertEqual(ready["history_hours"], 24)
            self.assertEqual(ready["data_hours"], 24)
            self.assertEqual(ready["condition_index"], 2)
            self.assertEqual(ready["confidence_percent"], 30)

            execute(
                """
                INSERT INTO band_condition_station_profiles(
                    interface_id, band, station_key, first_heard_at, last_heard_at,
                    observed_hours, direct_hours, positioned_hours, fixed_hours, mobile_hours,
                    latitude, longitude, distance_km, updated_at
                )
                VALUES (?, '2m', 'SP5BASE', ?, ?, 8, 6, 8, 8, 0, 52.5, 21.5, 42, ?)
                """,
                (
                    interface_id,
                    (assessed_hour - timedelta(hours=20)).isoformat(),
                    (assessed_hour - timedelta(hours=1)).isoformat(),
                    assessed_hour.isoformat(),
                ),
            )
            progress = _model_progress(
                interface_id,
                "2m",
                assessed_hour,
                model_ready=True,
            )
            self.assertEqual(progress["model_stage_label"], "Initial assessment")
            self.assertEqual(progress["first_assessment_percent"], 100)
            self.assertEqual(progress["maturity_percent"], 3)
            self.assertEqual(progress["days_to_mature"], 29)
            self.assertEqual(progress["data_hours"], 24)
            self.assertEqual(progress["learned_station_count"], 1)
            self.assertEqual(progress["learned_positioned_station_count"], 1)
            self.assertEqual(progress["repeatable_station_count"], 1)

    def test_same_hour_baseline_does_not_make_a_ready_model_unready(self) -> None:
        with temporary_database():
            interface_id = insert_interface(band="2m")
            assessed_hour = datetime(2026, 5, 4, 14, 0, tzinfo=timezone.utc)
            insert_normal_band_history(
                interface_id=interface_id,
                band="2m",
                assessed_hour=assessed_hour,
                hours=72,
            )
            insert_fixed_station_observations(
                interface_id=interface_id,
                band="2m",
                hour_start=assessed_hour,
                count=10,
                segment_mask=7,
            )
            insert_radio_activity(
                interface_id=interface_id,
                band="2m",
                bucket_start=assessed_hour,
                rx_total=50,
            )

            evaluation = _evaluate_hour(
                interface_id=interface_id,
                interface_name="RF-2m",
                band="2m",
                hour_start=assessed_hour,
            )

            self.assertEqual(evaluation["history_hours"], 72)
            self.assertTrue(evaluation["model_ready"])
            self.assertEqual(evaluation["condition_index"], 2)
            self.assertEqual(evaluation["label"], "Normal conditions")
            self.assertEqual(evaluation["rx_total"], 50)

    def test_recent_unscored_hour_with_rf_is_recalculated_for_snapshot_fallback(self) -> None:
        with temporary_database():
            interface_id = insert_interface(band="2m")
            current_hour = datetime(2026, 5, 4, 15, 0, tzinfo=timezone.utc)
            saved_hour = current_hour - timedelta(hours=1)
            insert_normal_band_history(
                interface_id=interface_id,
                band="2m",
                assessed_hour=saved_hour,
                hours=72,
            )
            insert_fixed_station_observations(
                interface_id=interface_id,
                band="2m",
                hour_start=saved_hour,
                count=10,
                segment_mask=0xFFF,
            )
            insert_radio_activity(
                interface_id=interface_id,
                band="2m",
                bucket_start=saved_hour,
                rx_total=50,
            )
            execute(
                """
                INSERT INTO band_condition_hourly(
                    hour_start_utc, interface_id, interface_name, band,
                    condition_index, confidence_score, fixed_station_count,
                    positioned_station_count, direct_station_count,
                    median_distance_km, p90_distance_km, max_confirmed_distance_km,
                    normal_station_count, normal_p90_distance_km,
                    far_station_count, very_far_station_count, new_area_count,
                    history_hours, created_at
                )
                VALUES (?, ?, 'RF-2m', '2m', NULL, 0.4, 10, 10, 10,
                        100, 100, 100, 10, 100, 0, 0, 0, 72, ?)
                """,
                (saved_hour.isoformat(), interface_id, current_hour.isoformat()),
            )
            execute("UPDATE band_condition_hourly SET model_version=2 WHERE interface_id=? AND hour_start_utc=?", (interface_id, saved_hour.isoformat()))
            insert_fixed_station_observations(
                interface_id=interface_id,
                band="2m",
                hour_start=current_hour,
                count=1,
                segment_mask=1,
            )
            insert_radio_activity(
                interface_id=interface_id,
                band="2m",
                bucket_start=current_hour,
                rx_total=5,
            )

            snapshot = get_band_condition_snapshot(
                now_utc=current_hour + timedelta(minutes=6),
            )["interfaces"][0]

            self.assertEqual(snapshot["hour_start_utc"], saved_hour.isoformat())
            self.assertTrue(snapshot["model_ready"])
            self.assertEqual(snapshot["condition_index"], 2)
            self.assertEqual(snapshot["label"], "Normal conditions")
            self.assertEqual(snapshot["fixed_station_count"], 10)
            self.assertEqual(snapshot["rx_total"], 50)
            self.assertEqual(snapshot["service_data"]["hour_start_utc"], saved_hour.isoformat())
            self.assertEqual(snapshot["service_data"]["fixed_station_count"], 10)
            self.assertEqual(snapshot["service_data"]["rx_total"], 50)
            self.assertIn("baseline_hour_count", snapshot["service_data"])
            self.assertIn("baseline_distance_median_km", snapshot["service_data"])

            finalization = finalize_band_condition_hours(
                now_utc=current_hour + timedelta(minutes=30),
            )
            repaired = fetch_one(
                """
                SELECT condition_index
                FROM band_condition_hourly
                WHERE hour_start_utc = ? AND interface_id = ? AND band = '2m'
                """,
                (saved_hour.isoformat(), interface_id),
            )
            self.assertEqual(finalization["repaired_hours"], 1)
            self.assertIsNotNone(repaired)
            self.assertEqual(int((repaired or {"condition_index": -1})["condition_index"]), 2)

    def test_snapshot_evaluates_previous_closed_hour_before_aggregator_saves_it(self) -> None:
        with temporary_database():
            interface_id = insert_interface(band="2m")
            current_hour = datetime(2026, 5, 4, 15, 0, tzinfo=timezone.utc)
            previous_hour = current_hour - timedelta(hours=1)
            insert_normal_band_history(
                interface_id=interface_id,
                band="2m",
                assessed_hour=previous_hour,
                hours=72,
            )
            insert_fixed_station_observations(
                interface_id=interface_id,
                band="2m",
                hour_start=previous_hour,
                count=10,
                segment_mask=0xFFF,
            )
            insert_radio_activity(
                interface_id=interface_id,
                band="2m",
                bucket_start=previous_hour,
                rx_total=50,
            )

            snapshot = get_band_condition_snapshot(
                now_utc=current_hour + timedelta(minutes=4),
            )["interfaces"][0]

            self.assertEqual(snapshot["hour_start_utc"], previous_hour.isoformat())
            self.assertTrue(snapshot["model_ready"])
            self.assertEqual(snapshot["condition_index"], 2)
            self.assertEqual(snapshot["label"], "Normal conditions")
            self.assertEqual(snapshot["fixed_station_count"], 10)
            self.assertEqual(snapshot["rx_total"], 50)

    def test_snapshot_does_not_reuse_stale_index_when_previous_hour_has_no_rf(self) -> None:
        with temporary_database():
            interface_id = insert_interface(band="2m")
            current_hour = datetime(2026, 5, 4, 15, 0, tzinfo=timezone.utc)
            previous_hour = current_hour - timedelta(hours=1)
            insert_normal_band_history(
                interface_id=interface_id,
                band="2m",
                assessed_hour=previous_hour,
                hours=72,
            )

            snapshot = get_band_condition_snapshot(
                now_utc=current_hour + timedelta(minutes=4),
            )["interfaces"][0]

            self.assertEqual(snapshot["hour_start_utc"], current_hour.isoformat())
            self.assertTrue(snapshot["model_ready"])
            self.assertIsNone(snapshot["condition_index"])
            self.assertEqual(snapshot["label"], "No current RF data")

    def test_disabled_interface_does_not_collect_band_condition_rows(self) -> None:
        with temporary_database():
            interface_id = insert_interface(band="")
            bucket_start = datetime(2026, 5, 4, 10, 0, tzinfo=timezone.utc)
            execute(
                """
                INSERT INTO traffic_frames(
                    source, source_kind, interface_id, direction, band, format, line,
                    port, command, length, hex, created_at
                )
                VALUES ('RF-off', 'rf', ?, 'RX', '', 'TNC2', ?, '', '', 40, '', ?)
                """,
                (
                    interface_id,
                    "SP5ABC>APRS:!5223.45N/02101.23E>Test",
                    (bucket_start + timedelta(minutes=1)).isoformat(),
                ),
            )
            result = aggregate_band_condition_bucket(
                bucket_start_utc=bucket_start,
                bucket_end_utc=bucket_start + timedelta(minutes=5),
            )
            self.assertEqual(result["stations"], 0)
            row = fetch_one("SELECT COUNT(*) AS total FROM band_condition_station_hours")
            self.assertEqual(int((row or {"total": -1})["total"]), 0)

    def test_monitored_interface_collects_one_hourly_station_mask_with_distance(self) -> None:
        with temporary_database():
            interface_id = insert_interface(band="2m")
            execute(
                "UPDATE station_settings SET latitude = '52.2297', longitude = '21.0122' WHERE id = 1"
            )
            bucket_start = datetime(2026, 5, 4, 10, 0, tzinfo=timezone.utc)
            execute(
                """
                INSERT INTO traffic_frames(
                    source, source_kind, interface_id, direction, band, format, line,
                    port, command, length, hex, created_at
                )
                VALUES ('RF-2m', 'rf', ?, 'RX', '2m', 'TNC2', ?, '', '', 40, '', ?)
                """,
                (
                    interface_id,
                    "SP5ABC>APRS:!5223.45N/02101.23E>Test",
                    (bucket_start + timedelta(minutes=1)).isoformat(),
                ),
            )
            result = aggregate_band_condition_bucket(
                bucket_start_utc=bucket_start,
                bucket_end_utc=bucket_start + timedelta(minutes=5),
            )
            self.assertEqual(result["stations"], 1)
            row = fetch_one(
                """
                SELECT band, station_key, segment_mask, fixed_hint, mobile_hint, distance_km
                FROM band_condition_station_hours
                WHERE interface_id = ?
                """,
                (interface_id,),
            )
            self.assertIsNotNone(row)
            assert row is not None
            self.assertEqual(row["band"], "2m")
            self.assertEqual(row["station_key"], "SP5ABC")
            self.assertEqual(int(row["segment_mask"]), 1)
            self.assertEqual(int(row["fixed_hint"]), 1)
            self.assertEqual(int(row["mobile_hint"]), 0)
            self.assertIsNotNone(row["distance_km"])

    def test_hourly_history_exposes_a_full_365_day_timeline(self) -> None:
        with temporary_database():
            interface_id = insert_interface(band="70cm")
            current_hour = datetime.now(timezone.utc).replace(minute=0, second=0, microsecond=0)
            saved_hour = current_hour - timedelta(hours=1)
            execute(
                """
                INSERT INTO band_condition_hourly(
                    hour_start_utc, interface_id, interface_name, band,
                    condition_index, confidence_score, history_hours, created_at
                )
                VALUES (?, ?, 'RF-70cm', '70cm', 4, 0.75, 168, ?)
                """,
                (saved_hour.isoformat(), interface_id, saved_hour.isoformat()),
            )
            history = get_band_condition_history(days=365)
            self.assertEqual(history["resolution_minutes"], 60)
            self.assertEqual(len(history["labels"]), 365 * 24)
            self.assertEqual(len(history["items"]), 1)
            self.assertEqual(len(history["items"][0]["indexes"]), 365 * 24)
            self.assertEqual(history["items"][0]["indexes"][-1], 4)
            self.assertEqual(history["items"][0]["confidence"][-1], 75)

    def test_template_is_simple_and_has_no_manual_reference_station_form(self) -> None:
        template = Path("app/templates/band_condition.html").read_text(encoding="utf-8")
        self.assertIn("band-condition-index", template)
        self.assertIn("band-condition-interface-stack", template)
        self.assertIn('<article class="panel band-condition-card">', template)
        self.assertIn('<article class="panel band-condition-model-card">', template)
        self.assertIn('<article class="panel band-condition-service-card">', template)
        self.assertIn("band-condition-index-legend", template)
        self.assertIn("<strong>W0</strong>", template)
        self.assertIn("<strong>W5</strong>", template)
        self.assertIn('aria-current="true"', template)
        self.assertLess(
            template.index("<strong>W5</strong>"),
            template.index("<strong>W0</strong>"),
        )
        self.assertIn("band-condition-model-data", template)
        self.assertIn("band-condition-service-data", template)
        self.assertIn("Service data", template)
        self.assertIn("Assessment sample", template)
        self.assertNotIn("Sample hour (UTC)", template)
        self.assertIn("Baseline median distance", template)
        self.assertIn("Far stations confirmed / total", template)
        self.assertIn("30-day baseline", template)
        self.assertIn("/api/band-condition/history?days=365", template)
        self.assertIn("const historyRangeHours = Object.freeze([24, 168, 720, 8760]);", template)
        self.assertIn('data-history-range-hours="24"', template)
        self.assertIn('data-history-range-hours="168" aria-pressed="true"', template)
        self.assertIn('const defaultRangeHours = 168;', template)
        self.assertIn('data-distribution-interface=', template)
        self.assertIn('item.frame_cloud.frames', template)
        self.assertNotIn('band-condition-station-list', template)
        self.assertIn('distanceColors.veryFar', template)
        self.assertIn('data-history-range-hours="720"', template)
        self.assertIn('data-history-range-hours="8760"', template)
        self.assertIn('data-current-hour="{{ item.hour_start_utc }}"', template)
        self.assertIn("currentHour === String(payload.end_utc || \"\")", template)
        self.assertIn("pointRadius: 2", template)
        self.assertIn("pointRadius: 5", template)
        stylesheet = Path("app/static/css/style.css").read_text(encoding="utf-8")
        self.assertIn(".band-condition-chart-empty[hidden]", stylesheet)
        self.assertLess(
            template.index('<article class="panel band-condition-card">'),
            template.index('<article class="panel band-condition-model-card">'),
        )
        self.assertLess(
            template.index('<article class="panel band-condition-model-card">'),
            template.index('<article class="panel band-condition-service-card">'),
        )
        self.assertNotIn("reference-stations", template)


if __name__ == "__main__":
    unittest.main()
