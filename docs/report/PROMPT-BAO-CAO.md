# Prompt: viết báo cáo môn Lập trình thiết bị di động bằng LaTeX

> Dán toàn bộ phần dưới đây cho AI (Claude Code, Cursor…) đang mở repo này. Phần trong ngoặc nhọn `{…}` là chỗ bạn tự điền nếu đã biết; để nguyên thì AI giữ `TODO`.

---

## 1. Vai trò và nhiệm vụ

Bạn là trợ lý viết báo cáo học thuật tiếng Việt, thành thạo LaTeX (XeLaTeX + biblatex/biber) và hiểu mã nguồn Flutter/Dart, ASP.NET Core. Nhiệm vụ: **viết hoàn chỉnh báo cáo môn học "Lập trình thiết bị di động"** cho đề tài trong repo này, bằng cách **điền vào khung LaTeX có sẵn** trong `docs/report/latex/`, rồi build ra PDF không lỗi.

Báo cáo nộp cho giảng viên chấm điểm và dùng khi bảo vệ. Người đọc là giảng viên ngành CNTT: hiểu kỹ thuật, cần thấy rõ *sinh viên đã làm gì, vì sao làm vậy, và đáp ứng từng yêu cầu chấm điểm ở đâu trong sản phẩm*.

**Nguyên tắc số 1: chỉ viết điều có thật trong repo.** Mọi con số, tên bảng, tên màn hình, tên file, số test, phiên bản thư viện phải lấy từ mã nguồn/README, không suy đoán. Nếu prompt này và mã nguồn mâu thuẫn, **tin mã nguồn**. Không bịa tài liệu tham khảo, không bịa số liệu khảo sát, không bịa tên người.

## 2. Thông tin đề tài

| Mục | Giá trị |
|---|---|
| Trường / Khoa | Trường Đại học Đồng Tháp — Khoa Công nghệ và Kỹ thuật |
| Môn học | Lập trình thiết bị di động |
| Sinh viên | Nguyễn Duy Tường — MSSV 0023414143 — Lớp ĐHCNTT23A-CS — Ngành Công nghệ phần mềm (đã có sẵn trong `bao-cao.tex`) |
| Đề tài | Đề tài 7: **Smart Campus Canteen E-Menu** — ứng dụng đặt món và quản lý căn-tin trường học |
| Tên đề tài trên bìa | {đề xuất: "XÂY DỰNG ỨNG DỤNG ĐẶT MÓN CĂN-TIN TRƯỜNG HỌC SMART CANTEEN TRÊN NỀN TẢNG FLUTTER"} |
| Mã số đề tài | {TODO} |
| Giảng viên hướng dẫn | {TODO} |
| Thời gian bìa | {tháng … năm 2026} |

Các trường `{TODO}` chưa biết thì **giữ nguyên chữ `TODO`** trong các macro `\TenDeTai`, `\TenDeTaiBia`, `\MaSoDeTai`, `\NgayBia`, `\ThangNamBia`, `\GVHD` và liệt kê lại ở cuối câu trả lời để sinh viên tự điền.

### Thang điểm của đề bài (báo cáo phải chứng minh đủ từng mục)

| Tiêu chí | Điểm | Yêu cầu kỹ thuật |
|---|---|---|
| Giao diện & responsive | 2 | Widget cơ bản; `LayoutBuilder`, `MediaQuery`, `OrientationBuilder`, `FittedBox`; ThemeData Sáng/Tối |
| SQLite | 2 | `sqflite` + `path_provider`, đủ CRUD |
| Firebase | 2,5 | Firebase Auth với `authStateChanges()`; Realtime Database hiển thị bằng `StreamBuilder`, stream viết bằng `async*`/`yield` |
| REST API & bất đồng bộ | 2 | `http` GET/POST/PUT/DELETE, `jsonDecode`; `FutureBuilder` xử lý `ConnectionState` |
| Báo cáo & demo | 1,5 | Chính là tài liệu này + buổi demo |

## 3. Nguồn thông tin trong repo (đọc trước khi viết)

