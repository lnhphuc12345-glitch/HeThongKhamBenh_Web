import random
import threading
from datetime import datetime

from cau_hinh import (
    DANH_SACH_TEN_MAU,
    SO_BENH_NHAN_CHO_TOI_DA,
    SO_MAY_TOI_DA,
    SO_PHONG_TOI_DA,
    SO_Y_TA_TOI_DA,
    THOI_GIAN_KHAM_LON_NHAT,
    THOI_GIAN_KHAM_NHO_NHAT,
)
from co_so_du_lieu import CoSoDuLieu
from xu_ly import kiem_tra_an_toan_banker, sap_xep_uu_tien, tim_phong_trong


class HeThongDieuPhoiKhamBenh:
    """Phần lõi của ứng dụng, giữ nguyên cơ chế ưu tiên, Banker và cấp phát tài nguyên."""

    def __init__(self):
        self.khoa = threading.RLock()
        self.co_so_du_lieu = CoSoDuLieu()
        self.he_thong_dang_chay = True
        self.lich_kham = {}
        self.nhat_ky_phien = []

        self.so_phong_trong = SO_PHONG_TOI_DA
        self.tai_nguyen_con_lai = [SO_MAY_TOI_DA, SO_Y_TA_TOI_DA]
        self.cap_phat_hien_tai = {}
        self.hang_doi = []
        self.danh_sach_dang_kham = {}
        self.dem_benh_nhan = self.co_so_du_lieu.lay_so_thu_tu_lon_nhat()

        self.ghi_nhat_ky(
            "YEU_CAU",
            "Hệ thống sẵn sàng. Bộ điều phối tự động đã được kích hoạt.",
        )

    @staticmethod
    def _thoi_gian_iso():
        return datetime.now().isoformat(timespec="seconds")

    def ghi_nhat_ky(self, loai_su_kien, noi_dung):
        self.co_so_du_lieu.ghi_nhat_ky(loai_su_kien, noi_dung)
        muc = {
            "thoi_gian": datetime.now().strftime("%H:%M:%S"),
            "loai": loai_su_kien,
            "noi_dung": noi_dung,
        }
        self.nhat_ky_phien.append(muc)
        self.nhat_ky_phien = self.nhat_ky_phien[-200:]

    def tiep_nhan_benh_nhan(self, ho_ten, muc_do="Bình thường"):
        with self.khoa:
            ten_benh_nhan = (ho_ten or "").strip()
            muc_do_uu_tien = muc_do if muc_do in {"Khẩn cấp", "Bình thường"} else "Bình thường"

            if not ten_benh_nhan:
                return False, "Vui lòng nhập họ và tên bệnh nhân."

            he_thong_day = (
                len(self.danh_sach_dang_kham) >= SO_PHONG_TOI_DA
                and len(self.hang_doi) >= SO_BENH_NHAN_CHO_TOI_DA
            )
            if he_thong_day:
                self.ghi_nhat_ky(
                    "CANH_BAO",
                    "Hệ thống từ chối tiếp nhận vì phòng khám và hàng đợi đều đã đầy.",
                )
                return False, "Phòng khám và hàng đợi đều đã đầy."

            self.dem_benh_nhan += 1
            ma_benh_nhan = f"BN{self.dem_benh_nhan:03d}"
            tai_nguyen_can = [1, 2] if muc_do_uu_tien == "Khẩn cấp" else [1, 1]

            benh_nhan = {
                "ma": ma_benh_nhan,
                "ho_ten": ten_benh_nhan,
                "muc_do": muc_do_uu_tien,
                "tai_nguyen_can": tai_nguyen_can,
                "so_phong": None,
                "trang_thai": "DANG_CHO",
                "thoi_gian_tiep_nhan": self._thoi_gian_iso(),
                "thoi_gian_bat_dau": None,
                "thoi_gian_hoan_thanh": None,
                "thu_tu_den": self.dem_benh_nhan,
            }

            self.hang_doi.append(benh_nhan)
            self.co_so_du_lieu.them_benh_nhan(benh_nhan)
            self.ghi_nhat_ky(
                "YEU_CAU",
                f"Bệnh nhân {ma_benh_nhan} ({ten_benh_nhan}) được thêm vào hàng đợi.",
            )
            self.dieu_phoi_benh_nhan()
            return True, f"Đã tiếp nhận {ma_benh_nhan}."

    def tiep_nhan_ngau_nhien(self):
        return self.tiep_nhan_benh_nhan(
            random.choice(DANH_SACH_TEN_MAU),
            random.choice(["Khẩn cấp", "Bình thường"]),
        )

    def dieu_phoi_benh_nhan(self):
        with self.khoa:
            sap_xep_uu_tien(self.hang_doi)

            while self.hang_doi and len(self.danh_sach_dang_kham) < SO_PHONG_TOI_DA:
                vi_tri_duoc_chon = None

                for vi_tri, benh_nhan in enumerate(self.hang_doi):
                    if kiem_tra_an_toan_banker(
                        benh_nhan,
                        self.so_phong_trong,
                        self.tai_nguyen_con_lai,
                        self.cap_phat_hien_tai,
                    ):
                        vi_tri_duoc_chon = vi_tri
                        break

                if vi_tri_duoc_chon is None:
                    break

                benh_nhan = self.hang_doi.pop(vi_tri_duoc_chon)
                so_phong = tim_phong_trong(self.danh_sach_dang_kham)
                if so_phong is None:
                    self.hang_doi.insert(vi_tri_duoc_chon, benh_nhan)
                    break

                so_may_can, so_y_ta_can = benh_nhan["tai_nguyen_can"]
                self.so_phong_trong -= 1
                self.tai_nguyen_con_lai[0] -= so_may_can
                self.tai_nguyen_con_lai[1] -= so_y_ta_can
                self.cap_phat_hien_tai[benh_nhan["ma"]] = [so_may_can, so_y_ta_can]

                benh_nhan["so_phong"] = so_phong
                benh_nhan["trang_thai"] = "DANG_KHAM"
                benh_nhan["thoi_gian_bat_dau"] = self._thoi_gian_iso()
                self.danh_sach_dang_kham[benh_nhan["ma"]] = benh_nhan
                self.co_so_du_lieu.cap_nhat_benh_nhan(benh_nhan)

                self.ghi_nhat_ky(
                    "CAP_PHAT",
                    f"Cấp phát {so_may_can} máy và {so_y_ta_can} y tá cho "
                    f"{benh_nhan['ma']}; đưa vào Phòng {so_phong}.",
                )

                thoi_gian = random.uniform(
                    THOI_GIAN_KHAM_NHO_NHAT,
                    THOI_GIAN_KHAM_LON_NHAT,
                )
                bo_hen_gio = threading.Timer(thoi_gian, self.tien_trinh_kham, args=(benh_nhan["ma"],))
                bo_hen_gio.daemon = True
                self.lich_kham[benh_nhan["ma"]] = bo_hen_gio
                bo_hen_gio.start()

    def tien_trinh_kham(self, ma_benh_nhan):
        with self.khoa:
            self.lich_kham.pop(ma_benh_nhan, None)
            benh_nhan = self.danh_sach_dang_kham.pop(ma_benh_nhan, None)
            if benh_nhan is None:
                return

            tai_nguyen_da_cap = self.cap_phat_hien_tai.pop(ma_benh_nhan, [0, 0])
            self.so_phong_trong += 1
            self.tai_nguyen_con_lai[0] += tai_nguyen_da_cap[0]
            self.tai_nguyen_con_lai[1] += tai_nguyen_da_cap[1]

            benh_nhan["trang_thai"] = "HOAN_THANH"
            benh_nhan["thoi_gian_hoan_thanh"] = self._thoi_gian_iso()
            self.co_so_du_lieu.cap_nhat_benh_nhan(benh_nhan)
            self.ghi_nhat_ky(
                "THU_HOI",
                f"Bệnh nhân {benh_nhan['ma']} ({benh_nhan['ho_ten']}) đã khám xong. "
                f"Giải phóng Phòng {benh_nhan['so_phong']}.",
            )
            self.dieu_phoi_benh_nhan()

    def dat_lai_he_thong(self):
        with self.khoa:
            cac_ma_bi_huy = [benh_nhan["ma"] for benh_nhan in self.hang_doi] + list(
                self.danh_sach_dang_kham.keys()
            )
            for bo_hen_gio in list(self.lich_kham.values()):
                bo_hen_gio.cancel()
            self.lich_kham.clear()

            self.co_so_du_lieu.danh_dau_da_huy(cac_ma_bi_huy)
            self.hang_doi.clear()
            self.danh_sach_dang_kham.clear()
            self.cap_phat_hien_tai.clear()
            self.so_phong_trong = SO_PHONG_TOI_DA
            self.tai_nguyen_con_lai = [SO_MAY_TOI_DA, SO_Y_TA_TOI_DA]
            self.dem_benh_nhan = self.co_so_du_lieu.lay_so_thu_tu_lon_nhat()
            self.ghi_nhat_ky(
                "CANH_BAO",
                "Hệ thống đã được đặt lại; các tiến trình cũ đã bị hủy.",
            )

    def lay_trang_thai(self):
        with self.khoa:
            benh_nhan_theo_phong = {
                benh_nhan["so_phong"]: benh_nhan
                for benh_nhan in self.danh_sach_dang_kham.values()
            }
            phong = []
            for so_phong in range(1, SO_PHONG_TOI_DA + 1):
                phong.append({"so_phong": so_phong, "benh_nhan": benh_nhan_theo_phong.get(so_phong)})

            return {
                "cau_hinh": {
                    "so_phong_toi_da": SO_PHONG_TOI_DA,
                    "so_may_toi_da": SO_MAY_TOI_DA,
                    "so_y_ta_toi_da": SO_Y_TA_TOI_DA,
                    "so_benh_nhan_cho_toi_da": SO_BENH_NHAN_CHO_TOI_DA,
                },
                "tai_nguyen": {
                    "phong_trong": self.so_phong_trong,
                    "may_con_lai": self.tai_nguyen_con_lai[0],
                    "y_ta_con_lai": self.tai_nguyen_con_lai[1],
                },
                "phong": phong,
                "hang_doi": list(self.hang_doi),
                "dang_kham": sorted(
                    self.danh_sach_dang_kham.values(),
                    key=lambda doi_tuong: doi_tuong["so_phong"],
                ),
                "nhat_ky": list(self.nhat_ky_phien),
                "dong_ho": datetime.now().strftime("%H:%M:%S"),
            }

    def lay_lich_su(self, gioi_han=100):
        ten_trang_thai = {
            "DANG_CHO": "Đang chờ",
            "DANG_KHAM": "Đang khám",
            "HOAN_THANH": "Hoàn thành",
            "DA_HUY": "Đã hủy",
        }
        ket_qua = []
        for dong in self.co_so_du_lieu.lay_danh_sach_benh_nhan(gioi_han):
            ket_qua.append(
                {
                    "ma": dong[0],
                    "ho_ten": dong[1],
                    "muc_do": dong[2],
                    "trang_thai": ten_trang_thai.get(dong[3], dong[3]),
                    "so_phong": dong[4] or "",
                    "thoi_gian_tiep_nhan": dong[5] or "",
                    "thoi_gian_bat_dau": dong[6] or "",
                    "thoi_gian_hoan_thanh": dong[7] or "",
                }
            )
        return ket_qua
