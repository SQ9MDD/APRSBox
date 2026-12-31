import json
from pathlib import Path
import shutil
import subprocess
import unittest

from app.i18n import get_supported_languages, get_translator
from app.services.content import format_decoded_data_for_display
from app.services.map_service import _MAP_METRIC_LABEL_KEYS, _MAP_OBJECT_VALUE_KEYS


@unittest.skipUnless(shutil.which("node"), "Node.js is required to exercise the map JavaScript")
class MapStationPopupMetricsTests(unittest.TestCase):
    def render_popup(self, station: dict, translations: dict | None = None) -> str:
        source = Path("app/static/js/map.js").read_text(encoding="utf-8")
        start = source.index("    function tooltipHtml(station)")
        end = source.index("    function resolveSymbolOverlay", start)
        script = """
            const staticRoot = '/static/', aprsSymbolIconFallback = 'fallback.gif', rootPath = '';
            const i18n = {lastActivity:'Last activity',position:'Position',comment:'Comment',
                status:'Status',aprsClient:'APRS client',vendor:'Vendor',model:'Model',
                deviceClass:'Class',classDescription:'Class description',source:'Source',
                destination:'Destination',path:'Path',distance:'Distance',sendMessage:'Send message',viewDetails:'View details'};
            const defaultView = {latitude:52,longitude:21};
            const escapeHtml = value => String(value).replace(/[&<>"']/g, c =>
                ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
            const formatAge = () => '', formatTimestamp = () => '', formatDistance = value => value + ' km';
            const bearingBetweenPoints = () => 0, parseUtcDate = () => null;
        """ + "\nObject.assign(i18n, " + json.dumps(translations or {}) + ");\n" + source[start:end] + "\nconsole.log(tooltipHtml(" + json.dumps(station) + "));"
        return subprocess.run(["node", "-e", script], check=True, capture_output=True, text=True).stdout

    def test_phg_components_are_grouped_without_hiding_weather_or_qsy_details(self) -> None:
        data = format_decoded_data_for_display({
            "phg_power_w": 25, "phg_height_ft": 20, "phg_gain_dbi": 2, "phg_direction": "S",
            "qsy_frequency_mhz": 430.3, "qsy_tone": "C103", "temperature_f": 68,
        }, "metric")
        # Labels may be translated or edited; their stable keys identify the components.
        for item in data:
            if item.get("key", "").startswith("phg_"):
                item["label"] = "Translated " + item["key"]
        html = self.render_popup({
            "callsign": "SQ9MDD", "latitude": 52, "longitude": 21, "data": data,
            "phg_power_w": 25, "phg_height_ft": 20, "phg_gain_dbi": 2, "phg_direction": "S",
            "qsy_frequency_mhz": 430.3,
        })
        self.assertIn('25 W, 6 m, 2 dBi, S', html)
        self.assertNotIn('Translated phg_', html)
        self.assertEqual(html.count('430.300 MHz'), 1)
        self.assertIn('Temperatura', html)
        self.assertIn('C103', html)

    def test_comment_and_status_have_separate_rows_even_when_status_is_missing(self) -> None:
        station = {"callsign": "SQ9MDD", "latitude": 52, "longitude": 21,
                   "comment": "PHG5124 430.300MHz Station text", "data": []}
        html = self.render_popup(station)
        self.assertIn('PHG5124 430.300MHz Station text', html)
        self.assertIn('<dt>Status</dt><dd class="">–</dd>', html)
        station["status_text"] = 'On air'
        self.assertIn('<dt>Status</dt><dd class="map-popup-status">On air</dd>', self.render_popup(station))

    def test_message_action_remains_clickable_for_all_capabilities(self) -> None:
        for capability, css_class in ((True, "is-capable"), (False, "is-unknown"), (None, "is-unknown")):
            with self.subTest(capability=capability):
                html = self.render_popup({"callsign": "SQ9MDD", "latitude": 52, "longitude": 21,
                                          "messaging_capable": capability, "data": []})
                self.assertIn(f'class="map-popup-message {css_class}" href="/messages?callsign=SQ9MDD"', html)

    def test_popup_type_badge_and_actions_use_current_translations(self) -> None:
        for language in get_supported_languages():
            with self.subTest(language=language["code"]):
                translate = get_translator(language["code"])
                translations = {"stationBeacon": translate("Station beacon"),
                                "rfViaDigi": translate("RF via digi"),
                                "sendMessage": translate("Send message"),
                                "viewDetails": translate("View details")}
                station = {"callsign": "SQ9MDD", "latitude": 52, "longitude": 21,
                           "entity_class": "stationary", "detail_href": "/station/SQ9MDD",
                           "last_seen_aprsis_at": "2026-01-01", "data": []}
                translations["aprsisOnly"] = translate("APRS-IS only")
                html = self.render_popup(station, translations)
                for value in (translations["stationBeacon"], translations["aprsisOnly"],
                              translations["sendMessage"], translations["viewDetails"]):
                    self.assertIn(value, html)

    def test_all_map_metric_labels_exist_in_every_catalog(self) -> None:
        keys = set(_MAP_METRIC_LABEL_KEYS.values()) | set(_MAP_OBJECT_VALUE_KEYS.values())
        keys.update({"Send message", "View details", "Station beacon", "Mobile station",
                     "APRS object", "APRS item", "RF direct", "RF via digi", "APRS-IS only"})
        for language in get_supported_languages():
            with self.subTest(language=language["code"]):
                catalog = json.loads(Path(f'app/languages/{language["code"]}.json').read_text(encoding="utf-8"))
                self.assertFalse(keys - set(catalog), keys - set(catalog))

    def test_mobile_metric_icons_use_lite_outlines_instead_of_black_images(self) -> None:
        data = format_decoded_data_for_display({
            "course_deg": 145, "speed_knots": 2, "altitude_ft": 420,
        }, "metric")
        html = self.render_popup({"callsign": "SP5WDN-7", "latitude": 52, "longitude": 21, "data": data})
        self.assertIn('m12 3 7 18-7-4-7 4 7-18Z', html)
        self.assertIn('M4 18a9 9 0 1 1 16 0M12 14l4-5', html)
        self.assertIn('m3 19 7-12 4 7 2-3 5 8H3Z', html)
        self.assertNotIn('<img src="/static/icons/navigation-outline.svg"', html)
        self.assertNotIn('<img src="/static/icons/speedometer.svg"', html)
        self.assertNotIn('<img src="/static/icons/arrow-up.svg"', html)

    def test_partial_phg_data_remains_visible_without_a_combined_reading(self) -> None:
        data = format_decoded_data_for_display({"phg_direction": "S"}, "metric")
        html = self.render_popup({"callsign": "SQ9MDD", "latitude": 52, "longitude": 21, "data": data})
        self.assertIn('Kierunek PHG', html)
        self.assertIn('>S</strong>', html)


if __name__ == "__main__":
    unittest.main()