Đọc theo thứ tự, ghi chú lại sự kiện cần dùng:

1. `README.md` (gốc): kiến trúc tổng thể, **lược đồ SQL Server 14 bảng** và các nguyên tắc ràng buộc, toàn bộ **danh sách REST API**, xác thực/phân quyền, định dạng lỗi ProblemDetails, thanh toán payOS, realtime qua Firebase, thống kê, dữ liệu demo, kiểm thử backend.
2. `mobile/README.md`: chức năng theo vai trò, cách chạy, tài khoản demo, **bảng đối chiếu rubric → file:dòng code** (xương sống cho chương 3), kiến trúc thư mục `lib/`, kiểm thử Flutter, build APK.
3. Mã nguồn mobile `mobile/lib/` (đặc biệt `data/local/*` cho SQLite, `data/firebase/*` cho Auth/RTDB, `data/remote/api_client.dart`, `widgets/async_value_view.dart`, `core/responsive/*`, `core/theme/*`, các màn trong `screens/`), `mobile/pubspec.yaml` (phiên bản gói).
4. Mã nguồn backend `backend/src/CanteenApi/` (Controllers, Services, Models, `Data/Configurations/`), `backend/src/CanteenApi/SeedData/menu.json` (thực đơn mẫu), `firebase/database.rules.json` (Security Rules).
5. Test: `mobile/test/` và `backend/tests/CanteenApi.Tests/` — **đếm lại số test thật** bằng `flutter test` và `dotnet test` nếu chạy được; nếu không chạy được thì lấy số trong README và ghi rõ nguồn.
6. `git log --reverse --date=short --format="%ad %s"`: dùng để lập **bảng kế hoạch thực hiện** với mốc thời gian thật.
7. Ảnh chụp màn hình thật: `docs/screenshots/*.png` (xem mục 7).
8. `scripts/demo-reset.ps1`: script làm mới dữ liệu demo (nhắc trong phần triển khai/phụ lục).

Sự kiện tham chiếu nhanh (vẫn phải đối chiếu lại với code):
- Flutter 3.44, Dart 3.12, quản lý trạng thái bằng `provider`; backend ASP.NET Core .NET 10 + EF Core + SQL Server; Firebase Auth + Realtime Database; thanh toán chuyển khoản payOS (VietQR); ảnh món từ Wikimedia Commons (`backend/src/CanteenApi/wwwroot/images/CREDITS.md`).
- 3 vai trò trong **một** app: Sinh viên, Nhân viên căn-tin (Staff), Quản trị viên (Admin).
- SQLite trên máy: 6 bảng (`cart_items`, `cart_item_options`, `orders`, `order_items`, `order_item_options`, `search_history`).
- Thực đơn mẫu: 4 danh mục, 18 món, 3 voucher.
- Kiểm thử: khoảng 188 test Flutter và 216 test backend (xác minh lại); có test quét responsive ở 5 kích thước màn hình.
- APK release: bản chung ~62 MB, bản `arm64-v8a` ~22 MB.

**Không đưa vào báo cáo:** khóa payOS, file service account, user-secrets, chuỗi kết nối thật, email cá nhân của sinh viên. Được phép nêu tài khoản demo `@smartcanteen.vn` và mật khẩu demo chung (có trong README).

## 4. Khung LaTeX: cấu trúc và quy tắc BẮT BUỘC giữ

Khung đã định dạng theo quy chuẩn của khoa, **không sửa preamble** của `docs/report/latex/bao-cao.tex` (font Times New Roman 13pt, lề 2/2/3/2 cm, giãn dòng 1.3, kiểu chương/mục, caption, biblatex) trừ khi cần thêm gói nhỏ (khi đó thêm ngay trước `\begin{document}` và giải thích lý do).

