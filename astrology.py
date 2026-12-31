from datetime import date
import re

from lasotuvi.AmDuong import diaChi, ngayThangNamCanChi, nguHanh, nguHanhNapAm, thienCan, timCuc
from lasotuvi.App import lapDiaBan
from lasotuvi.DiaBan import diaBan
from lasotuvi.Lich_HND import L2S, S2L


TIME_ZONE = 7
PALACE_ORDER = (6, 7, 8, 9, 5, 10, 4, 11, 3, 2, 1, 12)
PALACE_NAMES = {
    "Tử tức": "Tử Tức",
    "Thê thiếp": "Phu Thê",
}
BRANCHES = ("Tý", "Sửu", "Dần", "Mão", "Thìn", "Tỵ", "Ngọ", "Mùi", "Thân", "Dậu", "Tuất", "Hợi")


def parse_birth_dates(data, calendar):
    day, month, year = (data.get(field) for field in ("day", "month", "year"))
    if any(type(value) is not int for value in (day, month, year)):
        raise ValueError("Hãy nhập ngày, tháng và năm sinh bằng số.")
    if not (1900 <= year <= 2099 and 1 <= month <= 12 and 1 <= day <= 31):
        raise ValueError("Hãy nhập ngày sinh hợp lệ trong khoảng năm 1900–2099.")

    leap = data.get("leap", False)
    if type(leap) is not bool or (calendar == "solar" and leap):
        raise ValueError("Chỉ chọn tháng nhuận cho ngày âm lịch.")
    if calendar == "solar":
        try:
            solar = date(year, month, day)
        except ValueError:
            raise ValueError("Ngày dương lịch này không tồn tại.") from None
        return solar, S2L(day, month, year, TIME_ZONE)

    solar_day, solar_month, solar_year = L2S(day, month, year, leap, TIME_ZONE)
    lunar = S2L(solar_day, solar_month, solar_year, TIME_ZONE) if solar_year else None
    if lunar != [day, month, year, int(leap)]:
        raise ValueError("Ngày âm lịch này không tồn tại. Hãy kiểm tra ngày và ô tháng nhuận.")
    return date(solar_year, solar_month, solar_day), lunar


def star_data(star):
    return {
        "name": star["saoTen"].title(),
        "grade": star["saoDacTinh"],
        "main": star["saoLoai"] == 1,
        "element": star["saoNguHanh"],
    }


def palace_data(palace):
    name = palace.cungChu.title()
    return {
        "id": palace.cungSo,
        "name": PALACE_NAMES.get(palace.cungChu, name),
        "branch": BRANCHES[palace.cungSo - 1],
        "body": palace.cungThan,
        "decade": palace.cungDaiHan,
        "tuan": getattr(palace, "tuanTrung", False),
        "triet": getattr(palace, "trietLo", False),
        "stars": [star_data(star) for star in palace.cungSao if not star["vongTrangSinh"]],
        "stage": next((star["saoTen"].title() for star in palace.cungSao if star["vongTrangSinh"]), ""),
    }


def make_chart(data):
    if not isinstance(data, dict):
        raise ValueError("Dữ liệu lập lá số phải là một đối tượng JSON.")
    calendar, gender, time = (data.get(field) for field in ("calendar", "gender", "time"))
    name = data.get("name", "")
    if not isinstance(name, str) or len(name) > 80:
        raise ValueError("Tên có thể dài tối đa 80 ký tự.")
    if calendar not in ("solar", "lunar") or gender not in ("male", "female"):
        raise ValueError("Hãy chọn loại lịch và giới tính dùng để an sao.")
    if not isinstance(time, str) or not re.fullmatch(r"(?:[01][0-9]|2[0-3]):[0-5][0-9]", time):
        raise ValueError("Hãy nhập giờ sinh theo định dạng 24 giờ.")

    solar, lunar = parse_birth_dates(data, calendar)
    lunar_day, lunar_month, lunar_year, leap = lunar
    hour = int(time[:2])
    hour_branch = (hour + 1) // 2 % 12 + 1
    board = lapDiaBan(
        diaBan, lunar_day, lunar_month, lunar_year, hour_branch,
        1 if gender == "male" else -1, False, TIME_ZONE,
    )
    _, stem, branch = ngayThangNamCanChi(lunar_day, lunar_month, lunar_year, False, TIME_ZONE)
    return {
        "name": name.strip(),
        "solar": solar.strftime("%d/%m/%Y"),
        "lunar": f"{lunar_day:02d}/{lunar_month:02d}/{lunar_year}" + (" (nhuận)" if leap else ""),
        "time": time,
        "hourBranch": BRANCHES[hour_branch - 1],
        "year": f"{thienCan[stem]['tenCan']} {BRANCHES[branch - 1]}",
        "polarity": ("Dương" if thienCan[stem]["amDuong"] == 1 else "Âm") + (" Nam" if gender == "male" else " Nữ"),
        "element": nguHanhNapAm(branch, stem, True),
        "bureau": nguHanh(timCuc(board.cungMenh, stem))["tenCuc"],
        "lifeId": board.cungMenh,
        "palaces": [palace_data(board.thapNhiCung[index]) for index in PALACE_ORDER],
    }
