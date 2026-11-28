"""Quiet Cut / Carbon design tokens, SVG brand assets, icons, and Windows titlebar integration for shüsh."""

from __future__ import annotations

import ctypes
from pathlib import Path
import sys

from PySide6.QtCore import QByteArray, Qt
from PySide6.QtGui import QColor, QFontDatabase, QIcon, QImage, QPainter, QPixmap
from PySide6.QtSvg import QSvgRenderer

LIGHT = {
    "canvas": "#E6EAE2",
    "bg": "#F5F7F2",
    "surface": "#FFFFFF",
    "ink": "#182B24",
    "muted": "#5E6D63",
    "line": "#DCE3DA",
    "soft": "#E9EEE5",
    "hover": "#E3EADF",
    "accent": "#B7E35D",
    "on": "#182B24",
    "green": "#356C40",
    "danger": "#A74440",
    "hero": "#182B24",
    "hero_line": "#435348",
    "hero_ink": "#F0F5EC",
    "hero_muted": "#BDCBBD",
    "hero_pill": "#304339",
    "hero_pill_ink": "#D0DED0",
    "power_ring": "#6B8072",
    "power_inner": "#2D4135",
    "power_ink": "#C7D8C7",
    "bar_track": "#3C5043",
    "control": "#F5F7F2",
    "selected": "#E9EEE5",
    "selected_ink": "#356C40",
    "track": "#DCE3DA",
    "switch_thumb": "#FFFFFF",
}

DARK = {
    "canvas": "#101110",
    "bg": "#171918",
    "surface": "#202321",
    "ink": "#F1F3EE",
    "muted": "#A5ADA6",
    "line": "#383D39",
    "soft": "#292D2A",
    "hover": "#303632",
    "accent": "#B7E35D",
    "on": "#182B24",
    "green": "#B7E35D",
    "danger": "#FFA7A0",
    "hero": "#1B2720",
    "hero_line": "#3B4C3D",
    "hero_ink": "#F3F5EF",
    "hero_muted": "#B5C2B2",
    "hero_pill": "#323B32",
    "hero_pill_ink": "#C1C8BD",
    "power_ring": "#56664F",
    "power_inner": "#303B31",
    "power_ink": "#D4DDD0",
    "bar_track": "#39463A",
    "control": "#191C1A",
    "selected": "#354232",
    "selected_ink": "#C6ED87",
    "track": "#464D47",
    "switch_thumb": "#C4CBC3",
}


def tokens(dark: bool) -> dict:
    return DARK if dark else LIGHT


def load_app_font() -> str:
    """Load bundled Inter font, falling back to Segoe UI."""
    base = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent.parent))
    for candidate in (
        Path(__file__).resolve().parent / "assets" / "fonts" / "Inter.ttf",
        base / "voxlock" / "assets" / "fonts" / "Inter.ttf",
        base / "assets" / "fonts" / "Inter.ttf",
    ):
        if candidate.is_file():
            font_id = QFontDatabase.addApplicationFont(str(candidate))
            families = QFontDatabase.applicationFontFamilies(font_id)
            if families:
                return families[0]
    return "Segoe UI"


def apply_windows_titlebar(widget, dark: bool) -> None:
    """Match native Windows title bar colour to Light (#F5F7F2) or Carbon (#141614)."""
    if sys.platform != "win32":
        return
    try:
        hwnd = int(widget.winId())
        dwmapi = ctypes.windll.dwmapi
        use_dark = ctypes.c_int(1 if dark else 0)
        dwmapi.DwmSetWindowAttribute(hwnd, 20, ctypes.byref(use_dark), ctypes.sizeof(use_dark))
        c = QColor("#141614" if dark else "#F5F7F2")
        colorref = ctypes.c_uint32((c.blue() << 16) | (c.green() << 8) | c.red())
        dwmapi.DwmSetWindowAttribute(hwnd, 35, ctypes.byref(colorref), ctypes.sizeof(colorref))
    except Exception:
        pass