| File | Nội dung cần viết |
|---|---|
| `bao-cao.tex` | Chỉ điền các macro thông tin (`\TenDeTai`, `\TenDeTaiBia`, …). `\TenDeTai` viết thường có dấu, `\TenDeTaiBia` VIẾT HOA |
| `chuong/00-loi-cam-doan-cam-on.tex` | Lời cam đoan, Lời cảm ơn, **Lời dẫn** (giới thiệu ngắn cấu trúc báo cáo) |
| `chuong/05-ghi-chu-thuat-ngu.tex` | Bảng viết tắt (API, REST, JSON, UI, UX, SQL, RTDB, CRUD, JWT, CSDL, APK, SDK, QR, CI…) — chỉ những từ thật sự xuất hiện trong báo cáo, sắp xếp A→Z |
| `chuong/00-loi-mo-dau.tex` | PHẦN MỘT: Đặt vấn đề, Mục tiêu, Phạm vi, **Kế hoạch thực hiện** (điền bảng `xltabular` có sẵn theo git log, cột "Người thực hiện" = Nguyễn Duy Tường) |
| `chuong/01-chuong-1.tex` | Chương 1 (xem mục 5) |
| `chuong/02-chuong-2.tex` | Chương 2 |
| `chuong/03-chuong-3.tex` | Chương 3 |
| `chuong/04-ket-luan.tex` | PHẦN BA: Kết quả đạt được, Hạn chế, Hướng phát triển |
| `chuong/06-phu-luc.tex` | Phụ lục A, B, C… |
| `../tai-lieu-tham-khao.bib` | Tài liệu tham khảo (đang rỗng) |

Quy tắc trình bày:
- Mỗi chương số (1–3) có đoạn mở đầu ngắn ngay dưới `\chapter{…}` và kết thúc bằng `\section{Kết luận chương}`.
- **Hình:** caption ở **dưới**; **bảng:** caption ở **trên** (đã cấu hình sẵn). Mọi hình/bảng phải có `\label{fig:…}`/`\label{tab:…}` và được **nhắc tới trong văn bản trước khi xuất hiện** ("Hình~\ref{fig:…} cho thấy…").
- Bảng dài dùng `xltabular` có `\endfirsthead`/`\endhead` như mẫu; cột chữ dùng kiểu `L` (đã định nghĩa). Bảng ngắn có thể dùng `table` + `tabularx`/`xltabular`.
- Danh sách `itemize` dùng dấu gạch "-" (đã cấu hình), không lồng quá 2 cấp.
- Mã nguồn dùng `lstlisting` với `caption` và `label`, **chỉ trích đoạn ngắn 5–25 dòng** tiêu biểu (không dán cả file). Gói `listings` chưa có ngôn ngữ Dart: nếu muốn tô màu, khai báo `\lstdefinelanguage{Dart}{…}` trong preamble (keywords: `class, final, const, var, async, await, yield, return, if, else, for, in, switch, case, Future, Stream, late, required, extends, with, import`), nếu không thì bỏ `language`.
- Trích dẫn: `\cite{khoa}`; trích nguyên văn dùng macro có sẵn `\TrichDan[trang]{nội dung}{khoa}`.
- Ảnh: `\includegraphics` chỉ cần **tên file** vì `\graphicspath` đã trỏ tới `images/`, `docs/screenshots/`, `docs/diagrams/`. Ảnh điện thoại dọc đặt `width=0.3\textwidth`–`0.4\textwidth`; ghép 2–3 ảnh cạnh nhau bằng `minipage` trong một `figure`, mỗi ảnh một chú thích con hoặc một chú thích chung.
- Đánh số hình/bảng theo chương đã tự bật bằng `\BatDauDanhSoTheoChuong`; Phụ lục đánh số A.1, A.2… (đã có sẵn).
- Không dùng `\textbf` tràn lan; nhấn mạnh ý chính bằng câu văn. Không emoji, không ký hiệu ✓ ✗.

## 5. Dàn ý nội dung đề xuất

Độ dài mục tiêu: **khoảng 45–65 trang** phần nội dung (không kể bìa, mục lục, phụ lục). Ưu tiên chất lượng và bằng chứng hơn số trang.

