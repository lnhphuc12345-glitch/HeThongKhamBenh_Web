import sqlite3
import threading
from datetime import datetime

from cau_hinh import TEN_CO_SO_DU_LIEU


class CoSoDuLieu:
    """Quản lý việc lưu và đọc dữ liệu SQLite."""

    def __init__(self, duong_dan=TEN_CO_SO_DU_LIEU):
        self.duong_dan = duong_dan
        self.khoa = threading.Lock()
        self.tao_cac_bang()

    def ket_noi(self):
        return sqlite3.connect(self.duong_dan, timeout=10)

    def tao_cac_bang(self):
        with self.khoa, self.ket_noi() as ket_noi:
            ket_noi.execute("""
                CREATE TABLE IF NOT EXISTS benh_nhan (
                    ma_benh_nhan TEXT PRIMARY KEY,
                    ho_ten TEXT NOT NULL,
                    muc_do TEXT NOT NULL,
                    so_may_can INTEGER NOT NULL,
                    so_y_ta_can INTEGER NOT NULL,
                    trang_thai TEXT NOT NULL,
                    so_phong INTEGER,
                    thoi_gian_tiep_nhan TEXT NOT NULL,
                    thoi_gian_bat_dau TEXT,
                    thoi_gian_hoan_thanh TEXT
                )
            """)
            ket_noi.execute("""
                CREATE TABLE IF NOT EXISTS nhat_ky_he_thong (
                    ma_nhat_ky INTEGER PRIMARY KEY AUTOINCREMENT,
                    thoi_gian TEXT NOT NULL,
                    loai_su_kien TEXT NOT NULL,
                    noi_dung TEXT NOT NULL
                )
            """)
            ket_noi.commit()

    def lay_so_thu_tu_lon_nhat(self):
        """Lấy số lớn nhất trong mã BNxxx để không bị trùng mã sau khi đặt lại."""
        with self.khoa, self.ket_noi() as ket_noi:
            dong = ket_noi.execute("""
                SELECT MAX(CAST(SUBSTR(ma_benh_nhan, 3) AS INTEGER))
                FROM benh_nhan
            """).fetchone()
            return int(dong[0] or 0)

    def them_benh_nhan(self, benh_nhan):
        with self.khoa, self.ket_noi() as ket_noi:
            ket_noi.execute("""
                INSERT INTO benh_nhan (
                    ma_benh_nhan, ho_ten, muc_do,
                    so_may_can, so_y_ta_can,
                    trang_thai, so_phong,
                    thoi_gian_tiep_nhan,
                    thoi_gian_bat_dau,
                    thoi_gian_hoan_thanh
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                benh_nhan["ma"],
                benh_nhan["ho_ten"],
                benh_nhan["muc_do"],
                benh_nhan["tai_nguyen_can"][0],
                benh_nhan["tai_nguyen_can"][1],
                benh_nhan["trang_thai"],
                benh_nhan.get("so_phong"),
                benh_nhan["thoi_gian_tiep_nhan"],
                benh_nhan.get("thoi_gian_bat_dau"),
                benh_nhan.get("thoi_gian_hoan_thanh"),
            ))
            ket_noi.commit()

    def cap_nhat_benh_nhan(self, benh_nhan):
        with self.khoa, self.ket_noi() as ket_noi:
            ket_noi.execute("""
                UPDATE benh_nhan
                SET trang_thai = ?,
                    so_phong = ?,
                    thoi_gian_bat_dau = ?,
                    thoi_gian_hoan_thanh = ?
                WHERE ma_benh_nhan = ?
            """, (
                benh_nhan["trang_thai"],
                benh_nhan.get("so_phong"),
                benh_nhan.get("thoi_gian_bat_dau"),
                benh_nhan.get("thoi_gian_hoan_thanh"),
                benh_nhan["ma"],
            ))
            ket_noi.commit()

    def danh_dau_da_huy(self, danh_sach_ma):
        """Đánh dấu các bệnh nhân của phiên bị đặt lại là đã hủy."""
        if not danh_sach_ma:
            return
        with self.khoa, self.ket_noi() as ket_noi:
            ket_noi.executemany("""
                UPDATE benh_nhan
                SET trang_thai = 'DA_HUY'
                WHERE ma_benh_nhan = ?
            """, [(ma,) for ma in danh_sach_ma])
            ket_noi.commit()

    def ghi_nhat_ky(self, loai_su_kien, noi_dung):
        with self.khoa, self.ket_noi() as ket_noi:
            ket_noi.execute("""
                INSERT INTO nhat_ky_he_thong (
                    thoi_gian, loai_su_kien, noi_dung
                )
                VALUES (?, ?, ?)
            """, (
                datetime.now().isoformat(timespec="seconds"),
                loai_su_kien,
                noi_dung,
            ))
            ket_noi.commit()

    def lay_danh_sach_benh_nhan(self, gioi_han=100):
        with self.khoa, self.ket_noi() as ket_noi:
            return ket_noi.execute("""
                SELECT
                    ma_benh_nhan, ho_ten, muc_do, trang_thai,
                    so_phong, thoi_gian_tiep_nhan,
                    thoi_gian_bat_dau, thoi_gian_hoan_thanh
                FROM benh_nhan
                ORDER BY thoi_gian_tiep_nhan DESC
                LIMIT ?
            """, (gioi_han,)).fetchall()