# Exact brand SVG assets from shush-quiet-cut-carbon.html
MARK_SVG = (
    '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100">'
    '<g fill="{color}">'
    '<path d="M13 30Q13 24 19 24H45L67 50 45 76H19Q13 76 13 70V61H40L49 50 40 39H13Z"/>'
    '<path d="M87 24H69L79 36 91 50 79 64 69 76H87Q93 76 93 70V30Q93 24 87 24Z"/>'
    '</g></svg>'
)

LOGO_SVG = (
    '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 368.8 100">'
    '<g fill="{color}">'
    '<g transform="translate(0 5) scale(.90)">'
    '<path d="M13 30Q13 24 19 24H45L67 50 45 76H19Q13 76 13 70V61H40L49 50 40 39H13Z"/>'
    '<path d="M87 24H69L79 36 91 50 79 64 69 76H87Q93 76 93 70V30Q93 24 87 24Z"/>'
    '</g>'
    '<g transform="translate(106 1)"><g transform="translate(5 82) scale(0.04638671875 -0.04638671875)">'
    '<path transform="translate(0 0)" d="M543 -26C819 -26 1011 112 1011 323C1011 478 913 570 700 612L500 651C419 668 372 703 372 757C372 820 433 869 534 869C638 869 710 806 712 721H985C979 941 799 1078 526 1078C251 1078 78 946 78 746C78 582 187 478 392 438L577 402C663 385 714 352 714 296C714 231 647 185 538 185C423 185 355 240 344 332H54C72 105 269 -26 543 -26Z"/>'
    '<path transform="translate(985 0)" d="M399 587C399 751 484 824 606 824C729 824 800 749 800 607V0H1094V661C1094 928 949 1078 724 1078C575 1078 470 1013 399 897V1490H104V0H399Z"/>'
    '<path transform="translate(2104 0)" d="M475 -22C627 -22 734 46 805 166V0H1094V1056H800V469C800 305 715 232 593 232C470 232 399 307 399 449V1056H104V395C104 128 250 -22 475 -22ZM376 1192C470 1192 539 1258 539 1347C539 1437 470 1503 376 1503C284 1503 215 1437 215 1347C215 1258 284 1192 376 1192ZM822 1192C915 1192 984 1258 984 1347C984 1437 915 1503 822 1503C729 1503 660 1437 660 1347C660 1258 729 1192 822 1192Z"/>'
    '<path transform="translate(3223 0)" d="M543 -26C819 -26 1011 112 1011 323C1011 478 913 570 700 612L500 651C419 668 372 703 372 757C372 820 433 869 534 869C638 869 710 806 712 721H985C979 941 799 1078 526 1078C251 1078 78 946 78 746C78 582 187 478 392 438L577 402C663 385 714 352 714 296C714 231 647 185 538 185C423 185 355 240 344 332H54C72 105 269 -26 543 -26Z"/>'
    '<path transform="translate(4208 0)" d="M399 587C399 751 484 824 606 824C729 824 800 749 800 607V0H1094V661C1094 928 949 1078 724 1078C575 1078 470 1013 399 897V1490H104V0H399Z"/>'
    '</g></g></g></svg>'
)

APP_ICON_SVG = (
    '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 112 112">'
    '<rect width="112" height="112" rx="25" fill="#B7E35D"/>'
    '<g transform="translate(12 12) scale(.88)" fill="#182B24">'
    '<path d="M13 30Q13 24 19 24H45L67 50 45 76H19Q13 76 13 70V61H40L49 50 40 39H13Z"/>'
    '<path d="M87 24H69L79 36 91 50 79 64 69 76H87Q93 76 93 70V30Q93 24 87 24Z"/>'
    '</g></svg>'
)