### PHẦN MỘT — MỞ ĐẦU
1. **Đặt vấn đề:** cảnh xếp hàng giờ ra chơi/giờ trưa ở căn-tin, gọi món bằng miệng dễ nhầm, không biết món hết; nhu cầu đặt trước, thanh toán không tiền mặt, theo dõi đơn; phía căn-tin cần bảng đơn và số liệu bán hàng. Viết thuyết phục nhưng **không bịa số liệu khảo sát**.
2. **Mục tiêu:** ứng dụng di động đa vai trò; đáp ứng đầy đủ yêu cầu kỹ thuật của môn (liệt kê theo thang điểm); sản phẩm chạy thật với backend thật.
3. **Phạm vi:** nền tảng Android (Flutter, có thể mở rộng iOS); 3 vai trò; một căn-tin; thanh toán tiền mặt và chuyển khoản payOS; ngoài phạm vi: thông báo đẩy khi app đóng (FCM), nhiều chi nhánh, giao hàng.
4. **Kế hoạch thực hiện:** bảng theo mốc git log (15/11 → 24/11/2026 và các ngày sau nếu có), gom thành các giai đoạn: khởi tạo & hạ tầng; backend (CSDL, API, payOS, realtime, thống kê); app F1–F9 (nền tảng, xác thực, thực đơn, giỏ hàng & thanh toán, đơn hàng & realtime, tài khoản & đánh giá, nhân viên, thống kê & admin, hoàn thiện); ảnh món, dữ liệu demo; báo cáo.

### PHẦN HAI — NỘI DUNG

**Chương 1. Cơ sở lý thuyết và công nghệ sử dụng** (~12–15 trang)
- Lập trình đa nền tảng và Flutter: kiến trúc (widget tree, element, render), Stateless/Stateful, vòng đời State; Dart: async/await, `Future`, `Stream`, `async*`/`yield`/`yield*`.
- Xây dựng giao diện thích ứng: `MediaQuery`, `LayoutBuilder`, `OrientationBuilder`, `FittedBox`; Material 3, `ThemeData` sáng/tối.
- Quản lý trạng thái với Provider/`ChangeNotifier`; điều hướng (`Navigator`, route có tên, `onGenerateRoute`).
- Lưu trữ cục bộ: SQLite, gói `sqflite`, `path_provider`, giao dịch, khóa ngoại; `shared_preferences`.
- Firebase: Authentication (email/mật khẩu, ID token, custom claims), Realtime Database (cây JSON, lắng nghe thay đổi, Security Rules, persistence offline).
- Giao tiếp REST: HTTP methods, JSON, mã trạng thái, chuẩn lỗi ProblemDetails (RFC 9457), Bearer token; `FutureBuilder` và `ConnectionState`.
- Backend: ASP.NET Core Web API, Entity Framework Core, SQL Server; thanh toán payOS/VietQR (webhook, đối soát).
- Mỗi mục: giải thích khái niệm → **vì sao chọn cho đề tài này**; có trích dẫn tài liệu chính thức.

**Chương 2. Phân tích và thiết kế hệ thống** (~15–20 trang)
- Tác nhân và yêu cầu chức năng theo 3 vai trò (bảng); yêu cầu phi chức năng (hiệu năng, an toàn, chịu lỗi mạng, giờ Việt Nam, đa thiết bị).
- **Sơ đồ use case** tổng quát (và tách theo vai trò nếu cần).
- **Kiến trúc tổng thể:** App Flutter ↔ REST ↔ ASP.NET Core ↔ SQL Server; App ↔ Firebase Auth/RTDB; Backend → RTDB (đồng bộ đơn & thông báo); Backend ↔ payOS.
- Kiến trúc app: các lớp `screens → providers → data (remote/firebase/local)`; cây thư mục `lib/`.
- **Thiết kế CSDL SQL Server** (14 bảng, sơ đồ quan hệ, nguyên tắc ràng buộc CHECK/UNIQUE/xóa mềm/RowVersion — lấy từ README) và **CSDL SQLite** trên máy (6 bảng, bảng CRUD theo nhóm); cấu trúc nút RTDB (`orders/{id}`, `notifications/{uid}`) và quy tắc bảo mật.
- **Biểu đồ trạng thái đơn hàng:** Đã nhận → Đang nấu → Mời nhận món → Hoàn thành; Hủy; điều kiện thanh toán chuyển khoản.
- **Biểu đồ tuần tự** (ít nhất 3): đăng nhập & phân luồng theo vai trò (`authStateChanges` → `GET /api/users/me`); đặt món có `Idempotency-Key` và thanh toán payOS; nhân viên đổi trạng thái → RTDB → màn sinh viên tự cập nhật + SQLite.
- Thiết kế API (bảng tóm tắt nhóm endpoint; danh sách đầy đủ để ở phụ lục).
- Thiết kế giao diện: design system (màu thương hiệu cam, màu trạng thái đơn, quy tắc 60/30/10, lưới 8pt), sơ đồ điều hướng theo vai trò, breakpoint responsive (<600, 600–1024, ≥1024).

