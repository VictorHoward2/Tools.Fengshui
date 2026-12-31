from datetime import date, datetime, timedelta, timezone
import re

from lasotuvi.AmDuong import (
    canChiNgay, diaChi, dichCung, ngayThangNamCanChi, nguHanh,
    nguHanhNapAm, thienCan, timCuc, timThienMa,
)
from lasotuvi.App import lapDiaBan, viTriTuHoa
from lasotuvi.DiaBan import diaBan
from lasotuvi.Lich_HND import L2S, S2L
from lasotuvi.Sao import (
    saoBachHo, saoDaLa, saoKinhDuong, saoLocTon, saoTangMon,
    saoThaiTue, saoThienHu, saoThienKhoc, saoThienMa,
)


TIME_ZONE = 7
PALACE_ORDER = (6, 7, 8, 9, 5, 10, 4, 11, 3, 2, 1, 12)
PALACE_NAMES = {
    "Tử tức": "Tử Tức",
    "Thê thiếp": "Phu Thê",
}
BRANCHES = ("Tý", "Sửu", "Dần", "Mão", "Thìn", "Tỵ", "Ngọ", "Mùi", "Thân", "Dậu", "Tuất", "Hợi")
ELEMENT_CYCLE = ("K", "T", "M", "H", "O")
ELEMENT_RELATIONS = (
    "Mệnh và Cục cùng hành", "Mệnh sinh Cục", "Mệnh khắc Cục",
    "Cục khắc Mệnh", "Cục sinh Mệnh",
)


def can_chi(stem, branch):
    return f"{thienCan[stem]['tenCan']} {BRANCHES[branch - 1]}"


def current_lunar_year():
    today = datetime.now(timezone(timedelta(hours=TIME_ZONE))).date()
    return S2L(today.day, today.month, today.year, TIME_ZONE)[2]


def annual_chart(board, year, birth_year):
    _, stem, branch = ngayThangNamCanChi(1, 1, year, False, TIME_ZONE)
    loc_ton = thienCan[stem]["vitriDiaBan"]
    placements = [
        (branch, saoThaiTue),
        (dichCung(branch, 2), saoTangMon),
        (dichCung(branch, 8), saoBachHo),
        (dichCung(7, 1 - branch), saoThienKhoc),
        (dichCung(7, branch - 1), saoThienHu),
        (timThienMa(branch), saoThienMa),
        (loc_ton, saoLocTon),
        (dichCung(loc_ton, 1), saoKinhDuong),
        (dichCung(loc_ton, -1), saoDaLa),
        *viTriTuHoa(board, stem),
    ]
    stars_by_palace = {index: [] for index in PALACE_ORDER}
    for position, star in placements:
        stars_by_palace[position].append({
            "id": star.saoID, "name": f"Lưu {star.saoTen.title()}", "element": star.saoNguHanh,
        })
    return {
        "year": year, "canChi": can_chi(stem, branch), "age": year - birth_year + 1,
        "branch": BRANCHES[branch - 1],
    }, stars_by_palace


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
        "id": star["saoID"],
        "name": star["saoTen"].title(),
        "grade": star["saoDacTinh"],
        "main": star["saoLoai"] == 1,
        "element": star["saoNguHanh"],
    }


def palace_data(palace, year_stem, annual_stars):
    name = palace.cungChu.title()
    month_offset = (palace.cungSo - 3) % 12
    palace_stem = (2 * year_stem + month_offset) % 10 + 1
    return {
        "id": palace.cungSo,
        "name": PALACE_NAMES.get(palace.cungChu, name),
        "branch": BRANCHES[palace.cungSo - 1],
        "canChi": can_chi(palace_stem, palace.cungSo),
        "polarity": "Dương" if palace.cungAmDuong == 1 else "Âm",
        "element": palace.hanhCung,
        "body": palace.cungThan,
        "decade": palace.cungDaiHan,
        "minorBranch": palace.cungTieuHan.replace("Tí", "Tý").replace("Tị", "Tỵ"),
        "tuan": getattr(palace, "tuanTrung", False),
        "triet": getattr(palace, "trietLo", False),
        "stars": [star_data(star) for star in palace.cungSao if not star["vongTrangSinh"]],
        "annualStars": annual_stars,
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
    view_year = data.get("viewYear")
    earliest_view_year = max(1900, lunar_year)
    if view_year is None:
        view_year = max(earliest_view_year, min(current_lunar_year(), 2099))
    if type(view_year) is not int or not earliest_view_year <= view_year <= 2099:
        raise ValueError(f"Hãy chọn năm xem từ {earliest_view_year} đến 2099.")
    hour = int(time[:2])
    hour_branch = (hour + 1) // 2 % 12 + 1
    board = lapDiaBan(
        diaBan, lunar_day, lunar_month, lunar_year, hour_branch,
        1 if gender == "male" else -1, False, TIME_ZONE,
    )
    month_stem, stem, branch = ngayThangNamCanChi(lunar_day, lunar_month, lunar_year, False, TIME_ZONE)
    day_stem, day_branch = canChiNgay(solar.day, solar.month, solar.year)
    hour_stem = ((day_stem - 1) * 2 + hour_branch - 1) % 10 + 1
    bureau_element = timCuc(board.cungMenh, stem)
    birth_element = nguHanhNapAm(branch, stem)
    element_offset = ELEMENT_CYCLE.index(bureau_element) - ELEMENT_CYCLE.index(birth_element)
    annual, stars_by_palace = annual_chart(board, view_year, lunar_year)
    annual["minYear"] = earliest_view_year
    return {
        "name": name.strip(),
        "solar": solar.strftime("%d/%m/%Y"),
        "lunar": f"{lunar_day:02d}/{lunar_month:02d}/{lunar_year}" + (" (nhuận)" if leap else ""),
        "time": time,
        "hourBranch": BRANCHES[hour_branch - 1],
        "year": can_chi(stem, branch),
        "birthPillars": {
            "month": can_chi(month_stem, (lunar_month + 1) % 12 + 1),
            "day": can_chi(day_stem, day_branch),
            "hour": can_chi(hour_stem, hour_branch),
        },
        "polarity": ("Dương" if thienCan[stem]["amDuong"] == 1 else "Âm") + (" Nam" if gender == "male" else " Nữ"),
        "element": nguHanhNapAm(branch, stem, True),
        "bureau": nguHanh(bureau_element)["tenCuc"],
        "elementRelation": ELEMENT_RELATIONS[element_offset % 5],
        "lifeLord": diaChi[branch]["menhChu"].title(),
        "bodyLord": diaChi[branch]["thanChu"].title(),
        "lifeId": board.cungMenh,
        "annual": annual,
        "palaces": [
            palace_data(board.thapNhiCung[index], stem, stars_by_palace[index])
            for index in PALACE_ORDER
        ],
    }
