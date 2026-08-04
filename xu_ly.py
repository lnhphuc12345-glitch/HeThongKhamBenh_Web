from cau_hinh import SO_PHONG_TOI_DA


def sap_xep_uu_tien(hang_doi):
    """
    Giải thuật lập lịch ưu tiên:
    - Bệnh nhân khẩn cấp đứng trước.
    - Cùng mức độ thì người đến trước đứng trước.
    """
    hang_doi.sort(
        key=lambda benh_nhan: (
            0 if benh_nhan["muc_do"] == "Khẩn cấp" else 1,
            benh_nhan["thu_tu_den"],
        )
    )


def kiem_tra_an_toan_banker(
    benh_nhan,
    so_phong_trong,
    tai_nguyen_con_lai,
    cap_phat_hien_tai,
):
    """
    Kiểm tra khả năng cấp phát tài nguyên theo hướng Banker.
    """
    if so_phong_trong <= 0:
        return False

    so_may_can, so_y_ta_can = benh_nhan["tai_nguyen_can"]

    if so_may_can > tai_nguyen_con_lai[0]:
        return False

    if so_y_ta_can > tai_nguyen_con_lai[1]:
        return False

    tai_nguyen_gia_lap = [
        tai_nguyen_con_lai[0] - so_may_can,
        tai_nguyen_con_lai[1] - so_y_ta_can,
    ]

    # Bệnh nhân mới hoàn thành và trả tài nguyên.
    tai_nguyen_gia_lap[0] += so_may_can
    tai_nguyen_gia_lap[1] += so_y_ta_can

    # Các bệnh nhân đang khám lần lượt hoàn thành.
    for tai_nguyen_da_cap in cap_phat_hien_tai.values():
        tai_nguyen_gia_lap[0] += tai_nguyen_da_cap[0]
        tai_nguyen_gia_lap[1] += tai_nguyen_da_cap[1]

    return (
        tai_nguyen_gia_lap[0] >= 0
        and tai_nguyen_gia_lap[1] >= 0
    )


def tim_phong_trong(danh_sach_dang_kham):
    cac_phong_dang_dung = {
        benh_nhan["so_phong"]
        for benh_nhan in danh_sach_dang_kham.values()
        if benh_nhan.get("so_phong") is not None
    }

    for so_phong in range(1, SO_PHONG_TOI_DA + 1):
        if so_phong not in cac_phong_dang_dung:
            return so_phong

    return None
