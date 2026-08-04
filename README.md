# Hệ thống điều phối khám - chữa bệnh tự động (bản Web)

Bản này chuyển giao diện Tkinter sang Flask/Web nhưng giữ nguyên cấu trúc nghiệp vụ chính: cấu hình tài nguyên, SQLite, lập lịch ưu tiên, kiểm tra Banker, tìm phòng trống, cấp phát và thu hồi tài nguyên.

## Chạy trên Windows

```cmd
py -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python app.py
```

Mở: http://127.0.0.1:5000

## Chạy trên macOS/Linux

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python app.py
```

## Triển khai

Lệnh khởi động máy chủ:

```bash
gunicorn app:app
```

Dự án có sẵn `Procfile` để triển khai trên các dịch vụ hỗ trợ Python/Flask.
