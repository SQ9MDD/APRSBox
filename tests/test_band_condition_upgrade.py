import os
import sqlite3
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path
from unittest.mock import patch

from app.db import SCHEMA, execute, fetch_one, init_db
from app.services.band_condition import (
    _distance_km, _direct_distance_baseline, _evaluate_hour, _frame_distance_cloud,
    _save_hourly_evaluation, _score_condition, get_band_condition_page_data,
    aggregate_band_condition_parsed_bucket, get_band_condition_snapshot,
)
from test_band_condition import (
    temporary_database, insert_interface, insert_fixed_station_observations,
    insert_normal_band_history, insert_radio_activity,
)


class BandConditionUpgradeTests(unittest.TestCase):
    def test_existing_database_migration_is_idempotent_and_preserves_history(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / 'legacy.db'
            legacy_schema = SCHEMA.replace('    direct_latitude REAL,\n    direct_longitude REAL,\n    direct_distance_km REAL,\n    direct_position_segment_mask INTEGER NOT NULL DEFAULT 0,\n', '').replace('    model_version INTEGER NOT NULL DEFAULT 1,\n', '')
            with sqlite3.connect(path) as db:
                db.executescript(legacy_schema)
                db.execute("INSERT INTO band_condition_station_hours(hour_start_utc,interface_id,band,station_key,segment_mask,direct_segment_mask,latitude,longitude,distance_km,updated_at) VALUES ('2026-01-01T00:00:00+00:00',1,'2m','SP5TEST',7,7,52,21,100,'2026')")
                db.execute("INSERT INTO band_condition_hourly(hour_start_utc,interface_id,band,condition_index,confidence_score,created_at) VALUES ('2026-01-01T00:00:00+00:00',1,'2m',4,0.9,'2026')")
            with patch.dict(os.environ, {'APRSBOX_DB_PATH': str(path)}):
                init_db()
                init_db()
                row = fetch_one("SELECT station_key,distance_km,direct_distance_km,direct_position_segment_mask FROM band_condition_station_hours")
                self.assertEqual(tuple(row), ('SP5TEST', 100, None, 0))
                row = fetch_one("SELECT condition_index,confidence_score,model_version FROM band_condition_hourly")
                self.assertEqual(tuple(row), (4, 0.9, 1))

    def test_positions_zero_and_indirect_positions_are_not_direct_evidence(self):
        self.assertIsNone(_distance_km(52, 21, 0, 0))
        self.assertIsNone(_distance_km(52, 21, 91, 21))
        with temporary_database():
            interface = insert_interface(band='2m')
            execute("UPDATE station_settings SET latitude='52',longitude='21' WHERE id=1")
            start = datetime(2026, 5, 4, 12, 0, tzinfo=timezone.utc)
            def frame(path, lat, lon):
                return {'interface_id': interface, 'parsed': {'source_key': 'SP5TEST', 'path': path,
                    'classification': 'fixed', 'aprs_data': {'latitude': lat, 'longitude': lon}}}
            aggregate_band_condition_parsed_bucket(bucket_start_utc=start, parsed_frame_rows=[frame('WIDE1-1*', 52.3, 21.3), frame('', 0, 0)])
            row = fetch_one('SELECT latitude,longitude,direct_distance_km,direct_position_segment_mask FROM band_condition_station_hours')
            self.assertEqual(tuple(row), (52.3, 21.3, None, 0))
            for i in (1, 2):
                aggregate_band_condition_parsed_bucket(bucket_start_utc=start+timedelta(minutes=5*i), parsed_frame_rows=[frame('', 52.2, 21.2)])
            row = fetch_one('SELECT direct_latitude,direct_longitude,direct_position_segment_mask FROM band_condition_station_hours')
            self.assertEqual(tuple(row), (52.2, 21.2, 6))

    def test_stable_baseline_and_no_inference_from_legacy_positions(self):
        with temporary_database():
            interface = insert_interface(band='2m')
            hour = datetime(2026, 5, 4, 12, tzinfo=timezone.utc)
            insert_normal_band_history(interface_id=interface, band='2m', assessed_hour=hour, hours=72)
            for offset in (3, 4):
                stamp = (hour.replace(hour=0) - timedelta(hours=offset)).isoformat()
                execute("""INSERT INTO band_condition_station_hours(hour_start_utc,interface_id,band,station_key,segment_mask,direct_segment_mask,fixed_hint,latitude,longitude,distance_km,updated_at)
                    VALUES (?,?,'2m','BADZERO',7,7,1,0,0,6941,?)""", (stamp,interface,stamp))
            insert_fixed_station_observations(interface_id=interface, band='2m', hour_start=hour, count=10, segment_mask=7)
            insert_radio_activity(interface_id=interface, band='2m', bucket_start=hour, rx_total=50)
            def evaluate(when):
                return _evaluate_hour(interface_id=interface, interface_name='RF-2m', band='2m', hour_start=when)
            result = evaluate(hour)
            self.assertIsNotNone(result['far_threshold_km'])
            self.assertEqual(result['far_threshold_km'], evaluate(hour + timedelta(hours=5))['far_threshold_km'])
            execute("UPDATE band_condition_station_hours SET direct_distance_km=NULL,direct_latitude=NULL,direct_longitude=NULL,direct_position_segment_mask=0 WHERE interface_id=? AND hour_start_utc=?", (interface, hour.isoformat()))
            result = evaluate(hour)
            self.assertEqual(result['condition_index'], 2)
            self.assertEqual(result['score_reason'], 'within_learned_normal_position_limited')
            self.assertTrue(result['position_evidence_limited'])
            self.assertEqual(result['label'], 'Limited assessment')
            self.assertLessEqual(result['confidence_score'], 0.5)
            self.assertEqual(result['baseline_distance_station_count'], 10)

    def test_station_distribution_matches_assessment_and_position_provenance(self):
        with temporary_database():
            interface = insert_interface(band='2m')
            hour = datetime(2026, 5, 4, 12, tzinfo=timezone.utc)
            insert_normal_band_history(interface_id=interface, band='2m', assessed_hour=hour, hours=72)
            insert_fixed_station_observations(interface_id=interface, band='2m', hour_start=hour, count=3, segment_mask=7)
            execute("""UPDATE band_condition_station_hours SET direct_distance_km=NULL,
                direct_latitude=NULL, direct_longitude=NULL, direct_position_segment_mask=0,
                distance_km=130 WHERE interface_id=? AND hour_start_utc=? AND station_key='SP5B01'""",
                (interface, hour.isoformat()))
            execute("""UPDATE band_condition_station_hours SET latitude=0, longitude=0,
                distance_km=6941, direct_latitude=0, direct_longitude=0,
                direct_distance_km=6941 WHERE interface_id=? AND hour_start_utc=? AND station_key='SP5B02'""",
                (interface, hour.isoformat()))
            insert_radio_activity(interface_id=interface, band='2m', bucket_start=hour, rx_total=50)
            evaluation = _evaluate_hour(interface_id=interface, interface_name='RF-2m', band='2m', hour_start=hour)
            stations = evaluation['station_distribution']
            self.assertEqual([row['station_key'] for row in stations], ['SP5B00', 'SP5B01'])
            self.assertEqual([row['distance_km'] for row in stations], [100.0, 130.0])
            self.assertTrue(stations[0]['direct_position'])
            self.assertFalse(stations[1]['direct_position'])
            snapshot = get_band_condition_snapshot(now_utc=hour+timedelta(minutes=30))['interfaces'][0]
            self.assertEqual(snapshot['service_data']['station_distribution'], stations)
            self.assertEqual(snapshot['service_data']['hour_start_utc'], hour.isoformat())
            self.assertEqual(snapshot['service_data']['far_threshold_km'], evaluation['far_threshold_km'])

    def test_frame_cloud_uses_each_rf_frame_and_only_prior_positions(self):
        with temporary_database():
            interface = insert_interface(band='2m')
            hour = datetime(2026, 5, 4, 12, tzinfo=timezone.utc)
            execute("UPDATE station_settings SET latitude='52',longitude='21' WHERE id=1")
            prior = (hour - timedelta(hours=1)).isoformat()
            execute("""INSERT INTO band_condition_station_hours
                (hour_start_utc,interface_id,band,station_key,segment_mask,direct_segment_mask,
                 fixed_hint,latitude,longitude,distance_km,updated_at)
                VALUES (?,?,'2m','SP5HIST',7,7,1,52.4,21.4,50,?)""", (prior, interface, prior))
            stale = (hour - timedelta(hours=25)).isoformat()
            execute("""INSERT INTO band_condition_station_hours
                (hour_start_utc,interface_id,band,station_key,segment_mask,direct_segment_mask,
                 fixed_hint,latitude,longitude,distance_km,updated_at)
                VALUES (?,?,'2m','SP5OLD',7,7,1,52.4,21.4,50,?)""", (stale, interface, stale))
            entries = [
                ('SP5ABC>APRS:!5223.45N/02101.23E>Test', 'rf', 'rx', 1),
                ('SP5ABC>APRS:>status', 'rf', 'rx', 2),
                ('SP5ABC>APRS,WIDE1-1*:>status', 'rf', 'rx', 3),
                ('SP5MISS>APRS:>status', 'rf', 'rx', 4),
                ('SP5HIST>APRS:>status', 'rf', 'rx', 5),
                ('not a tnc2 frame', 'rf', 'rx', 6),
                ('SP5ABC>APRS:!0000.00N/00000.00E>bad', 'rf', 'rx', 7),
                ('SP5ABC>APRS:}OTHER>APRS:!4000.00N/10000.00E>third', 'rf', 'rx', 8),
                ('SP5ABC>APRS:;OBJECT   *111111z4000.00N/10000.00E>item', 'rf', 'rx', 9),
                ('SP5ABC>APRS:>status', 'rf', 'rx', 9),
                ('SP5OLD>APRS:>status', 'rf', 'rx', 10),
                ('SP5ABC>APRS:>status', 'aprsis', 'rx', 11),
                ('SP5ABC>APRS:>status', 'rf', 'tx', 12),
            ]
            for line, kind, direction, minute in entries:
                execute("""INSERT INTO traffic_frames(source,source_kind,interface_id,direction,band,format,line,length,created_at)
                    VALUES ('RF',?,?,?,'2m','TNC2',?,40,?)""",
                    (kind,interface,direction,line,(hour+timedelta(minutes=minute)).isoformat()))
            cloud = _frame_distance_cloud(interface, '2m', hour)
            self.assertEqual(cloud['frame_count'], 11)
            self.assertEqual(len(cloud['frames']), 11)
            self.assertEqual([frame['minute'] for frame in cloud['frames']], list(range(1,10)) + [9, 10])
            self.assertEqual([frame['station_key'] for frame in cloud['frames'][:3]], ['SP5ABC'] * 3)
            self.assertEqual([frame['position_source'] for frame in cloud['frames']],
                             ['frame','history','history','unknown','history','unknown','history','history','history','history','unknown'])
            self.assertEqual([frame['path'] for frame in cloud['frames']],
                             ['direct','direct','relayed','direct','direct','unknown','direct','direct','direct','direct','direct'])
            self.assertEqual(cloud['missing_distance_count'], 3)
            self.assertEqual(cloud['frames'][0]['distance_km'], cloud['frames'][1]['distance_km'])
            self.assertEqual(cloud['frames'][0]['distance_km'], cloud['frames'][6]['distance_km'])
            for index in (7, 8):
                self.assertEqual(cloud['frames'][index]['station_key'], 'SP5ABC')
                self.assertEqual(cloud['frames'][index]['distance_km'], cloud['frames'][0]['distance_km'])
            snapshot = {'interfaces': [{'interface_id': interface, 'band': '2m',
                'service_data': {'hour_start_utc': hour.isoformat(), 'far_threshold_km': 100}}]}
            with patch('app.services.band_condition.get_band_condition_snapshot', return_value=snapshot):
                page = get_band_condition_page_data(now_utc=hour + timedelta(minutes=10, seconds=1))
            page_cloud = page['interfaces'][0]['frame_cloud']
            self.assertEqual(page_cloud['frame_count'], cloud['frame_count'])
            self.assertEqual([frame['id'] for frame in page_cloud['frames']],
                             [frame['id'] for frame in cloud['frames']])
            self.assertEqual(page['interfaces'][0]['service_data']['far_threshold_km'], 100)
            empty = _frame_distance_cloud(interface, '2m', hour + timedelta(hours=1))
            self.assertEqual(empty['frames'], [])
            self.assertEqual(empty['frame_count'], 0)

    def test_opening_requires_rare_repeated_direct_positions(self):
        with temporary_database():
            interface = insert_interface(band='2m')
            hour = datetime(2026, 5, 4, 12, tzinfo=timezone.utc)
            insert_normal_band_history(interface_id=interface, band='2m', assessed_hour=hour, hours=72)
            # A common station is heard in almost every prior hour.
            for i in range(3, 32):
                t = hour.replace(hour=0) - timedelta(hours=i)
                execute("""INSERT OR IGNORE INTO band_condition_station_hours(hour_start_utc,interface_id,band,station_key,segment_mask,direct_segment_mask,fixed_hint,latitude,longitude,distance_km,updated_at)
                    VALUES (?,?,'2m','COMMON',7,7,1,52,21,100,?)""", (t.isoformat(),interface,t.isoformat()))
            insert_fixed_station_observations(interface_id=interface, band='2m', hour_start=hour, count=10, segment_mask=7)
            insert_radio_activity(interface_id=interface, band='2m', bucket_start=hour, rx_total=50)
            def add(name, lat, position_mask):
                execute("""INSERT INTO band_condition_station_hours(hour_start_utc,interface_id,band,station_key,segment_mask,direct_segment_mask,fixed_hint,latitude,longitude,distance_km,direct_latitude,direct_longitude,direct_distance_km,direct_position_segment_mask,updated_at)
                    VALUES (?,?,'2m',?,63,63,1,?,21,500,?,21,500,?,?)""", (hour.isoformat(),interface,name,lat,lat,position_mask,hour.isoformat()))
            def evaluate():
                with patch('app.services.band_condition._confidence_score', return_value=0.97):
                    return _evaluate_hour(interface_id=interface,interface_name='RF-2m',band='2m',hour_start=hour)
            add('COMMON', 54, 7)
            result = evaluate()
            self.assertEqual(result['condition_index'], 2)
            self.assertEqual(result['rare_confirmed_far_station_count'], 0)
            add('RARE1', 55, 1)
            self.assertEqual(evaluate()['condition_index'], 2)
            execute("UPDATE band_condition_station_hours SET direct_position_segment_mask=3 WHERE station_key='RARE1'")
            self.assertEqual(evaluate()['condition_index'], 3)
            add('RARE2', 56, 3)
            self.assertEqual(evaluate()['condition_index'], 4)
            add('RARE3', 57, 3)
            self.assertEqual(evaluate()['condition_index'], 5)

    def test_cached_baseline_refreshes_after_one_minute(self):
        with temporary_database():
            interface = insert_interface(band='2m')
            hour = datetime(2026, 5, 4, 12, tzinfo=timezone.utc)
            insert_normal_band_history(interface_id=interface, band='2m', assessed_hour=hour, hours=72)
            with patch('app.services.band_condition.monotonic', return_value=61) as clock:
                self.assertEqual(len(_direct_distance_baseline(interface, '2m', hour)['distances']), 10)
                for offset in (3, 4):
                    stamp = (hour.replace(hour=0) - timedelta(hours=offset)).isoformat()
                    execute("""INSERT INTO band_condition_station_hours(hour_start_utc,interface_id,band,station_key,segment_mask,direct_segment_mask,fixed_hint,latitude,longitude,distance_km,updated_at)
                        VALUES (?,?,'2m','SP5NEW',7,7,1,52,21,80,?)""", (stamp,interface,stamp))
                self.assertEqual(len(_direct_distance_baseline(interface, '2m', hour)['distances']), 10)
                clock.return_value = 121
                self.assertEqual(len(_direct_distance_baseline(interface, '2m', hour)['distances']), 11)

    def test_previous_model_opening_is_not_reused_as_current(self):
        with temporary_database():
            interface = insert_interface(band='2m')
            previous = datetime(2026, 5, 4, 14, tzinfo=timezone.utc)
            insert_normal_band_history(interface_id=interface, band='2m', assessed_hour=previous, hours=72)
            insert_fixed_station_observations(interface_id=interface, band='2m', hour_start=previous, count=10, segment_mask=0xfff)
            execute("""UPDATE band_condition_station_hours SET direct_latitude=NULL, direct_longitude=NULL,
                direct_distance_km=NULL, direct_position_segment_mask=0 WHERE interface_id=? AND hour_start_utc=?""", (interface, previous.isoformat()))
            insert_radio_activity(interface_id=interface,band='2m',bucket_start=previous,rx_total=50)
            execute("""INSERT INTO band_condition_hourly(hour_start_utc,interface_id,band,condition_index,confidence_score,fixed_station_count,created_at)
                VALUES (?,?,'2m',4,0.9,10,?)""", (previous.isoformat(),interface,previous.isoformat()))
            result = get_band_condition_snapshot(now_utc=previous+timedelta(hours=1,minutes=4))['interfaces'][0]
            self.assertEqual(result['condition_index'], 2)
            self.assertEqual(result['score_reason'], 'within_learned_normal_position_limited')
            self.assertEqual(result['label'], 'Limited assessment')

    def test_saved_limited_assessment_retains_warning_on_next_hour(self):
        with temporary_database():
            interface = insert_interface(band='2m')
            hour = datetime(2026, 5, 4, 14, tzinfo=timezone.utc)
            insert_normal_band_history(interface_id=interface, band='2m', assessed_hour=hour, hours=72)
            insert_fixed_station_observations(interface_id=interface, band='2m', hour_start=hour, count=10, segment_mask=0xfff)
            execute("""UPDATE band_condition_station_hours SET direct_latitude=NULL, direct_longitude=NULL,
                direct_distance_km=NULL, direct_position_segment_mask=0 WHERE interface_id=? AND hour_start_utc=?""", (interface, hour.isoformat()))
            insert_radio_activity(interface_id=interface, band='2m', bucket_start=hour, rx_total=50)
            result = _evaluate_hour(interface_id=interface, interface_name='RF-2m', band='2m', hour_start=hour)
            self.assertTrue(_save_hourly_evaluation(result))
            snapshot = get_band_condition_snapshot(now_utc=hour+timedelta(hours=1,minutes=4))['interfaces'][0]
            self.assertEqual(snapshot['condition_index'], 2)
            self.assertEqual(snapshot['label'], 'Limited assessment')
            self.assertTrue(snapshot['position_evidence_limited'])
            self.assertLessEqual(snapshot['confidence_percent'], 50)

    def test_indirect_reception_alone_does_not_produce_an_assessment(self):
        with temporary_database():
            interface = insert_interface(band='2m')
            hour = datetime(2026, 5, 4, 12, tzinfo=timezone.utc)
            insert_normal_band_history(interface_id=interface, band='2m', assessed_hour=hour, hours=72)
            insert_fixed_station_observations(interface_id=interface, band='2m', hour_start=hour, count=10, segment_mask=7)
            execute("""UPDATE band_condition_station_hours SET direct_segment_mask=0,
                direct_position_segment_mask=0, direct_distance_km=NULL WHERE interface_id=? AND hour_start_utc=?""", (interface, hour.isoformat()))
            insert_radio_activity(interface_id=interface, band='2m', bucket_start=hour, rx_total=50)
            result = _evaluate_hour(interface_id=interface, interface_name='RF-2m', band='2m', hour_start=hour)
            self.assertIsNone(result['condition_index'])
            self.assertEqual(result['score_reason'], 'awaiting_direct_reception')

    def test_count_lift_alone_never_signals_opening(self):
        score, reason = _score_condition(fixed_station_count=100, normal_station_count=10,
            current_p90_distance_km=None, normal_p90_distance_km=100,
            far_station_count=0, confirmed_far_station_count=0,
            very_far_station_count=0, confirmed_very_far_station_count=0,
            new_area_count=0, rx_total=100)
        self.assertEqual((score, reason), (2, 'within_learned_normal'))


if __name__ == '__main__':
    unittest.main()
