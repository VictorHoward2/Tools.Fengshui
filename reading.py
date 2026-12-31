"""Build a structured, traceable interpretation from a calculated natal chart."""

from reading_content import (
    APPROACH, GRADES, PAIRS, PALACE_APPLICATIONS, PALACES, PRINCIPAL, RELATIONS, SECONDARY, STAGES,
)


def primary_stars(palace):
    return [star for star in palace["stars"] if star["main"]]


def names(stars):
    return ", ".join(star["name"] for star in stars)


def describe_palace(palace):
    stars = primary_stars(palace)
    if stars:
        return f"cung {palace['name']} tại {palace['branch']} có {names(stars)}"
    return f"cung {palace['name']} tại {palace['branch']} vô chính diệu"


def read_principal(star, palace_name):
    theme, expression, tension = PRINCIPAL[star["id"]]
    grade = GRADES.get(star["grade"])
    return {
        "title": star["name"],
        "theme": theme,
        "expression": expression,
        "tension": tension,
        "application": f"Ở cung {palace_name}, có thể {PALACE_APPLICATIONS[palace_name][APPROACH[star['id']]]}.",
        "grade": {"name": grade[0], "text": grade[1]} if grade else None,
    }


def read_secondary(star):
    grade = GRADES.get(star.get("grade"))
    return {
        "title": star["name"],
        "text": SECONDARY[star["id"]],
        "grade": grade[0] if grade else None,
    }


def relate(palace, by_id):
    for label, distance in (("Tam hợp", 4), ("Tam hợp", 8), ("Xung chiếu", 6)):
        other = by_id[(palace["id"] - 1 + distance) % 12 + 1]
        themes = [PRINCIPAL[star["id"]][0].lower() for star in primary_stars(other)]
        description = describe_palace(other)
        yield {
            "label": label,
            "palace": other["name"],
            "id": other["id"],
            "text": (
                f"{description[0].upper()}{description[1:]}. "
                + (f"Đưa thêm góc nhìn về {' và '.join(themes)} khi liên hệ hai chủ đề."
                   if themes else "Khi xét liên hệ, ưu tiên phụ tinh và tình huống thực tế của cả hai cung.")
            ),
        }


def palace_reading(palace, by_id):
    subject, context, question = PALACES[palace["name"]]
    stars = primary_stars(palace)
    opposite = by_id[(palace["id"] + 5) % 12 + 1]
    facets = []
    if not stars:
        facets.append(
            f"Cung {palace['name']} vô chính diệu. Bắt đầu từ phụ tinh tại cung, sau đó xem "
            f"{describe_palace(opposite)} và hai cung tam hợp. "
            "Sao ở cung đối diện vẫn được đọc ở vị trí xung chiếu, với chủ đề của cung gốc của nó."
        )
    if len(stars) == 2:
        pair = tuple(sorted(star["id"] for star in stars))
        facets.append(PAIRS.get(pair) or (
            f"{stars[0]['name']} và {stars[1]['name']} đồng cung. Chủ đề thứ nhất là "
            f"{PRINCIPAL[stars[0]['id']][0].lower()}, chủ đề thứ hai là "
            f"{PRINCIPAL[stars[1]['id']][0].lower()}. Hãy tìm tình huống cả hai cùng xuất hiện "
            "và để ý nét nào được ưu tiên khi hoàn cảnh thay đổi."
        ))
    if palace["body"]:
        facets.append(
            f"Thân cư {palace['name']}. Cách đọc truyền thống đặt thêm trọng số cho chủ đề của cung "
            "này khi xét thói quen hành động và những cam kết được duy trì theo thời gian."
        )
    if palace["tuan"]:
        facets.append("Có Tuần. Theo cách đọc biểu tượng, sự biểu hiện của các sao ở đây có thể cần thêm điều kiện và thời gian để rõ. Hãy theo dõi cách chủ đề thay đổi qua những bối cảnh khác nhau.")
    if palace["triet"]:
        facets.append("Có Triệt. Có thể đọc như một điểm chặn hoặc đổi nhịp khiến cách làm phải xét lại. Chú ý các lần phải đặt lại giới hạn hoặc làm theo trình tự khác.")
    stage = palace["stage"]
    return {
        "id": palace["id"],
        "title": palace["name"],
        "position": palace["canChi"],
        "subject": subject,
        "context": context,
        "principal": [read_principal(star, palace["name"]) for star in stars],
        "secondary": [read_secondary(star) for star in palace["stars"] if not star["main"]],
        "facets": facets,
        "connections": list(relate(palace, by_id)),
        "rhythm": (
            f"{palace['polarity']} {palace['element']}. Vòng Tràng Sinh ở {stage}, "
            f"gợi {STAGES[stage]}. Đại hạn {palace['decade']}–{palace['decade'] + 9} tuổi "
            f"theo số tuổi trên lá số. Địa chi tiểu hạn tại ô này là {palace['minorBranch']}."
        ),
        "question": question,
    }


