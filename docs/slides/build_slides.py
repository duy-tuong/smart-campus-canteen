"""Build slide bao cao cuoi mon - Smart Campus Canteen (nhan dien DThU).

    cd docs/slides
    python -I build_slides.py            # -> BaoCao_SmartCampusCanteen.pptx

Dung khung/brand tu dthu_deck.py (skill dthu-slides), bo sung cac bo cuc rieng
(bia co anh app, so do kien truc, luong du lieu, day anh dien thoai...).
"""
import os, sys
from pptx.util import Inches, Pt
from pptx.enum.shapes import MSO_SHAPE, MSO_CONNECTOR
from pptx.oxml.ns import qn
from lxml import etree

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
os.chdir(HERE)
from dthu_deck import (Deck, box, text, picture, gradient, find_logo, rgb,
                       BLUE, SKY, NAVY, RED, INK, TEXT, MUTED, LINE, CARD, CARD2, STROKE, WHITE, SANS, W, H)

SHOT = os.path.join(HERE, "..", "screenshots")
MONO = "Consolas"


def shot(name):
    return os.path.join(SHOT, name)


# ---------- helpers ----------
def phone(s, name, x, y, h, rot=0, w=None):
    """Anh chup man hinh dien thoai: bo goc, vien xam xanh, bong nhe. Giu ti le."""
    from PIL import Image
    iw, ih = Image.open(shot(name)).size
    if w is None:
        w = h * iw / ih
    else:
        h = w * ih / iw
    pic = s.shapes.add_picture(shot(name), Inches(x), Inches(y), Inches(w), Inches(h))
    pic.auto_shape_type = MSO_SHAPE.ROUNDED_RECTANGLE
    geom = pic._element.spPr.find(qn("a:prstGeom"))
    av = geom.find(qn("a:avLst"))
    if av is None:
        av = etree.SubElement(geom, qn("a:avLst"))
    for g in list(av):
        av.remove(g)
    etree.SubElement(av, qn("a:gd"), name="adj", fmla="val 5000")
    pic.line.color.rgb = rgb("9FB3C8"); pic.line.width = Pt(1.25)
    ef = etree.SubElement(pic._element.spPr, qn("a:effectLst"))
    sh = etree.SubElement(ef, qn("a:outerShdw"), blurRad="114300", dist="38100", dir="5400000", algn="t", rotWithShape="0")
    c = etree.SubElement(sh, qn("a:srgbClr"), val="0B4F7C"); etree.SubElement(c, qn("a:alpha"), val="22000")
    if rot:
        pic.rotation = rot
    return pic, w, h


def arrow(s, x1, y1, x2, y2, color=NAVY, both=False, width=1.75, dash=False):
    ln = s.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x1), Inches(y1), Inches(x2), Inches(y2))
    ln.line.color.rgb = rgb(color); ln.line.width = Pt(width)
    lnx = ln.line._get_or_add_ln()
    if dash:
        etree.SubElement(lnx, qn("a:prstDash"), val="dash")
    if both:
        etree.SubElement(lnx, qn("a:headEnd"), type="triangle", w="med", len="med")
    etree.SubElement(lnx, qn("a:tailEnd"), type="triangle", w="med", len="med")
    st = ln._element.find(qn("p:style"))
    if st is not None:
        ln._element.remove(st)
    return ln


def pill(s, x, y, w, h, label, fill=BLUE, color=WHITE, size=12, bold=True, font=SANS):
    box(s, x, y, w, h, fill=fill, shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.5)
    text(s, x, y, w, h, label, size, color, bold=bold, align="c", anchor="m", font=font, inset=0)


def comp(s, x, y, w, h, title, body=None, fill=WHITE, line=STROKE, tsize=13, bsize=11.5, bar=None):
    box(s, x, y, w, h, fill=fill, line=line, shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.08)
    if bar:
        box(s, x, y + 0.08, 0.06, h - 0.16, fill=bar)
    if body:
        text(s, x + 0.1, y + 0.04, w - 0.2, h - 0.08, [f"**{title}**", body], tsize, INK, align="c", anchor="m",
             spacing=1.0, gap=1)
        # body size smaller: rebuild second paragraph size
        tb = s.shapes[-1].text_frame
        for r in tb.paragraphs[1].runs:
            r.font.size = Pt(bsize); r.font.color.rgb = rgb(TEXT)
    else:
        text(s, x + 0.1, y, w - 0.2, h, title, tsize, INK, bold=True, align="c", anchor="m", spacing=1.0)


def section_label(s, x, y, w, label, color=NAVY, size=16):
    text(s, x, y, w, 0.4, label, size, color, bold=True, inset=0)
    box(s, x + 0.02, y + 0.42, 0.6, 0.04, fill=BLUE)


def code(s, x, y, w, h, lines, title=None, accent=BLUE):
    box(s, x, y, w, h, fill="F4F7FB", line=STROKE, shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.05)
    box(s, x, y + 0.1, 0.06, h - 0.2, fill=accent)
    yy = y + 0.08
    if title:
        text(s, x + 0.2, yy, w - 0.3, 0.32, title, 13, accent, bold=True, inset=0); yy += 0.34
    text(s, x + 0.2, yy, w - 0.3, h - (yy - y) - 0.05, lines, 11.5, "1F2937", font=MONO, spacing=1.05, gap=1, inset=0)