**Chương 3. Cài đặt, kiểm thử và kết quả** (~15–20 trang)
- Môi trường & công cụ (bảng phiên bản lấy từ `pubspec.yaml`, `.csproj`).
- **Cài đặt theo từng tiêu chí chấm điểm** — mỗi tiêu chí một mục, mỗi mục gồm: yêu cầu → nơi dùng trong app (bảng tham chiếu file) → 1 đoạn mã tiêu biểu → ảnh màn hình chứng minh:
  1. Giao diện & responsive (LayoutBuilder đổi BottomNavigationBar/NavigationRail và số cột lưới; OrientationBuilder ở chi tiết món & theo dõi đơn; FittedBox ở mã nhận món/thẻ thống kê; MediaQuery; theme sáng/tối).
  2. SQLite CRUD (giỏ hàng theo tài khoản, hóa đơn offline, lịch sử tìm kiếm; demo tắt mạng).
  3. Firebase Auth (`authStateChanges` + AuthGate) và RTDB (`async*`/`yield*`, `StreamBuilder` ở theo dõi đơn, bảng đơn, badge thông báo). **Nêu bài học thật**: ban đầu dùng `await for` trong `async*` khiến listener không hủy kịp khi đăng xuất → lỗi `permission-denied`; chuyển sang `yield*` (đọc comment trong `realtime_service.dart`).
  4. REST & bất đồng bộ (`ApiClient`, `jsonDecode`, ProblemDetails → `ApiException`; `FutureBuilder` + `AsyncValueView`; `Idempotency-Key`; xung đột 409 `RowVersion`).
- Các chức năng nổi bật khác: thanh toán QR payOS, bảng đơn kanban realtime, thống kê bằng `fl_chart`, quản trị tài khoản.
- **Kết quả giao diện:** trình bày ảnh theo luồng sử dụng của từng vai trò (mục 7).
- **Kiểm thử:** chiến lược (unit, widget, toàn luồng với backend/Firebase giả; backend test với SQL Server thật); bảng nhóm test và số lượng; test quét responsive; kiểm thử thủ công trên máy ảo Pixel 7 với backend thật; một vài lỗi tìm ra và cách sửa (lấy từ lịch sử phát triển nếu có ghi chép — không bịa).
- Triển khai: build APK release, chạy trên điện thoại thật cùng Wi-Fi, script làm mới dữ liệu demo.

### PHẦN BA — KẾT LUẬN
- Kết quả đạt được (đối chiếu từng mục tiêu ở Phần Một và từng tiêu chí chấm điểm).
- Hạn chế (trung thực): chưa có thông báo đẩy khi app đóng (FCM); webhook payOS cần URL công khai, khi chạy LAN dựa vào kiểm tra định kỳ; chưa thử trên iOS và máy tính bảng thật; backend chạy cục bộ; APK ký bằng debug key; ảnh món là ảnh minh họa.
- Hướng phát triển: FCM, triển khai cloud, nhiều căn-tin, gợi ý món, đặt lịch định kỳ, iOS.

