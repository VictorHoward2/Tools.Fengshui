import unittest
from concurrent.futures import ThreadPoolExecutor

from astrology import make_chart


EXAMPLE = {"calendar": "solar", "gender": "male", "day": 10, "month": 2, "year": 2024, "time": "23:30"}


class ChartTests(unittest.TestCase):
    def test_new_year_and_palaces(self):
        chart = make_chart(EXAMPLE)
        self.assertEqual((chart["lunar"], chart["year"], chart["hourBranch"]), ("01/01/2024", "Giáp Thìn", "Tý"))
        self.assertEqual(make_chart(EXAMPLE | {"day": 9})["lunar"], "30/12/2023")
        self.assertEqual(len({palace["id"] for palace in chart["palaces"]}), 12)
        self.assertEqual(sum(palace["body"] for palace in chart["palaces"]), 1)
        self.assertEqual(sum(star["main"] for palace in chart["palaces"] for star in palace["stars"]), 14)

    def test_leap_month_round_trip(self):
        lunar = {"calendar": "lunar", "day": 1, "month": 2, "year": 2023, "leap": True}
        chart = make_chart(EXAMPLE | lunar)
        self.assertEqual(chart["solar"], "22/03/2023")
        self.assertEqual(chart["lunar"], "01/02/2023 (nhuận)")
        self.assertEqual(chart, make_chart(EXAMPLE | {"day": 22, "month": 3, "year": 2023}))
        self.assertNotEqual(chart["solar"], make_chart(EXAMPLE | lunar | {"leap": False})["solar"])

    def test_invalid_birth_dates(self):
        for changes in (
            {"day": 30},
            {"calendar": "lunar", "day": 30, "month": 2, "year": 2023, "leap": True},
            {"calendar": "lunar", "day": 1, "month": 3, "year": 2023, "leap": True},
            {"calendar": "lunar", "day": 1, "leap": True},
            {"time": "24:00"},
            {"day": True},
        ):
            with self.subTest(changes=changes), self.assertRaises(ValueError):
                make_chart(EXAMPLE | changes)

    def test_hour_boundaries_keep_civil_date(self):
        for time, branch in (("22:59", "Hợi"), ("23:00", "Tý"), ("00:59", "Tý"), ("01:00", "Sửu")):
            with self.subTest(time=time):
                chart = make_chart(EXAMPLE | {"time": time})
                self.assertEqual(chart["hourBranch"], branch)
                self.assertEqual(chart["solar"], "10/02/2024")

    def test_star_grades_are_isolated_between_requests(self):
        inputs = [EXAMPLE | {"time": f"{hour:02}:00"} for hour in range(24)]
        expected = [make_chart(data) for data in inputs]
        with ThreadPoolExecutor() as executor:
            concurrent = list(executor.map(make_chart, reversed(inputs)))
        self.assertEqual(concurrent, list(reversed(expected)))
        hoa_ky_grades = {
            star["grade"] for chart in expected for palace in chart["palaces"]
            for star in palace["stars"] if star["name"] == "Hóa Kỵ"
        }
        self.assertEqual(hoa_ky_grades, {None, "Đ"})
