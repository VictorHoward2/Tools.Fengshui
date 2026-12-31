import unittest
from concurrent.futures import ThreadPoolExecutor

from astrology import make_chart


EXAMPLE = {"calendar": "solar", "gender": "male", "day": 10, "month": 2, "year": 2024, "time": "23:30"}
COMPARISON = EXAMPLE | {"day": 10, "month": 6, "year": 2003, "time": "08:00"}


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

    def test_birth_pillars_and_chart_summary(self):
        chart = make_chart(COMPARISON)
        self.assertEqual(chart["year"], "Quý Mùi")
        self.assertEqual(chart["birthPillars"], {"month": "Mậu Ngọ", "day": "Giáp Dần", "hour": "Mậu Thìn"})
        self.assertEqual((chart["lifeLord"], chart["bodyLord"]), ("Vũ Khúc", "Thiên Tướng"))
        self.assertEqual(chart["elementRelation"], "Cục sinh Mệnh")
        life_palace = next(palace for palace in chart["palaces"] if palace["id"] == chart["lifeId"])
        self.assertEqual((life_palace["canChi"], life_palace["polarity"], life_palace["element"]), ("Giáp Dần", "Dương", "Mộc"))

    def test_annual_stars_and_natal_chart_are_independent(self):
        chart = make_chart(COMPARISON | {"viewYear": 2026})
        next_year = make_chart(COMPARISON | {"viewYear": 2027})
        self.assertEqual((chart["annual"]["canChi"], chart["annual"]["age"]), ("Bính Ngọ", 24))
        self.assertEqual(next_year["annual"]["canChi"], "Đinh Mùi")
        positions = {
            star["name"]: palace["branch"]
            for palace in chart["palaces"]
            for star in palace["annualStars"]
        }
        self.assertEqual(len(positions), 13)
        self.assertEqual(positions["Lưu Thái Tuế"], "Ngọ")
        self.assertEqual(positions["Lưu Lộc Tồn"], "Tỵ")
        self.assertEqual(positions["Lưu Hóa Quyền"], "Tỵ")
        self.assertEqual(positions["Lưu Hóa Lộc"], "Sửu")
        self.assertEqual(positions["Lưu Hóa Khoa"], "Ngọ")
        self.assertEqual(positions["Lưu Hóa Kỵ"], "Tuất")
        minor_palace = next(palace for palace in chart["palaces"] if palace["minorBranch"] == chart["annual"]["branch"])
        self.assertEqual(minor_palace["name"], "Phu Thê")
        self.assertEqual([palace["stars"] for palace in chart["palaces"]], [palace["stars"] for palace in next_year["palaces"]])

    def test_invalid_view_year(self):
        for value in (2002, 2100, True, "2026"):
            with self.subTest(value=value), self.assertRaises(ValueError):
                make_chart(COMPARISON | {"viewYear": value})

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