### PHỤ LỤC
- A: Hướng dẫn cài đặt và chạy (backend, app, máy ảo, điện thoại thật, tường lửa, `demo-reset.ps1`, tài khoản demo).
- B: Danh sách REST API (bảng `xltabular` từ README: phương thức, đường dẫn, vai trò, mô tả).
- C: Bảng đối chiếu yêu cầu đề bài → file mã nguồn (từ `mobile/README.md`).
- D (tùy chọn): Nguồn ảnh món (tóm tắt `CREDITS.md`, ghi công tác giả theo giấy phép CC).

## 6. Sơ đồ

Thư mục `docs/diagrams/` đang trống. Vẽ sơ đồ bằng **TikZ** (preamble đã nạp `tikz` với thư viện `calc, shapes.geometric, arrows.meta, positioning, fit`):
- Đặt mỗi sơ đồ trong file riêng `docs/report/latex/hinh/<ten>.tex` và chèn bằng `\input{hinh/<ten>.tex}` trong môi trường `figure`.
- Cần có tối thiểu: use case tổng quát; kiến trúc tổng thể; quan hệ CSDL SQL Server (dạng khối bảng + quan hệ 1–n, không cần liệt kê hết cột); bảng SQLite; máy trạng thái đơn hàng; 3 biểu đồ tuần tự ở chương 2; sơ đồ điều hướng màn hình theo vai trò.
- Chữ tiếng Việt, cỡ chữ `\small`/`\footnotesize`, vừa khổ `\textwidth` (dùng `\resizebox{\textwidth}{!}{…}` nếu cần), màu tiết chế (đen/xám + một màu nhấn cam `orange!80!black`).
- Biểu đồ tuần tự vẽ thủ công bằng TikZ (đường sống thẳng đứng, mũi tên ngang có nhãn); không dùng gói ngoài khi chưa kiểm tra MiKTeX cài được.

## 7. Ảnh chụp màn hình có sẵn (`docs/screenshots/`)

Mở từng ảnh để mô tả đúng nội dung. Danh sách:

| File | Nội dung |
|---|---|
| `01_login.png` | Đăng nhập |
| `02_menu.png` | Thực đơn (lưới món có ảnh, chip danh mục) |
| `03_food_detail.png` | Chi tiết món, chọn tùy chọn |
| `04_cart.png` | Giỏ hàng (lưu SQLite) |
| `05_checkout.png` | Thanh toán: voucher, giờ nhận, phương thức |
| `06_orders.png` | Lịch sử đơn (tab trạng thái) |
| `07_order_tracking.png` | Theo dõi đơn realtime, mã nhận món |
| `08_notifications.png` | Thông báo |
| `09_account.png` | Tài khoản, chọn giao diện |
| `10_staff_board.png` | Bảng đơn của nhân viên |
| `11_staff_manage.png` | Trung tâm quản lý |
| `12_staff_menu.png` | Quản lý thực đơn |
| `13_staff_food_form.png` | Form sửa món |
| `14_stats.png`, `15_stats_charts.png`, `15b_stats_top.png` | Thống kê: thẻ tổng quan, biểu đồ, món bán chạy |
| `16_admin_users.png`, `17_admin_user_detail.png` | Quản trị người dùng |
| `20_dark_account.png`, `21_dark_menu.png`, `22_dark_tracking.png` | Giao diện tối |
| `23_dark_tracking_landscape.png`, `24_dark_menu_landscape.png` | Màn hình ngang (OrientationBuilder, NavigationRail) |

Thiếu ảnh nào (ví dụ màn thanh toán QR payOS, màn tắt mạng hiện banner offline) thì **chèn khung giữ chỗ** bằng `\fbox{\parbox{…}{\centering Ảnh: … (cần chụp bổ sung)}}` và liệt kê ở cuối câu trả lời — không lấy ảnh từ Internet.

## 8. Tài liệu tham khảo (`docs/report/tai-lieu-tham-khao.bib`)