class CanteenDeck(Deck):
    def page_no(self, s, dark=False):
        text(s, 11.35, 7.18, 1.6, 0.32, str(self.n), 14, NAVY, bold=True, align="c", anchor="m", font=SANS, inset=0)

    # ----- 1. Bia: bat doi xung, chu trai - anh app phai -----
    def cover_app(self, d):
        s = self.new()
        bg = box(s, 0, 0, W, H); gradient(bg, BLUE, SKY, 35)
        for (x, y, w, h) in [(0, 0, 2.2, 0.42), (9.6, 7.08, 3.73, 0.42), (12.98, 0.8, 0.35, 2.4), (0, 4.6, 0.42, 2.9)]:
            box(s, x, y, w, h, fill="1592D3")
        box(s, 0.42, 0.42, 12.53, 6.66, fill=WHITE, shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.02, shadow=True)
        # hoa tiet o cua giang duong (sau anh app)
        for r in range(9):
            for c in range(9):
                box(s, 8.35 + c * 0.47, 0.95 + r * 0.66, 0.12, 0.3, fill="EEF4FB", shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.5)
        # logo + ten truong (can trai)
        s.shapes.add_picture(self.logo, Inches(0.95), Inches(0.78), Inches(1.15), Inches(1.15))
        text(s, 2.25, 0.92, 6, 0.38, "TRƯỜNG ĐẠI HỌC ĐỒNG THÁP", 18, BLUE, bold=True, font=SANS, inset=0)
        text(s, 2.25, 1.28, 6, 0.36, "DONG THAP UNIVERSITY", 16, RED, bold=True, font=SANS, inset=0)
        box(s, 2.27, 1.7, 1.3, 0.035, fill=RED)
        text(s, 0.95, 2.25, 7.2, 0.4, "BÁO CÁO MÔN HỌC LẬP TRÌNH THIẾT BỊ DI ĐỘNG", 15, NAVY, bold=True, inset=0)
        text(s, 0.9, 2.62, 7.4, 0.85, "SMART CAMPUS CANTEEN", 40, INK, bold=True, anchor="m", spacing=1.0, inset=0)
        text(s, 0.95, 3.45, 7.1, 0.85, "Ứng dụng đặt món & quản lý menu căn-tin trường học",
             20, NAVY, spacing=1.05, inset=0)
        chips = ["Flutter", "ASP.NET Core 10", "SQL Server", "SQLite", "Firebase", "payOS VietQR"]
        x = 0.95
        for c in chips:
            w = 0.22 + len(c) * 0.095
            pill(s, x, 4.38, w, 0.34, c, fill=CARD, color=NAVY, size=11)
            x += w + 0.1
        box(s, 0.95, 4.98, 7.0, 0.02, fill=LINE)
        text(s, 0.95, 5.12, 3.9, 1.5, ["**Nhóm sinh viên thực hiện**", "Nguyễn Duy Tường – 0023414143",
                                     "Đỗ Nguyễn Khiêm – 0023414255", "Lớp: ĐHCNTT23A-CS"], 15, TEXT, gap=3, inset=0)
        text(s, 5.0, 5.12, 3.2, 1.0, ["**Giảng viên hướng dẫn**", "Đoàn Nhựt Trường"], 15, TEXT, gap=3, inset=0)
        # anh app xep lop
        phone(s, "21_dark_menu.png", 10.55, 0.95, 5.55, rot=6)
        phone(s, "02_menu.png", 8.55, 1.15, 5.6, rot=-4)
        return s

    # ----- 2. Dat van de & muc tieu -----
    def problem(self, d):
        s = self.new(); self.content_frame(s, d["title"])
        lx, lw, rx, rw = 0.6, 5.0, 6.55, 6.3
        text(s, lx, 1.58, lw, 0.4, "Trước khi có ứng dụng (giờ cao điểm)", 16, NAVY, bold=True, inset=0)
        text(s, rx, 1.58, rw, 0.4, "Giải pháp Smart Campus Canteen", 16, BLUE, bold=True, inset=0)
        y, rh, g = 2.05, 0.6, 0.12
        for i, (pain, sol) in enumerate(d["pairs"]):
            box(s, lx, y, lw, rh, fill="F3F4F6", line="D9DEE6", shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.12)
            box(s, lx + 0.15, y + rh / 2 - 0.15, 0.3, 0.3, fill="8A94A6", shape=MSO_SHAPE.OVAL)
            text(s, lx + 0.15, y + rh / 2 - 0.15, 0.3, 0.3, str(i + 1), 11, WHITE, bold=True, align="c", anchor="m", font=SANS, inset=0)
            text(s, lx + 0.58, y, lw - 0.7, rh, pain, 14.5, TEXT, anchor="m", spacing=1.0)
            arrow(s, lx + lw + 0.12, y + rh / 2, rx - 0.12, y + rh / 2, color=BLUE, width=2)
            box(s, rx, y, rw, rh, fill=CARD, line=STROKE, shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.12)
            box(s, rx, y + 0.1, 0.07, rh - 0.2, fill=BLUE)
            text(s, rx + 0.22, y, rw - 0.3, rh, sol, 14.5, INK, anchor="m", spacing=1.0)
            y += rh + g
        # dai 3 vai tro
        y = 5.75
        text(s, 0.6, y, 3.1, 1.15, ["**Một ứng dụng –**", "**3 vai trò** trên cùng", "một mã nguồn Flutter"], 15, NAVY, anchor="m", spacing=1.0, gap=0)
        roles = [("Sinh viên", "Đặt món, thanh toán QR, theo dõi đơn"),
                 ("Nhân viên căn-tin", "Bảng bếp Kanban, cập nhật thực đơn"),
                 ("Quản trị viên", "Quản lý tài khoản, phân quyền")]
        cw = (12.85 - 3.65 - 0.2 * 2) / 3
        for i, (t, b) in enumerate(roles):
            x = 3.65 + i * (cw + 0.2)
            box(s, x, y, cw, 1.15, fill=WHITE, line=STROKE, shadow=True)
            box(s, x, y, cw, 0.08, fill=RED if i == 0 else (BLUE if i == 1 else NAVY))
            text(s, x + 0.15, y + 0.15, cw - 0.3, 0.4, t, 16, INK, bold=True, align="c")
            text(s, x + 0.15, y + 0.55, cw - 0.3, 0.5, b, 13.5, TEXT, align="c")
        return s

    # ----- 3. Kien truc tong the -----
    def architecture(self, d):
        s = self.new(); self.content_frame(s, d["title"])
        L, R = 0.6, 12.85
        # Tang 1: Flutter client
        box(s, L, 1.55, R - L, 0.95, fill="FFF6EE", line="F3C9A6", shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.08)
        text(s, L + 0.15, 1.55, 2.2, 0.95, ["**① ỨNG DỤNG**", "**FLUTTER**", "(Android)"], 12, NAVY, anchor="m", spacing=1.0, gap=0)
        cw = (R - L - 2.45 - 0.2 * 2 - 0.15) / 3
        for i, (t, b) in enumerate([("Giao diện Material 3", "3 vai trò · Sáng/Tối · Responsive"),
                                    ("Provider (ChangeNotifier)", "Auth · Menu · Cart · Orders"),
                                    ("Lưu trữ trên máy", "SQLite · shared_preferences")]):
            comp(s, L + 2.45 + i * (cw + 0.2), 1.66, cw, 0.73, t, b, tsize=13, bsize=11.5)
        # mui ten tang 1 -> 2
        arrow(s, 1.9, 2.5, 1.9, 2.95, both=True)
        text(s, 1.98, 2.52, 1.6, 0.4, "ID Token", 11, MUTED, italic=True, anchor="m", inset=0)
        arrow(s, 4.3, 2.5, 4.3, 2.95, both=True)
        text(s, 4.38, 2.52, 1.6, 0.4, "WebSocket", 11, MUTED, italic=True, anchor="m", inset=0)
        arrow(s, 10.2, 2.5, 10.2, 2.95, both=True)
        text(s, 10.28, 2.52, 2.5, 0.4, "HTTPS/JSON · Bearer JWT", 11, MUTED, italic=True, anchor="m", inset=0)
        # Tang 2 (trai): dich vu dam may
        mx, mw = L, 5.25
        box(s, mx, 2.95, mw, 2.0, fill="EEF5FC", line="BBD3EA", shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.05)
        text(s, mx + 0.15, 2.98, mw - 0.3, 0.35, "② DỊCH VỤ ĐÁM MÂY & BÊN THỨ BA", 12.5, NAVY, bold=True, inset=0)
        rows = [("Firebase Authentication", "Đăng nhập, cấp ID token"),
                ("Firebase Realtime Database", "Đẩy trạng thái đơn tức thì"),
                ("payOS – VietQR", "Tạo mã QR, báo đã nhận tiền")]
        for i, (t, b) in enumerate(rows):
            yy = 3.35 + i * 0.52
            box(s, mx + 0.15, yy, mw - 0.3, 0.44, fill=WHITE, line=STROKE, shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.15)
            text(s, mx + 0.27, yy, mw - 0.5, 0.44, f"**{t}** – {b}", 12.5, TEXT, anchor="m", inset=0)
        # Tang 3 (phai): backend
        bx, bw = 7.6, R - 7.6
        box(s, bx, 2.95, bw, 2.0, fill="F2F0FA", line="CFC8E8", shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.05)
        text(s, bx + 0.15, 2.98, bw - 0.3, 0.35, "③ BACKEND ASP.NET CORE 10 WEB API", 12.5, NAVY, bold=True, inset=0)
        rows = [("REST Controllers", "JWT · ProblemDetails"),
                ("Nghiệp vụ", "Idempotency-Key · RowVersion 409"),
                ("Tích hợp", "EF Core 10 · Firebase · payOS")]
        for i, (t, b) in enumerate(rows):
            yy = 3.35 + i * 0.52
            box(s, bx + 0.15, yy, bw - 0.3, 0.44, fill=WHITE, line=STROKE, shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.15)
            text(s, bx + 0.27, yy, bw - 0.5, 0.44, f"**{t}** – {b}", 12.5, TEXT, anchor="m", inset=0)
        # mui ten ngang giua 2 va 3
        arrow(s, bx - 0.05, 3.9, mx + mw + 0.05, 3.9)
        text(s, mx + mw + 0.05, 3.55, bx - mx - mw - 0.1, 0.32, "Chỉ backend ghi", 11, MUTED, italic=True, align="c", inset=0)
        arrow(s, mx + mw + 0.05, 4.42, bx - 0.05, 4.42)
        text(s, mx + mw + 0.05, 4.47, bx - mx - mw - 0.1, 0.32, "Webhook / hỏi lại", 11, MUTED, italic=True, align="c", inset=0)
        # Tang 4: du lieu da tang
        arrow(s, 10.95, 4.95, 10.95, 5.3, both=True)
        text(s, 0.6, 5.0, 6, 0.3, "④ DỮ LIỆU ĐA TẦNG – mỗi tầng một vai trò", 12.5, NAVY, bold=True, inset=0)
        cards = [("Firebase RTDB", "Cây JSON phẳng, client chỉ đọc (\".write\": false); bản sao đơn đang xử lý và thông báo"),
                 ("SQLite · canteen.db", "6 bảng trên máy: giỏ hàng theo userId, hóa đơn ngoại tuyến, lịch sử tìm kiếm"),
                 ("SQL Server", "14 bảng quan hệ – nguồn dữ liệu gốc, giao dịch ACID, khóa lạc quan RowVersion")]
        cw = (R - L - 0.25 * 2) / 3
        for i, (t, b) in enumerate(cards):
            x = L + i * (cw + 0.25)
            box(s, x, 5.35, cw, 1.65, fill=CARD, line=STROKE, shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.06)
            box(s, x, 5.47, 0.08, 1.41, fill=[SKY, BLUE, NAVY][i])
            text(s, x + 0.25, 5.43, cw - 0.4, 0.4, t, 15.5, NAVY, bold=True)
            text(s, x + 0.25, 5.85, cw - 0.4, 1.1, b, 14.5, TEXT, spacing=1.1)
        return s

    # ----- 4. Material 3 & responsive -----
    def responsive(self, d):
        s = self.new(); self.content_frame(s, d["title"])
        phone(s, "02_menu.png", 0.75, 1.62, 4.85)
        phone(s, "21_dark_menu.png", 3.3, 1.62, 4.85)
        pill(s, 1.17, 6.6, 1.35, 0.36, "Dọc · Sáng", fill=CARD, color=NAVY, size=11.5)
        pill(s, 3.72, 6.6, 1.35, 0.36, "Dọc · Tối", fill=NAVY, size=11.5)
        # landscape
        rx = 6.0
        _, lw, lh = phone(s, "24_dark_menu_landscape.png", rx, 1.62, None, w=12.85 - rx)
        text(s, rx, 1.62 + lh + 0.05, 12.85 - rx, 0.32, "Xoay ngang / tablet ≥ 600 dp: NavigationBar → NavigationRail, lưới nhiều cột",
             12, MUTED, italic=True, align="c", inset=0)
        y = 1.62 + lh + 0.45
        items = [("LayoutBuilder", "Đổi Rail/Bar, Kanban 3 cột theo bề rộng"),
                 ("MediaQuery", "Giới hạn cỡ chữ hệ thống ≤ 130%"),
                 ("OrientationBuilder", "Tách bố cục 2 cột khi xoay ngang"),
                 ("FittedBox", "Co giãn giá tiền, mã nhận món không tràn")]
        cw = (12.85 - rx - 0.15 * 3) / 4; ch = 1.25
        for i, (t, b) in enumerate(items):
            x = rx + i * (cw + 0.15)
            box(s, x, y, cw, ch, fill=CARD, line=STROKE, shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.08)
            box(s, x, y, cw, 0.07, fill=BLUE)
            text(s, x + 0.04, y + 0.12, cw - 0.08, 0.35, t, 12.5 if len(t) > 14 else 13.5, NAVY, bold=True, align="c", inset=0)
            text(s, x + 0.1, y + 0.48, cw - 0.2, ch - 0.5, b, 11.5, TEXT, align="c", spacing=1.0, inset=0)
        y += ch + 0.15
        box(s, rx, y, 12.85 - rx, 6.98 - y, fill=WHITE, line=STROKE, shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.1)
        box(s, rx, y + 0.08, 0.07, 6.98 - y - 0.16, fill=RED)
        text(s, rx + 0.2, y, 12.85 - rx - 0.3, 6.98 - y,
             "**Sáng/Tối:** ThemeExtension<AppColors> + M3 ColorScheme, lưu bằng shared_preferences",
             13, TEXT, anchor="m", spacing=1.0)
        return s

    # ----- 5. SQLite offline-first -----
    def sqlite(self, d):
        s = self.new(); self.content_frame(s, d["title"])
        L, Rw = 0.6, 7.35
        box(s, L, 1.58, Rw, 0.72, fill=CARD, line=STROKE, shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.12)
        text(s, L + 0.2, 1.58, Rw - 0.3, 0.72,
             ["**sqflite + path_provider** → canteen.db (6 bảng) · PRAGMA foreign_keys = ON",
              "ON DELETE CASCADE · 3 DAO: CartDao, OrderDao, SearchHistoryDao – đủ CRUD"], 13, TEXT, anchor="m", spacing=1.0, gap=2)

        def lane(y, title, steps, accent):
            section_label(s, L, y, Rw, title, size=15)
            n = len(steps); g = 0.3; bw = (Rw - g * (n - 1)) / n; by = y + 0.6; bh = 1.45
            for i, (t, b) in enumerate(steps):
                x = L + i * (bw + g)
                last = i == n - 1
                box(s, x, by, bw, bh, fill=CARD if not last else "E3F0FA", line=STROKE if not last else BLUE,
                    shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.08, lw=1.25 if last else 0.75)
                text(s, x + 0.08, by + 0.08, bw - 0.16, 0.5, t, 13, INK if not last else accent, bold=True, align="c", anchor="m", spacing=1.0)
                text(s, x + 0.1, by + 0.6, bw - 0.2, bh - 0.65, b, 11.5, TEXT, align="c", spacing=1.0)
                if not last:
                    arrow(s, x + bw + 0.03, by + bh / 2, x + bw + g - 0.03, by + bh / 2, color=BLUE, width=2)

        lane(2.5, "Luồng 1 – Giỏ hàng theo userId (CartDao)",
             [("Thêm món", "Món + tùy chọn + ghi chú, gắn userId"),
              ("Tính options_key", "Khóa chuẩn hóa từ các tùy chọn đã chọn"),
              ("db.transaction()", "Tìm dòng trùng food + options_key"),
              ("Gộp số lượng", "Trùng → cộng dồn, mới → insert (nguyên tử)")], BLUE)
        lane(4.75, "Luồng 2 – Hóa đơn xem ngoại tuyến (OrderDao)",
             [("Đặt đơn thành công", "API trả hóa đơn đã chốt giá"),
              ("Ghi 3 bảng", "orders, order_items, order_item_options"),
              ("Cập nhật trạng thái", "Theo tín hiệu Firebase RTDB"),
              ("Mất mạng vẫn xem", "Lịch sử hóa đơn + mã nhận món")], BLUE)
        phone(s, "04_cart.png", 8.2, 1.6, 5.35)
        phone(s, "06_orders.png", 10.6, 1.6, 5.35)
        return s

    # ----- 6. Firebase -----
    def firebase(self, d):
        s = self.new(); self.content_frame(s, d["title"])
        _, pw, _ = phone(s, "07_order_tracking.png", 0.6, 1.6, 5.35)
        phone(s, "10_staff_board.png", 12.85 - pw, 1.6, 5.35)
        mx = 0.6 + pw + 0.3; mw = 12.85 - pw - 0.3 - mx
        text(s, mx, 1.55, mw, 0.35, "Realtime: Bếp → Backend → RTDB (≈ 0,2–0,3 giây) → Sinh viên", 14.5, NAVY, bold=True, align="c", inset=0)
        nodes = [("Sinh viên", "StreamBuilder vẽ lại tiến độ đơn"),
                 ("Firebase RTDB", "/orders/{id} – cây JSON phẳng, client \".write\": false"),
                 ("Backend", "PATCH /status → lưu SQL Server → ghi RTDB")]
        g = 0.42; bw = (mw - g * 2) / 3; by, bh = 2.0, 1.25
        for i, (t, b) in enumerate(nodes):
            x = mx + i * (bw + g)
            box(s, x, by, bw, bh, fill=CARD if i != 1 else "E3F0FA", line=STROKE if i != 1 else BLUE,
                shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.08)
            text(s, x + 0.08, by + 0.08, bw - 0.16, 0.35, t, 14, INK if i != 1 else BLUE, bold=True, align="c", inset=0)
            text(s, x + 0.1, by + 0.45, bw - 0.2, bh - 0.5, b, 11.5, TEXT, align="c", spacing=1.0)
            if i < 2:
                arrow(s, x + bw + g - 0.04, by + bh / 2, x + bw + 0.04, by + bh / 2, color=BLUE, width=2)
        # AuthGate
        y = 3.45
        box(s, mx, y, mw, 1.05, fill=WHITE, line=STROKE, shadow=True)
        box(s, mx, y + 0.1, 0.07, 0.85, fill=BLUE)
        text(s, mx + 0.22, y + 0.06, mw - 0.3, 0.4, "**AuthGate** nghe authStateChanges() + vai trò từ máy chủ → chọn giao diện", 13.5, INK, inset=0)
        pw3 = (mw - 0.44 - 0.2 * 2) / 3
        for i, r in enumerate(["Sinh viên", "Nhân viên", "Quản trị viên"]):
            pill(s, mx + 0.22 + i * (pw3 + 0.2), y + 0.55, pw3, 0.36, r, fill=[RED, BLUE, NAVY][i], size=11.5)
        # Bai hoc ky thuat
        y = 4.68
        text(s, mx, y, mw, 0.35, "Bài học kỹ thuật: hủy stream ngay khi rời màn hình", 14, NAVY, bold=True, inset=0)
        cw = (mw - 0.2) / 2
        code(s, mx, y + 0.38, cw, 1.25, ["await for (final e in stream) {", "  yield toOrderLive(e);", "}"],
             title="Trước: await for", accent="8A94A6")
        code(s, mx + cw + 0.2, y + 0.38, cw, 1.25, ["yield* ref.onValue", "    .map(toOrderLive);"],
             title="Sau: yield*", accent=BLUE)
        text(s, mx, y + 1.7, mw, 0.6,
             "await for treo listener tới lần yield kế tiếp → lỗi permission-denied khi đăng xuất. yield* truyền lệnh hủy thẳng xuống Firebase.",
             12, TEXT, italic=True, spacing=1.0, inset=0)
        return s

    # ----- 7. REST API: luoi 2x2 bai toan - giai phap -----
    def rest(self, d):
        s = self.new(); self.content_frame(s, d["title"])
        items = d["items"]; gx, gy = 0.3, 0.25
        cw = (12.85 - 0.6 - gx) / 2; ch = (7.0 - 1.6 - gy) / 2
        for i, it in enumerate(items):
            x = 0.6 + (i % 2) * (cw + gx); y = 1.6 + (i // 2) * (ch + gy)
            box(s, x, y, cw, ch, fill=WHITE, line=STROKE, shadow=True)
            box(s, x, y, 0.09, ch, fill=BLUE)
            box(s, x + 0.3, y + 0.2, 0.5, 0.5, fill=BLUE if i else RED, shape=MSO_SHAPE.OVAL)
            text(s, x + 0.3, y + 0.2, 0.5, 0.5, str(i + 1), 15, WHITE, bold=True, align="c", anchor="m", font=SANS, inset=0)
            text(s, x + 0.95, y + 0.15, cw - 1.1, 0.6, it["title"], 17, NAVY, bold=True, anchor="m")
            text(s, x + 0.35, y + 0.85, cw - 0.55, 0.75, f"**Bài toán:** {it['problem']}", 15, MUTED, spacing=1.05)
            text(s, x + 0.35, y + 1.55, cw - 0.55, ch - 1.6, f"**Giải pháp:** {it['solution']}", 16, TEXT, spacing=1.05)
        return s

    # ----- 8. Hanh trinh sinh vien: 4 buoc + 4 anh -----
    def journey(self, d):
        s = self.new(); self.content_frame(s, d["title"])
        n = len(d["items"]); g = 0.35; cw = (12.85 - 0.6 - g * (n - 1)) / n
        for i, it in enumerate(d["items"]):
            x = 0.6 + i * (cw + g)
            box(s, x + 0.05, 1.62, 0.44, 0.44, fill=RED if i == 0 else BLUE, shape=MSO_SHAPE.OVAL)
            text(s, x + 0.05, 1.62, 0.44, 0.44, str(i + 1), 14, WHITE, bold=True, align="c", anchor="m", font=SANS, inset=0)
            text(s, x + 0.6, 1.58, cw - 0.6, 0.52, it["title"], 16, INK, bold=True, anchor="m", inset=0)
            _, pw, ph = phone(s, it["image"], 0, 0, 3.95)
            pic = s.shapes[-1]; pic.left = Inches(x + (cw - pw) / 2); pic.top = Inches(2.2)
            text(s, x, 6.25, cw, 0.78, it["body"], 12, TEXT, align="c", spacing=1.0, inset=0)
            if i < n - 1:
                arrow(s, x + cw - 0.05, 4.15, x + cw + g + 0.05, 4.15, color=BLUE, width=2.5)
        return s

    # ----- 9. Bep & quan tri -----
    def staff_admin(self, d):
        s = self.new(); self.content_frame(s, d["title"])
        halves = [(0.6, "Vận hành bếp – Nhân viên căn-tin", d["left"]), (6.85, "Thống kê & Quản trị người dùng", d["right"])]
        hw = 6.0
        box(s, 6.72, 1.75, 0.02, 5.2, fill=LINE)
        for hx, title, shots in halves:
            section_label(s, hx, 1.55, hw, title, size=16)
            g = 0.25; cw = (hw - g) / 2
            for j, (img, cap) in enumerate(shots):
                x = hx + j * (cw + g)
                _, pw, _ = phone(s, img, 0, 0, 4.15)
                pic = s.shapes[-1]; pic.left = Inches(x + (cw - pw) / 2); pic.top = Inches(2.15)
                text(s, x, 6.38, cw, 0.65, cap, 12, TEXT, align="c", spacing=1.0, inset=0)
        return s

    # ----- 10. Kiem thu & hieu nang -----
    def quality(self, d):
        s = self.new(); self.content_frame(s, d["title"])
        kw = 3.9
        for i, (v, l, sub) in enumerate(d["kpis"]):
            y = 1.62 + i * 2.78
            box(s, 0.6, y, kw, 2.6, fill=CARD, shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.06)
            box(s, 0.6 + kw / 2 - 0.5, y, 1.0, 0.07, fill=RED if i == 0 else BLUE)
            text(s, 0.7, y + 0.25, kw - 0.2, 1.0, v, 48, BLUE, bold=True, align="c", anchor="m", spacing=0.9)
            text(s, 0.75, y + 1.3, kw - 0.3, 0.4, l, 16, INK, bold=True, align="c")
            text(s, 0.75, y + 1.75, kw - 0.3, 0.75, sub, 13, TEXT, align="c", spacing=1.0)
        # bang hieu nang
        x = 0.6 + kw + 0.35; w = 12.85 - x
        rows = [d["header"]] + d["rows"]
        rh = 0.5
        shp = s.shapes.add_table(len(rows), 3, Inches(x), Inches(1.62), Inches(w), Inches(rh * len(rows)))
        tbl = shp.table
        sid = tbl._tbl.tblPr.find(qn("a:tableStyleId"))
        if sid is not None:
            sid.text = "{5940675A-B579-460E-94D1-54222C63F5DA}"
        for j, cwid in enumerate([2.5, 1.1, w - 3.6]):
            tbl.columns[j].width = Inches(cwid)
        from dthu_deck import add_runs
        from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
        for i, row in enumerate(rows):
            tbl.rows[i].height = Inches(rh)
            for j, val in enumerate(row):
                c = tbl.cell(i, j); c.fill.solid()
                c.fill.fore_color.rgb = rgb(BLUE if i == 0 else ("F3F6FB" if i % 2 else "E4ECF6"))
                c.margin_left = c.margin_right = Inches(0.1); c.margin_top = c.margin_bottom = Inches(0.03)
                c.vertical_anchor = MSO_ANCHOR.MIDDLE
                p = c.text_frame.paragraphs[0]; p.text = ""
                p.alignment = PP_ALIGN.LEFT if (j == 0 and i) else PP_ALIGN.CENTER
                add_runs(p, val, 14 if i == 0 else 13.5, WHITE if i == 0 else (BLUE if j == 2 else TEXT),
                         bold=(i == 0 or j == 2))
        ny = 1.62 + rh * len(rows) + 0.25
        box(s, x, ny, w, 6.98 - ny, fill=WHITE, line=STROKE, shadow=True)
        box(s, x, ny + 0.1, 0.07, 6.98 - ny - 0.2, fill=BLUE)
        text(s, x + 0.22, ny + 0.05, w - 0.35, 6.98 - ny - 0.1, d["notes_box"], 15, TEXT, anchor="m", spacing=1.05,
             bullet="➢", gap=8)
        return s

    # ----- 11. Kich ban demo: timeline -----
    def demo(self, d):
        s = self.new(); self.content_frame(s, d["title"])
        if d.get("lead"):
            text(s, 0.6, 1.58, 12.2, 0.45, d["lead"], 16, NAVY, italic=True, inset=0)
        n = len(d["items"]); g = 0.3; cw = (12.85 - 0.6 - g * (n - 1)) / n
        ly = 2.55
        box(s, 0.6 + cw / 2, ly - 0.02, (cw + g) * (n - 1), 0.05, fill=STROKE)
        for i, it in enumerate(d["items"]):
            x = 0.6 + i * (cw + g); cx = x + cw / 2
            box(s, cx - 0.36, ly - 0.36, 0.72, 0.72, fill=RED if i == 0 else BLUE, shape=MSO_SHAPE.OVAL, line=WHITE, lw=2.5)
            text(s, cx - 0.36, ly - 0.36, 0.72, 0.72, str(i + 1), 20, WHITE, bold=True, align="c", anchor="m", font=SANS, inset=0)
            y = 3.15
            box(s, x, y, cw, 2.75, fill=WHITE, line=STROKE, shadow=True)
            box(s, x, y, cw, 0.08, fill=NAVY if i % 2 else BLUE)
            text(s, x + 0.15, y + 0.18, cw - 0.3, 0.45, it["title"], 16.5, INK, bold=True, align="c")
            pill(s, x + cw / 2 - 1.05, y + 0.7, 2.1, 0.32, it["device"], fill=CARD, color=NAVY, size=10.5)
            text(s, x + 0.2, y + 1.15, cw - 0.4, 1.0, it["body"], 13, TEXT, align="c", spacing=1.05)
            text(s, x + 0.2, y + 2.1, cw - 0.4, 0.55, it["check"], 12, BLUE, bold=True, italic=True, align="c", spacing=1.0)
        box(s, 0.6, 6.15, 12.25, 0.82, fill=CARD, shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.12)
        text(s, 0.85, 6.15, 11.8, 0.82, d["setup"], 13.5, TEXT, anchor="m", spacing=1.0)
        return s

    # ----- 12. Ket luan + cam on -----
    def closing(self, d):
        s = self.new(); self.content_frame(s, d["title"])
        cols = [("Kết quả đạt được", d["done"], BLUE), ("Hạn chế & hướng phát triển", d["next"], NAVY)]
        cw = (12.85 - 0.6 - 0.3) / 2
        for i, (h, items, col) in enumerate(cols):
            x = 0.6 + i * (cw + 0.3)
            box(s, x, 1.6, cw, 3.75, fill=WHITE, line=STROKE, shadow=True)
            box(s, x, 1.6, cw, 0.08, fill=col)
            text(s, x + 0.25, 1.75, cw - 0.4, 0.42, h, 17, col, bold=True)
            text(s, x + 0.25, 2.25, cw - 0.45, 3.05, items, 15, TEXT, bullet="➢", gap=7, spacing=1.05)
        band = box(s, 0.6, 5.55, 12.25, 1.45, shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.08)
        gradient(band, NAVY, BLUE, 0)
        box(s, 0.95, 5.95, 0.07, 0.65, fill=RED)
        text(s, 1.2, 5.6, 11.4, 0.75, "Xin chân thành cảm ơn quý Thầy, Cô và các bạn đã lắng nghe!", 26, WHITE, bold=True, anchor="m")
        text(s, 1.2, 6.33, 11.4, 0.5, "Demo trực tiếp  ·  Hỏi đáp & góp ý – nhóm sẵn sàng lắng nghe", 16, "DCEBF7", italic=True, anchor="m")
        return s


SPEC = {"footer": "www.dthu.edu.vn", "page_numbers": True, "slides": [
    {"type": "cover_app",
     "notes": "Chào thầy cô. Nhóm gồm Nguyễn Duy Tường và Đỗ Nguyễn Khiêm, GVHD thầy Đoàn Nhựt Trường. Đề tài: Smart Campus Canteen – ứng dụng đặt món và quản lý menu căn-tin."},
    {"type": "problem", "title": "Đặt vấn đề & mục tiêu đề tài",
     "pairs": [
         ("Ùn tắc trước quầy chỉ để xem thực đơn", "Thực đơn số: lọc danh mục, tìm kiếm không dấu, xem suất còn lại"),
         ("Gọi món bằng lời dễ nhầm topping, khẩu vị", "Chọn món thêm & ghi chú trên app; báo giá máy chủ khớp hóa đơn"),
         ("Chậm đối soát tiền mặt / ảnh chuyển khoản", "VietQR payOS – máy chủ tự xác nhận khi tiền về"),
         ("Bếp khó điều phối đơn giờ cao điểm", "Bảng Kanban 3 cột cho bếp, chuyển trạng thái một chạm"),
         ("Sinh viên phải đứng chờ quanh quầy", "Theo dõi đơn realtime, chọn giờ nhận, mã nhận món")],
     "notes": "5 điểm nghẽn giờ cao điểm và giải pháp tương ứng; một ứng dụng phục vụ cả 3 vai trò."},
    {"type": "architecture", "title": "Kiến trúc tổng thể & dữ liệu đa tầng",
     "notes": "Flutter client gọi REST tới ASP.NET Core 10, nhận realtime qua Firebase RTDB. Backend là nơi duy nhất ghi RTDB (REST + service account). Ba tầng dữ liệu: SQL Server (ACID), SQLite (offline), RTDB (realtime)."},
    {"type": "responsive", "title": "Trụ cột 1 – Material 3 & Responsive",
     "notes": "Đủ 4 widget responsive: LayoutBuilder, MediaQuery, OrientationBuilder, FittedBox; chủ đề Sáng/Tối qua ThemeExtension<AppColors>."},
    {"type": "sqlite", "title": "Trụ cột 2 – SQLite & Offline-First",
     "notes": "canteen.db 6 bảng, khóa ngoại bật, xóa dây chuyền. Gộp món trùng options_key trong transaction. Hóa đơn và mã nhận món xem được khi mất mạng."},
    {"type": "firebase", "title": "Trụ cột 3 – Firebase Auth & Realtime",
     "notes": "AuthGate phân luồng vai trò. Client chỉ đọc RTDB, Backend ghi bằng service account. 0,2–0,3 giây là thời gian từ lúc đổi trạng thái tới khi có trên Firebase. Bài học yield* thay await for."},
    {"type": "rest", "title": "Trụ cột 4 – REST API & an toàn giao dịch",
     "items": [
         {"title": "ApiClient tập trung", "problem": "Mỗi màn hình tự gọi HTTP, lặp code token, timeout.",
          "solution": "Bọc gói http đủ GET/POST/PUT/PATCH/DELETE, tự gắn Authorization: Bearer JWT, timeout thống nhất."},
         {"title": "FutureBuilder → AsyncValueView<T>", "problem": "Trạng thái chờ / lỗi / rỗng viết lặp lại khắp nơi.",
          "solution": "AsyncValueView<T> bọc FutureBuilder: hiển thị đồng nhất loading, lỗi kèm nút thử lại và dữ liệu."},
         {"title": "RFC 9457 ProblemDetails → ApiException", "problem": "Lỗi máy chủ không đồng nhất, khó báo người dùng.",
          "solution": "Backend trả ProblemDetails chuẩn; client đọc thành ApiException, xử lý theo mã lỗi code và báo người dùng rõ ràng."},
         {"title": "Chống đặt trùng & xung đột", "problem": "Mạng chập chờn gửi lặp đơn; nhiều người tranh suất cuối hoặc cùng sửa.",
          "solution": "Idempotency-Key trả đúng đơn cũ; khóa sp_getapplock khi tạo đơn để không bán quá suất; RowVersion → HTTP 409."}],
     "notes": "Bốn bài toán – giải pháp của tầng mạng bất đồng bộ."},
    {"type": "journey", "title": "Trải nghiệm Sinh viên: đặt món & VietQR",
     "items": [
         {"title": "Chọn món", "image": "02_menu.png", "body": "Thực đơn số, lọc danh mục, tìm kiếm không dấu"},
         {"title": "Tùy chọn & giỏ hàng", "image": "03_food_detail.png", "body": "Món thêm, ghi chú – lưu giỏ SQLite theo userId"},
         {"title": "Thanh toán VietQR", "image": "05_checkout.png", "body": "Chọn giờ nhận, mã giảm giá; QR payOS hạn 15 phút, tự xác nhận khi tiền về"},
         {"title": "Theo dõi & nhận món", "image": "07_order_tracking.png", "body": "Trạng thái realtime, mã nhận món tại quầy"}],
     "notes": "Hành trình 4 bước của sinh viên từ chọn món tới nhận món."},
    {"type": "staff_admin", "title": "Phân hệ Nhân viên bếp & Quản trị viên",
     "left": [("10_staff_board.png", "Kanban 3 cột: Đã nhận → Đang nấu → Mời nhận, một chạm"),
              ("13_staff_food_form.png", "Sửa món, giá, giới hạn suất/ngày, tạm ngưng bán")],
     "right": [("15_stats_charts.png", "Nhân viên & Admin: doanh thu theo giờ, danh mục (fl_chart)"),
               ("16_admin_users.png", "Chỉ Admin: tra cứu tài khoản, đổi vai trò, khóa/mở khóa")],
     "notes": "Nhân viên vận hành bếp, thực đơn và xem thống kê; Admin có toàn bộ chức năng đó, thêm quản trị người dùng."},
    {"type": "quality", "title": "Kiểm thử tự động & đóng gói",
     "kpis": [("188/188", "Test Flutter – 100% pass", "Gồm responsive_sweep_test.dart · flutter analyze 0 cảnh báo"),
              ("216/216", "Test xUnit Backend – 100% pass", "Chạy trên SQL Server thật qua WebApplicationFactory")],
     "header": ["Nhóm kiểm thử", "Số test", "Nội dung chính"],
     "rows": [["Flutter – Dữ liệu", "25", "CRUD SQLite, ApiClient, lỗi, timeout"],
              ["Flutter – Nền tảng", "29", "Model, giờ VN, Idempotency-Key"],
              ["Flutter – Provider", "37", "Đăng nhập, giỏ hàng, đơn offline"],
              ["Flutter – Giao diện", "97", "Luồng 3 vai trò, tràn bố cục"],
              ["Backend – xUnit", "216", "Phân quyền, đặt món, thanh toán"]],
     "notes_box": ["**10 đơn song song**, món còn 5 suất → đúng 5 đơn được tạo",
                   "Quét responsive **5 cấu hình**: 320×640 (chữ 130%) → 1600×1000 dp",
                   "--split-per-abi: APK giảm từ ~62 MB (universal) còn ~22 MB"],
     "notes": "Test Flutter dùng bản giả cho Firebase và backend; test backend chạy API thật trong bộ nhớ với SQL Server thật."},
    {"type": "demo", "title": "Kịch bản demo trực tiếp",
     "lead": "Hai thiết bị đặt cạnh nhau: máy Sinh viên và máy Bếp – thao tác trực tiếp trong khoảng 5 phút",
     "items": [
         {"title": "Đặt món & VietQR", "device": "Máy Sinh viên", "body": "Chọn Cơm gà xối mỡ, thêm topping, thanh toán chuyển khoản QR payOS",
          "check": "Máy chủ hỏi payOS mỗi 10 giây → Đã thanh toán"},
         {"title": "Bếp đổi trạng thái", "device": "Máy Bếp (Kanban)", "body": "Đơn mới hiện trên bảng; chạm Bắt đầu nấu → Mời nhận món",
          "check": "PATCH /status + RowVersion"},
         {"title": "Cập nhật realtime", "device": "Hai máy cạnh nhau", "body": "Màn theo dõi của sinh viên nhảy trạng thái ngay, có thông báo",
          "check": "StreamBuilder + Firebase RTDB"},
         {"title": "Tắt mạng", "device": "Máy Sinh viên", "body": "Bật chế độ máy bay, mở lại lịch sử hóa đơn và mã nhận món",
          "check": "Đọc từ SQLite canteen.db"}],
     "setup": "**Chuẩn bị:** Backend ASP.NET Core + SQL Server chạy trong LAN · dữ liệu mẫu được reset trước buổi demo · tài khoản Sinh viên và Nhân viên đăng nhập sẵn",
     "notes": "Dùng slide này làm điểm tựa khi demo; quay lại slide 12 để kết luận và hỏi đáp."},
    {"type": "closing", "title": "Kết luận & hướng phát triển",
     "done": ["Đáp ứng đủ **4 trụ cột** học phần: Responsive, SQLite, Firebase, REST",
              "Một mã nguồn Flutter phục vụ **3 vai trò** qua AuthGate",
              "VietQR payOS, bếp Kanban realtime, thống kê fl_chart",
              "**404/404** test tự động đạt (188 Flutter + 216 xUnit)",
              "Hóa đơn xem được khi mất mạng; APK ≈ 22 MB (arm64)"],
     "next": ["**Hạn chế:** chưa có thông báo khi tắt app; máy chủ còn chạy trong LAN",
              "**Hạn chế:** chưa kiểm thử trên iOS và tablet vật lý",
              "**FCM** – thông báo đẩy kể cả khi đã đóng ứng dụng",
              "**Docker + cloud HTTPS** (Azure/AWS) nhận Webhook 24/7",
              "Bản **iOS**, ký phát hành; mô hình **đa căn-tin**"],
     "notes": "Tóm tắt kết quả, hạn chế và hướng phát triển. Cảm ơn thầy cô, mời đặt câu hỏi."},
]}


if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "BaoCao_SmartCampusCanteen.pptx"
    CanteenDeck(SPEC, find_logo(None)).build(out)
