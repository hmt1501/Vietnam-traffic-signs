# -*- coding: utf-8 -*-
"""Ánh xạ mã hiệu biển báo (QCVN 41:2019/BGTVT) -> tên tiếng Việt.

Tên lớp trong dataset có thể ở nhiều dạng ("P.102", "p102", "P102-cam-nguoc-chieu"...)
nên dùng get_sign_name() để tra cứu — hàm sẽ chuẩn hóa tên lớp trước khi tra.
"""

import re

# Mã hiệu chuẩn -> tên biển tiếng Việt
SIGN_NAMES = {
    # ============ BIỂN BÁO CẤM (P) ============
    "P101": "Đường cấm",
    "P102": "Cấm đi ngược chiều",
    "P103A": "Cấm xe ô tô",
    "P103B": "Cấm xe ô tô rẽ phải",
    "P103C": "Cấm xe ô tô rẽ trái",
    "P104": "Cấm xe mô tô",
    "P105": "Cấm xe ô tô và xe mô tô",
    "P106A": "Cấm xe ô tô tải",
    "P106B": "Cấm xe ô tô tải (theo khối lượng)",
    "P107": "Cấm xe ô tô khách và xe ô tô tải",
    "P107A": "Cấm xe ô tô khách",
    "P108": "Cấm xe kéo rơ-moóc",
    "P110A": "Cấm xe đạp",
    "P111A": "Cấm xe gắn máy",
    "P112": "Cấm người đi bộ",
    "P113": "Cấm xe người kéo, đẩy",
    "P115": "Hạn chế khối lượng toàn bộ xe",
    "P116": "Hạn chế khối lượng trên trục xe",
    "P117": "Hạn chế chiều cao",
    "P118": "Hạn chế chiều ngang xe",
    "P121": "Cự ly tối thiểu giữa hai xe",
    "P123A": "Cấm rẽ trái",
    "P123B": "Cấm rẽ phải",
    "P124A": "Cấm quay đầu xe",
    "P124B": "Cấm xe ô tô quay đầu xe",
    "P124C": "Cấm rẽ trái và quay đầu xe",
    "P124D": "Cấm rẽ phải và quay đầu xe",
    "P125": "Cấm vượt",
    "P126": "Cấm xe ô tô tải vượt",
    "P127": "Tốc độ tối đa cho phép",
    "P12740": "Tốc độ tối đa cho phép 40 km/h",
    "P12750": "Tốc độ tối đa cho phép 50 km/h",
    "P12760": "Tốc độ tối đa cho phép 60 km/h",
    "P12770": "Tốc độ tối đa cho phép 70 km/h",
    "P12780": "Tốc độ tối đa cho phép 80 km/h",
    "P128": "Cấm sử dụng còi",
    "P130": "Cấm dừng xe và đỗ xe",
    "P131A": "Cấm đỗ xe",
    "P131B": "Cấm đỗ xe ngày lẻ",
    "P131C": "Cấm đỗ xe ngày chẵn",
    "P137": "Cấm rẽ trái và rẽ phải",
    "P245A": "Đi chậm",
    "DP133": "Hết cấm vượt",
    "DP134": "Hết hạn chế tốc độ tối đa",
    "DP135": "Hết tất cả các lệnh cấm",

    # ============ BIỂN BÁO NGUY HIỂM (W) ============
    "W201A": "Chỗ ngoặt nguy hiểm vòng bên trái",
    "W201B": "Chỗ ngoặt nguy hiểm vòng bên phải",
    "W202A": "Nhiều chỗ ngoặt nguy hiểm liên tiếp (bên trái)",
    "W202B": "Nhiều chỗ ngoặt nguy hiểm liên tiếp (bên phải)",
    "W203A": "Đường bị thu hẹp cả hai bên",
    "W203B": "Đường bị thu hẹp về phía trái",
    "W203C": "Đường bị thu hẹp về phía phải",
    "W205A": "Đường giao nhau (ngã tư)",
    "W205B": "Đường giao nhau (ngã ba bên phải)",
    "W205C": "Đường giao nhau (ngã ba bên trái)",
    "W205D": "Đường giao nhau (chữ T)",
    "W205E": "Đường giao nhau (chữ Y)",
    "W207A": "Giao nhau với đường không ưu tiên (ngã tư)",
    "W207B": "Giao nhau với đường không ưu tiên bên phải",
    "W207C": "Giao nhau với đường không ưu tiên bên trái",
    "W208": "Giao nhau với đường ưu tiên",
    "W209": "Giao nhau có tín hiệu đèn",
    "W210": "Giao nhau với đường sắt có rào chắn",
    "W211A": "Giao nhau với đường sắt không có rào chắn",
    "W219": "Dốc xuống nguy hiểm",
    "W220": "Dốc lên nguy hiểm",
    "W221A": "Đường không bằng phẳng",
    "W221B": "Đường có gồ giảm tốc",
    "W224": "Đường người đi bộ cắt ngang",
    "W225": "Trẻ em",
    "W226": "Đường người đi xe đạp cắt ngang",
    "W227": "Công trường",
    "W228": "Đá lở",
    "W233": "Nguy hiểm khác",
    "W235": "Đường đôi",
    "W236": "Kết thúc đường đôi",
    "W239": "Đường cáp điện ở phía trên",
    "W245": "Đi chậm",
    "W245A": "Đi chậm",

    # ============ BIỂN HIỆU LỆNH (R) ============
    "R301A": "Hướng đi phải theo: đi thẳng",
    "R301B": "Hướng đi phải theo: rẽ phải",
    "R301C": "Hướng đi phải theo: rẽ trái",
    "R301D": "Hướng đi phải theo: rẽ phải (sau biển)",
    "R301E": "Hướng đi phải theo: rẽ trái (sau biển)",
    "R302A": "Hướng phải đi vòng chướng ngại vật sang phải",
    "R302B": "Hướng phải đi vòng chướng ngại vật sang trái",
    "R303": "Nơi giao nhau chạy theo vòng xuyến",
    "R304": "Đường dành cho xe thô sơ",
    "R305": "Đường dành cho người đi bộ",
    "R306": "Tốc độ tối thiểu cho phép",
    "R307": "Hết hạn chế tốc độ tối thiểu",
    "R403A": "Đường dành cho xe ô tô",
    "R407A": "Đường một chiều",
    "R409": "Chỗ quay xe",
    "R425": "Bệnh viện",
    "R434": "Bến xe buýt",

    # ============ BIỂN PHỤ (S) ============
    "S509A": "Biển phụ: Chiều cao an toàn",

    # ============ BIỂN CHỈ DẪN (I) ============
    "I423A": "Vị trí người đi bộ sang ngang",
    "I423B": "Vị trí người đi bộ sang ngang",
    "I424A": "Cầu vượt qua đường cho người đi bộ",
    "I434A": "Bến xe buýt",
    "I439": "Tên cầu",

    # Nhóm tổng quát (nếu dataset dùng nhãn nhóm — vd. Zalo AI Challenge)
    "CAM_NGUOC_CHIEU": "Cấm đi ngược chiều",
    "CAM_DUNG_DO": "Cấm dừng và đỗ xe",
    "CAM_RE": "Cấm rẽ",
    "GIOI_HAN_TOC_DO": "Giới hạn tốc độ",
    "CAM_KHAC": "Biển cấm khác",
    "NGUY_HIEM": "Biển nguy hiểm",
    "HIEU_LENH": "Biển hiệu lệnh",
}