def overview(chart, by_name):
    life = by_name["Mệnh"]
    body = next(palace for palace in by_name.values() if palace["body"])
    career, assets, outside = (by_name[label] for label in ("Quan Lộc", "Tài Bạch", "Thiên Di"))
    primary = primary_stars(life)
    life_emphasis = (
        "Các chủ đề nổi bật là " + " và ".join(PRINCIPAL[star["id"]][0].lower() for star in primary) + "."
        if primary else "Trục Mệnh–Thiên Di và các phụ tinh ở Mệnh là điểm bắt đầu phù hợp để đọc trường hợp vô chính diệu."
    )
    body_stars = primary_stars(body)
    body_emphasis = (
        "Xem cách " + " và ".join(PRINCIPAL[star["id"]][0].lower() for star in body_stars)
        + " được vận dụng vào các việc cậu làm đều đặn."
        if body_stars else "Các sao phụ tại cung Thân và các cung chiếu giúp giải thích cách chủ đề này biểu hiện."
    )
    return [
        {
            "title": "Mệnh và Thân",
            "text": (
                f"Lá số có {describe_palace(life)}. {life_emphasis} "
                f"Thân cư {body['name']} ở {body['branch']}. {body_emphasis} Khi đọc hai cung, "
                "hãy liên hệ điều mình thường coi trọng với cách thực sự phân bổ thời gian và sức lực."
            ),
        },
        {
            "title": "Công việc, nguồn lực và môi trường",
            "text": (
                f"Tam hợp của Mệnh nối với {describe_palace(career)} và {describe_palace(assets)}. "
                f"Đối diện Mệnh là {describe_palace(outside)}. "
                "Có thể xét lần lượt sở trường cá nhân, cách làm một công việc, cách giữ nguồn lực "
                "từ công việc đó và mức độ phù hợp khi chuyển sang môi trường mới."
            ),
        },
        {
            "title": "Nạp âm, Cục, chủ Mệnh và chủ Thân",
            "text": (
                f"Nạp âm năm sinh là {chart['element'].title()}, Cục là {chart['bureau']}. "
                f"{chart['elementRelation']}. {RELATIONS[chart['elementRelation']]} "
                f"Chủ Mệnh {chart['lifeLord']} và chủ Thân {chart['bodyLord']} là hai danh xưng "
                "tra từ địa chi năm sinh. Khi xem sao đóng ở Mệnh và Thân, dùng các mục chính tinh "
                "ghi trong hai cung tương ứng."
            ),
        },
    ]


def annual_reading(chart):
    annual = chart["annual"]
    age = annual["age"]
    minor = next(palace for palace in chart["palaces"] if palace["minorBranch"] == annual["branch"])
    decade = next(
        (palace for palace in chart["palaces"] if palace["decade"] <= age <= palace["decade"] + 9),
        None,
    )
    decade_text = (
        f"Tuổi {age} nằm trong đại hạn {decade['decade']}–{decade['decade'] + 9} ở cung {decade['name']}. "
        f"Chủ đề của đại hạn là {PALACES[decade['name']][0].split('.')[0].lower()}."
        if decade else f"Tuổi {age} nằm ngoài các khoảng đại hạn hiển thị trên lá số."
    )
    entries = []
    for palace in chart["palaces"]:
        if palace["annualStars"]:
            entries.append({
                "id": palace["id"],
                "title": palace["name"],
                "position": palace["canChi"],
                "context": PALACES[palace["name"]][1],
                "stars": [read_secondary(star) for star in palace["annualStars"]],
            })
    return {
        "title": f"{annual['year']} · {annual['canChi']} · {age} tuổi mụ",
        "intro": f"Tiểu hạn ở cung {minor['name']} tại {minor['branch']}. {decade_text}",
        "minorContext": PALACES[minor["name"]][1],
        "palaces": entries,
    }


def build_reading(chart):
    by_id = {palace["id"]: palace for palace in chart["palaces"]}
    by_name = {palace["name"]: palace for palace in chart["palaces"]}
    return {
        "overview": overview(chart, by_name),
        "palaces": [palace_reading(by_name[name], by_id) for name in PALACES],
        "annual": annual_reading(chart),
    }