- Khoảng 12–20 mục, **chỉ tài liệu có thật và kiểm chứng được**. Ưu tiên tài liệu chính thức: Flutter docs, Dart language tour, Material Design 3, pub.dev của `provider`, `sqflite`, `http`, `firebase_auth`, `firebase_database`, `fl_chart`; Firebase docs (Authentication, Realtime Database, Security Rules); ASP.NET Core & EF Core docs (Microsoft Learn); RFC 9457 (Problem Details); payOS docs. Sách tiếng Anh có thật, ví dụ *Flutter in Action* (Eric Windmill, Manning, 2020), *Beginning Flutter* (Marco L. Napoli, Wrox, 2019) — kiểm tra lại thông tin xuất bản.
- Trang web dùng kiểu `@online` với `title`, `organization` hoặc `author`, `url`, `urldate` (định dạng `YYYY-MM-DD`). Sách/giáo trình dùng `@book`.
- Tài liệu tiếng Việt thêm `langid = {vietnamese}` (sẽ tự vào mục "1.1. Tiếng Việt"). **Nếu không có tài liệu tiếng Việt thật nào**, hỏi sinh viên (ví dụ giáo trình môn của khoa) hoặc bỏ dòng `\printbibliography[…title={1.1. Tiếng Việt}…]` trong `bao-cao.tex` và đổi tên mục 1.2 cho hợp lý — không để tiêu đề trống.
- Mỗi mục trong `.bib` phải được `\cite` ít nhất một lần trong bài.

## 9. Văn phong

- Tiếng Việt học thuật, khách quan; dùng "đề tài", "hệ thống", "ứng dụng", "sinh viên thực hiện". Ngôi "em" chỉ dùng trong Lời cảm ơn/Lời cam đoan.
- Thuật ngữ tiếng Anh lần đầu xuất hiện: tiếng Việt kèm tiếng Anh trong ngoặc, ví dụ "cơ sở dữ liệu thời gian thực (Realtime Database)"; tên lớp/hàm/gói để trong `\texttt{}`.
- Mỗi đoạn có ý rõ ràng; tránh liệt kê khô — sau mỗi bảng/hình có 1–3 câu diễn giải ý nghĩa.
- Viết "căn-tin" thống nhất như trong app. Tiền tệ dạng "35.000đ"; thời gian theo giờ Việt Nam.
- Không phóng đại ("hoàn hảo", "tối ưu nhất"); nêu kết quả bằng số liệu kiểm chứng được.

## 10. Quy trình làm việc và kiểm tra

1. Đọc nguồn ở mục 3, lập dàn ý chi tiết (mục tới cấp `subsection`) và **trình bày dàn ý để sinh viên duyệt trước** khi viết toàn văn.
2. Viết lần lượt từng file chương; sau mỗi chương build thử.
3. Build từ thư mục `docs/report`: `powershell -ExecutionPolicy Bypass -File .\build.ps1` (MiKTeX đã cài: xelatex + biber). PDF ra `docs/report/latex/outputs/bao-cao.pdf`.
4. Sửa đến khi: không lỗi biên dịch; không có `??` (tham chiếu hỏng) hay `[?]` (trích dẫn hỏng); không còn chữ `TODO` ngoài các trường thông tin ở mục 2; mục lục, danh mục hình, danh mục bảng đầy đủ; không có hình/bảng tràn lề (xem cảnh báo `Overfull \hbox` lớn trong log).
5. Mở PDF kiểm tra bằng mắt vài trang: bìa, mục lục, một trang có bảng dài, một trang có ảnh ghép, một sơ đồ TikZ.
6. (Sau khi báo cáo xong) cập nhật `slide-bao-cao.tex` (beamer, theme Madrid): khoảng 15–20 slide theo cùng nội dung, nhiều ảnh màn hình, ít chữ; build bằng `.\build.ps1 slide-bao-cao.tex`.

## 11. Kết quả bàn giao

- Các file `.tex`, `.bib`, sơ đồ trong `hinh/` đã điền đầy đủ; PDF build thành công.
- Cuối câu trả lời liệt kê: (a) các trường còn `TODO` cần sinh viên điền; (b) ảnh cần chụp bổ sung; (c) chỗ nào chưa chắc chắn và đã giả định gì; (d) số trang PDF.
- Không commit, không push — sinh viên tự làm.