def _normalize(name: str) -> str:
    """Chuẩn hóa tên lớp: 'P.102-cam nguoc chieu' -> 'P102CAMNGUOCCHIEU'."""
    return re.sub(r"[^A-Z0-9_]", "", name.upper().replace("-", "_").replace(" ", "_")).strip("_")


def get_sign_name(class_name: str) -> str:
    """Tra tên tiếng Việt của biển báo từ tên lớp trong dataset.

    Trả về tên tiếng Việt kèm mã hiệu, hoặc tên lớp gốc nếu không tra được.
    """
    key = _normalize(class_name)
    if key in SIGN_NAMES:
        return SIGN_NAMES[key]
    # Thử khớp phần đầu: 'P123B_CAM_RE_PHAI' -> 'P123B'
    m = re.match(r"^(DP|[PWRIS])\.?_?(\d+)([A-E]?)", class_name.upper().replace(".", "").replace("-", ""))
    if m:
        code = "".join(m.groups())
        if code in SIGN_NAMES:
            return SIGN_NAMES[code]
        # Bỏ hậu tố chữ cái: 'W201' khi chỉ có 'W201A'
        for suffix in ("A", "B", "C"):
            if code + suffix in SIGN_NAMES:
                return SIGN_NAMES[code + suffix]
        # Ngược lại: 'W245A' khi chỉ có 'W245'
        if code[-1].isalpha() and code[:-1] in SIGN_NAMES:
            return SIGN_NAMES[code[:-1]]
        # Biển tốc độ: P127 + số
        if code.startswith("P127"):
            return SIGN_NAMES["P127"]
    return class_name  # không tra được — trả nguyên tên lớp
