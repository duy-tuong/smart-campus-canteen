# Hồ sơ nộp bài — Smart Campus Canteen E-Menu

Báo cáo môn học **Lập trình thiết bị di động** — Trường Đại học Đồng Tháp, Khoa Công nghệ và Kỹ thuật.

| | |
|---|---|
| Đề tài | Ứng dụng đặt món ăn & quản lý menu căn-tin trường học (Smart Campus Canteen E-Menu) |
| Sinh viên thực hiện | Nguyễn Duy Tường — 0023414143<br>Đỗ Nguyễn Khiêm — 0023414255 |
| Lớp | ĐHCNTT23A-CS |
| Giảng viên hướng dẫn | Đoàn Nhựt Trường |

## Các file nộp

| File | Nội dung |
|---|---|
| [report/BaoCao_SmartCampusCanteen.pdf](report/BaoCao_SmartCampusCanteen.pdf) | **Báo cáo kỹ thuật** (bản nộp: 24 trang nội dung, 39 trang kể cả bìa, mục lục, phụ lục) |
| [slides/BaoCao_SmartCampusCanteen.pptx](slides/BaoCao_SmartCampusCanteen.pptx) | **Slide thuyết trình** (12 slide) |
| [Video demo](https://go.screenpal.com/watch/cOlXIZnayUU) | **Video demo** quay lại kịch bản hoạt động thực tế của ứng dụng theo từng vai trò: sinh viên, nhân viên căn-tin, quản trị viên |
| [apk/app-release.apk](apk/app-release.apk) | **Tệp cài đặt demo** bản release, chạy trên mọi máy Android: điện thoại thật và máy ảo Android Emulator (62 MB) |
| [apk/SmartCanteen-1.0.0-arm64-v8a.apk](apk/SmartCanteen-1.0.0-arm64-v8a.apk) | Cùng bản release, chỉ cho điện thoại Android 64-bit, nhẹ hơn (22 MB) |
| [screenshots/](screenshots) | 23 ảnh chụp màn hình: sinh viên, nhân viên, quản trị, giao diện tối, màn hình ngang |
| Mã nguồn | [`../mobile`](../mobile) (Flutter), [`../backend`](../backend) (ASP.NET Core), [`../firebase`](../firebase) (Security Rules) |

Nguồn để tạo lại tài liệu:

- Báo cáo: LaTeX trong [report/latex](report/latex). Bản nộp: `bao-cao-rut-gon.tex` (chương ở `chuong-rut-gon/`); bản mở rộng (~93 trang, không nộp): `bao-cao.tex` (chương ở `chuong/`, sơ đồ TikZ ở `hinh/` dùng chung cho cả hai bản). Tài liệu tham khảo: [report/tai-lieu-tham-khao.bib](report/tai-lieu-tham-khao.bib). Build bằng `powershell -ExecutionPolicy Bypass -File .\report\build.ps1 bao-cao-rut-gon.tex` (cần MiKTeX: XeLaTeX + Biber).
- Slide: `python build_slides.py` trong [slides](slides) (cần `python-pptx`, `Pillow`).

## Chạy thử ứng dụng

APK chỉ là phần giao diện, cần **backend đang chạy** (SQL Server + Firebase). Cách cài APK lên điện thoại, trỏ app tới máy chạy backend qua Wi-Fi và tài khoản demo xem [mobile/README.md](../mobile/README.md#chạy-app); cách chạy backend xem [README gốc](../README.md#chạy-backend).

Backend cần cấu hình Firebase (service account) và payOS. Các khóa này là thông tin bí mật nên **không có trong repo**, vì vậy ứng dụng được trình bày qua buổi demo trực tiếp.

Tài khoản demo (mật khẩu chung `Canteen@123`): `sv01@smartcanteen.vn`, `sv02@smartcanteen.vn` (sinh viên), `staff@smartcanteen.vn` (nhân viên căn-tin), `admin@smartcanteen.vn` (quản trị viên).

Ảnh món ăn mẫu lấy từ Wikimedia Commons theo giấy phép mở — ghi công tác giả tại [CREDITS.md](../backend/src/CanteenApi/wwwroot/images/CREDITS.md).