_SVG_PATHS = {
    "power": '<path d="M12 3v9m-6.4-6.4a9 9 0 1 0 12.8 0"/>',
    "moon": '<path d="M20 15a8 8 0 0 1-11-11 9 9 0 1 0 11 11Z"/>',
    "sun": '<circle cx="12" cy="12" r="4"/><path d="M12 2v2m0 16v2M2 12h2m16 0h2M5 5l1.5 1.5m11 11L19 19M5 19l1.5-1.5m11-11L19 5"/>',
    "settings": '<circle cx="12" cy="12" r="3"/><path d="M12 2v3m0 14v3M2 12h3m14 0h3M5 5l2 2m10 10 2 2M5 19l2-2M17 7l2-2"/><circle cx="12" cy="12" r="8"/>',
    "activity": '<path d="M2 12h4l3-7 5 14 3-7h5"/>',
    "mic": '<rect x="9" y="2" width="6" height="13" rx="3"/><path d="M5 10v2a7 7 0 0 0 14 0v-2M12 19v3m-4 0h8"/>',
    "user": '<circle cx="12" cy="8" r="4"/><path d="M4 21v-2a8 8 0 0 1 16 0v2"/>',
    "users": '<circle cx="9" cy="8" r="3"/><path d="M3 20v-2a6 6 0 0 1 12 0v2m2-15a3 3 0 0 1 0 6m0 3a5 5 0 0 1 4 5"/>',
    "wind": '<path d="M3 8h12a3 3 0 1 0-3-3M3 12h17a3 3 0 1 1-3 3M3 16h7a3 3 0 1 1-3 3"/>',
    "sliders": '<path d="M4 5h16M4 12h16M4 19h16"/><circle cx="9" cy="5" r="2" fill="currentColor"/><circle cx="15" cy="12" r="2" fill="currentColor"/><circle cx="10" cy="19" r="2" fill="currentColor"/>',
    "refresh": '<path d="M20 7v5h-5M4 17v-5h5M5 8a8 8 0 0 1 14-2l1 6M4 12l1 6a8 8 0 0 0 14-2"/>',
    "arrow": '<path d="M5 12h14m-6-6 6 6-6 6"/>',
    "chev": '<path d="m6 9 6 6 6-6"/>',
    "check": '<path d="m5 12 4 4L19 6"/>',
    "help": '<circle cx="12" cy="12" r="9"/><path d="M9 9a3 3 0 1 1 4 3c-1 1-1 1-1 3m0 3h.01"/>',
    "play": '<path d="m8 5 12 7-12 7Z" fill="currentColor" stroke="none"/>',
    "pause": '<path d="M9 5v14m6-14v14"/>',
    "upload": '<path d="M12 16V4m-5 5 5-5 5 5M4 16v4h16v-4"/>',
    "download": '<path d="M12 4v12m-5-5 5 5 5-5M4 16v4h16v-4"/>',
    "headphones": '<path d="M4 14v-3a8 8 0 0 1 16 0v3M4 13h4v7H5a1 1 0 0 1-1-1Zm16 0h-4v7h3a1 1 0 0 0 1-1Z"/>',
    "shield": '<path d="m12 3 8 3v6c0 5-8 9-8 9s-8-4-8-9V6Z"/><path d="m8 12 3 3 5-6"/>',
    "link": '<path d="m9 15 6-6m-7 8-2 2a4 4 0 0 1-6-6l5-5a4 4 0 0 1 6 0m2 8a4 4 0 0 0 6 0l5-5a4 4 0 0 0-6-6l-2 2"/>',
    "square": '<rect x="5" y="5" width="14" height="14" rx="2"/>',
    "trash": '<path d="M4 7h16M9 7V4h6v3m-9 0 1 14h10l1-14M10 11v6m4-6v6"/>',
    "copy": '<rect x="9" y="9" width="11" height="11" rx="2"/><path d="M5 15H4a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2h9a2 2 0 0 1 2 2v1"/>',
    "stop": '<rect x="6" y="6" width="12" height="12" rx="2" fill="currentColor" stroke="none"/>',
}


