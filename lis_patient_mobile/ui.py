"""Small shared set of controls for the phone layout."""
from collections.abc import Callable

import flet as ft

PAPER = "#F7F8F5"
WHITE = ft.Colors.WHITE
INK = "#142C2B"
BODY = "#435C59"
MUTED = "#536B68"
PINE = "#086454"
PALE = "#E5F3ED"
LINE = "#D9E2DE"
GOLD = "#855000"
CREAM = "#FFF3DB"
RED = "#A53226"
BLUSH = "#FCEAE6"
WEIGHT = ft.FontWeight.W_600
STRETCH = ft.CrossAxisAlignment.STRETCH
END = ft.CrossAxisAlignment.END
BETWEEN = ft.MainAxisAlignment.SPACE_BETWEEN
PAD = ft.Padding.symmetric
Click = Callable[[ft.ControlEvent], None]


def text(value: str, size: int = 14, color: str = INK, bold: bool = False,
         expand: bool = False, **kwargs) -> ft.Text:
    return ft.Text(value, size=size, color=color, expand=expand,
                   weight=WEIGHT if bold else ft.FontWeight.W_400, **kwargs)


def title(value: str, size: int = 27) -> ft.Text:
    return text(value, size, INK, True, font_family="Georgia",
                style=ft.TextStyle(letter_spacing=-0.6, height=1.16))


def label(value: str, color: str = PINE) -> ft.Text:
    return text(value.upper(), 11, color, True, style=ft.TextStyle(letter_spacing=1.35))


def rule() -> ft.Container:
    return ft.Container(height=1, bgcolor=LINE)


def stack(*items: ft.Control, gap: int = 8) -> ft.Column:
    return ft.Column(list(items), spacing=gap, horizontal_alignment=STRETCH, tight=True)


def card(*items: ft.Control, bg: str = WHITE, pad: int = 16, gap: int = 12) -> ft.Container:
    return ft.Container(stack(*items, gap=gap), bgcolor=bg, padding=pad, border_radius=12,
                        border=ft.Border.all(1, LINE if bg == WHITE else bg))


def brand() -> ft.Stack:
    return ft.Stack([
        ft.Container(left=9, top=0, width=11, height=29, border_radius=2, bgcolor=PINE),
        ft.Container(left=0, top=9, width=29, height=11, border_radius=2, bgcolor=PINE),
        ft.Container(left=17, top=0, width=12, height=12, border_radius=2,
                     bgcolor="#55BFA3", border=ft.Border.all(2, WHITE)),
    ], width=29, height=29)


def action(content: ft.Control, on_click: Click, *, bg: str = WHITE, color: str = PINE,
           outline: str | None = None, height: int = 44, expand: bool = False,
           width: int | None = None, pad: int = 8, key: str = "") -> ft.Button:
    return ft.Button(
        content, on_click=on_click, key=key, bgcolor=bg, color=color, elevation=0,
        expand=expand, width=width, min_height=height,
        style=ft.ButtonStyle(
            shape=ft.RoundedRectangleBorder(radius=7),
            side=ft.BorderSide(1, outline) if outline else None,
            padding=PAD(horizontal=pad, vertical=6), elevation=0,
            overlay_color="#2089B5A8",
        ),
    )


def badge(key: str, caption: str) -> ft.Container:
    bg, fg = {"L": (CREAM, GOLD), "H": (BLUSH, RED),
              "PROCESSING": (CREAM, GOLD)}.get(key, (PALE, PINE))
    return ft.Container(text(caption, 11, fg, True), bgcolor=bg, border_radius=5,
                        padding=PAD(horizontal=8, vertical=4))


def icon_line(icon: ft.IconData, message: str, color: str = PINE,
              size: int = 14) -> ft.Row:
    return ft.Row([ft.Icon(icon, size=19, color=color),
                   text(message, size, color, True, expand=True)], spacing=8)
