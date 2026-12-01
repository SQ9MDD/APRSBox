import json
from pathlib import Path
import shutil
import subprocess
import unittest


class MapStationPopupLayoutTests(unittest.TestCase):
    @unittest.skipUnless(shutil.which("node"), "Node.js is required to exercise the map JavaScript")
    def test_popup_dimensions_fit_desktop_and_narrow_maps(self) -> None:
        source = Path("app/static/js/map.js").read_text(encoding="utf-8")
        start = source.index("    function stationPopupDimensions()")
        end = source.index("    function openStationPopup", start)
        function = source[start:end]
        script = f"""
            let size;
            const map = {{getSize: () => size}};
            {function}
            console.log(JSON.stringify([{{x: 1280, y: 800}}, {{x: 375, y: 700}}, {{x: 180, y: 300}}]
                .map(value => {{ size = value; return stationPopupDimensions(); }})));
        """
        result = subprocess.run(["node", "-e", script], check=True, capture_output=True, text=True)
        desktop, mobile, narrow = json.loads(result.stdout)
        self.assertEqual((desktop["minWidth"], desktop["maxWidth"]), (320, 420))
        self.assertEqual((mobile["minWidth"], mobile["maxWidth"]), (320, 325))
        self.assertEqual((narrow["minWidth"], narrow["maxWidth"]), (130, 130))
        self.assertEqual(mobile["maxHeight"], 610)


if __name__ == "__main__":
    unittest.main()