def render_svg(svg: str, width: int, height: int, dpr: float = 2.0) -> QPixmap:
    pw, ph = max(1, round(width * dpr)), max(1, round(height * dpr))
    pixmap = QPixmap(pw, ph)
    pixmap.fill(Qt.GlobalColor.transparent)
    renderer = QSvgRenderer(QByteArray(svg.encode("utf-8")))
    painter = QPainter(pixmap)
    renderer.render(painter)
    painter.end()
    pixmap.setDevicePixelRatio(dpr)
    return pixmap


def logo_pixmap(color: str, width: int = 114, height: int = 31, dpr: float = 2.0) -> QPixmap:
    return render_svg(LOGO_SVG.replace("{color}", color), width, height, dpr)


def app_icon() -> QIcon:
    icon = QIcon()
    for size in (16, 24, 32, 48, 64, 128, 256):
        px = QPixmap(size, size)
        px.fill(Qt.GlobalColor.transparent)
        renderer = QSvgRenderer(QByteArray(APP_ICON_SVG.encode("utf-8")))
        p = QPainter(px)
        renderer.render(p)
        p.end()
        icon.addPixmap(px)
    return icon


def svg_pixmap(name: str, color: str, size: int = 17, dpr: float = 2.0) -> QPixmap:
    if name == "mark":
        return render_svg(MARK_SVG.replace("{color}", color), size, size, dpr)
    body = _SVG_PATHS.get(name, _SVG_PATHS["help"])
    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" '
        f'fill="none" stroke="{color}" stroke-width="1.65" stroke-linecap="round" stroke-linejoin="round">'
        f'{body}</svg>'
    )
    return render_svg(svg, size, size, dpr)


def svg_icon(name: str, color: str, size: int = 17) -> QIcon:
    return QIcon(svg_pixmap(name, color, size=size))


