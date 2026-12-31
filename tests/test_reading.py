import io
import json
import unittest

from app import application
from astrology import make_chart
from reading import build_reading


BIRTH = {
    "calendar": "solar", "gender": "male", "day": 10,
    "month": 6, "year": 2003, "time": "08:00", "viewYear": 2026,
}


class ReadingTests(unittest.TestCase):
    def test_every_palace_interprets_its_actual_stars(self):
        chart = make_chart(BIRTH)
        reading = build_reading(chart)
        by_id = {palace["id"]: palace for palace in chart["palaces"]}
        self.assertEqual(len(reading["palaces"]), 12)
        self.assertEqual(sum(len(palace["principal"]) for palace in reading["palaces"]), 14)
        for report in reading["palaces"]:
            palace = by_id[report["id"]]
            self.assertEqual([note["title"] for note in report["principal"]], [
                star["name"] for star in palace["stars"] if star["main"]
            ])
            self.assertEqual([note["title"] for note in report["secondary"]], [
                star["name"] for star in palace["stars"] if not star["main"]
            ])
            self.assertEqual(
                [(item["id"] - palace["id"]) % 12 for item in report["connections"]],
                [4, 8, 6],
            )
            if not report["principal"]:
                self.assertIn("vô chính diệu", report["facets"][0])
        self.assertIn("Thân cư Tài Bạch", reading["overview"][0]["text"])

    def test_annual_reading_changes_without_rewriting_natal_reading(self):
        first = build_reading(make_chart(BIRTH))
        second = build_reading(make_chart(BIRTH | {"viewYear": 2027}))
        self.assertEqual(first["palaces"], second["palaces"])
        self.assertIn("Bính Ngọ", first["annual"]["title"])
        self.assertIn("Đinh Mùi", second["annual"]["title"])
        self.assertEqual(sum(len(palace["stars"]) for palace in first["annual"]["palaces"]), 13)
        self.assertIn("Tiểu hạn ở cung Phu Thê", first["annual"]["intro"])

    def test_chart_api_includes_reading_when_requested(self):
        for include in (False, True):
            raw = json.dumps(BIRTH | {"includeReading": include}).encode()
            environ = {
                "REQUEST_METHOD": "POST", "PATH_INFO": "/api/chart",
                "CONTENT_TYPE": "application/json", "CONTENT_LENGTH": str(len(raw)),
                "wsgi.input": io.BytesIO(raw),
            }
            def check_status(status, headers):
                self.assertEqual(status, "200 OK")

            data = json.loads(b"".join(application(environ, check_status)))
            self.assertEqual("reading" in data, include)