def build_stylesheet(dark: bool, font_family: str) -> str:
    t = tokens(dark)
    return f"""
        QWidget#shush {{
            background: {t["bg"]};
            font-family: "{font_family}", "Segoe UI", Arial, sans-serif;
            font-size: 13px;
            color: {t["ink"]};
        }}
        QWidget#page, QWidget#viewport, QScrollArea, QStackedWidget {{
            background: transparent;
            border: 0;
        }}
        QFrame#panel {{
            background: {t["surface"]};
            border: 1px solid {t["line"]};
            border-radius: 11px;
        }}
        QFrame#hero {{
            background: {t["hero"]};
            border: 1px solid {t["hero_line"]};
            border-radius: 12px;
        }}
        QFrame#notice {{
            background: {t["soft"]};
            border: 0;
            border-radius: 7px;
        }}
        QFrame#footer {{
            background: {"#151816" if dark else t["bg"]};
            border-top: 1px solid {t["line"]};
        }}
        QLabel {{
            color: {t["ink"]};
            background: transparent;
        }}
        QLabel#heading {{
            font-size: 20px;
            font-weight: 700;
            letter-spacing: -0.6px;
        }}
        QLabel#section {{
            color: {t["muted"]};
            font-size: 10px;
            font-weight: 680;
            letter-spacing: 0.75px;
        }}
        QLabel#rowTitle {{
            font-size: 12px;
            font-weight: 600;
        }}
        QLabel#body {{
            color: {t["muted"]};
            font-size: 11.5px;
        }}
        QLabel#muted {{
            color: {t["muted"]};
            font-size: 10.5px;
        }}
        QLabel#heroSection {{
            color: {t["hero_muted"]};
            font-size: 10px;
            font-weight: 680;
            letter-spacing: 0.75px;
        }}
        QLabel#heroTitle {{
            color: {t["hero_ink"]};
            font-size: 20px;
            font-weight: 700;
            letter-spacing: -0.6px;
        }}
        QLabel#heroMuted {{
            color: {t["hero_muted"]};
            font-size: 11px;
        }}
        QLabel#heroPill {{
            background: {t["hero_pill"]};
            color: {t["hero_pill_ink"]};
            border-radius: 6px;
            padding: 3px 8px;
            font-size: 10px;
            font-weight: 650;
        }}
        QLabel#heroPillActive {{
            background: {t["accent"]};
            color: {t["on"]};
            border-radius: 6px;
            padding: 3px 8px;
            font-size: 10px;
            font-weight: 700;
        }}
        QLabel#pill {{
            background: {t["soft"]};
            color: {t["muted"]};
            border-radius: 6px;
            padding: 4px 8px;
            font-size: 10px;
            font-weight: 650;
        }}
        QLabel#pillOk {{
            background: {t["soft"]};
            color: {t["green"]};
            border-radius: 6px;
            padding: 4px 8px;
            font-size: 10px;
            font-weight: 650;
        }}
        QLabel#error {{
            color: {t["danger"]};
            font-size: 11px;
            font-weight: 600;
        }}

        QPushButton {{
            color: {t["ink"]};
            background: {t["soft"] if dark else t["surface"]};
            border: 1px solid {t["line"]};
            border-radius: 8px;
            min-height: 32px;
            padding: 5px 11px;
            font-size: 12px;
            font-weight: 600;
        }}
        QPushButton:hover {{
            background: {t["hover"]};
        }}
        QPushButton:focus {{
            border: 1.5px solid {t["green"]};
        }}
        QPushButton#primary {{
            background: {t["accent"]};
            color: {t["on"]};
            border: 1px solid {t["accent"]};
            font-weight: 650;
        }}
        QPushButton#primary:hover {{
            background: #A9D64F;
            border-color: #A9D64F;
        }}
        QPushButton#ghost {{
            background: transparent;
            border-color: transparent;
            color: {t["ink"]};
            padding: 4px 8px;
        }}
        QPushButton#ghost:hover {{
            background: {t["hover"]};
        }}
        QPushButton#heroLink {{
            background: transparent;
            border: 0;
            color: #D9E8CE;
            font-size: 11px;
            font-weight: 600;
            padding: 2px 0;
            min-height: 18px;
            text-decoration: underline;
        }}
        QPushButton#danger {{
            color: {t["danger"]};
            background: transparent;
            border-color: transparent;
        }}
        QPushButton#danger:hover {{
            background: {t["hover"]};
        }}
        QPushButton#iconbtn {{
            background: {t["soft"] if dark else t["surface"]};
            border: 1px solid {t["line"]};
            border-radius: 8px;
            padding: 0;
            min-height: 28px;
        }}
        QPushButton#iconbtn:hover {{
            background: {t["hover"]};
        }}
        QPushButton#power, QPushButton#power:disabled {{
            background: transparent;
            border: 0;
            padding: 0;
            min-height: 74px;
            max-height: 74px;
        }}
        QPushButton:disabled, QPushButton#primary:disabled, QPushButton#ghost:disabled {{
            color: {t["muted"]};
            background: {t["soft"]};
            border-color: {t["line"]};
        }}

        QProgressBar {{
            background: {t["line"]};
            border: 0;
            border-radius: 3px;
        }}
        QProgressBar::chunk {{
            background: {t["green"]};
            border-radius: 3px;
        }}

        QScrollBar:vertical {{
            background: transparent;
            width: 6px;
            margin: 2px 0;
        }}
        QScrollBar::handle:vertical {{
            background: {t["line"]};
            border-radius: 3px;
            min-height: 24px;
        }}
        QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{
            height: 0;
        }}

        QSlider::groove:horizontal {{
            height: 4px;
            background: {t["line"]};
            border-radius: 2px;
        }}
        QSlider::sub-page:horizontal {{
            background: {t["green"]};
            border-radius: 2px;
        }}
        QSlider::handle:horizontal {{
            width: 12px;
            height: 12px;
            margin: -4px 0;
            border-radius: 6px;
            background: {t["green"]};
        }}
    """
