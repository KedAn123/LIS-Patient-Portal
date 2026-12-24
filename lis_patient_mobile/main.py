"""Start the mobile demo with flet run main.py."""
import flet as ft

from mock_data import Report, lookup
from reports import patient_header, report_body
from translations import translate
from ui import (
    BETWEEN, BODY, GOLD, INK, LINE, MUTED, PAD, PALE, PAPER, PINE, RED, STRETCH,
    WHITE, action, brand, card, label, rule, stack, text, title,
)

WIDTH, HEIGHT = 390, 844


class Portal:
    """One instance per Flet session keeps all verification and view state local."""

    def __init__(self, page: ft.Page) -> None:
        self.page = page
        self.lang = "en"
        self.record: Report | None = None
        self.tab = "status"
        self.flagged = False
        self.error = ""
        self.number = "1001"
        self.year = ""
        self.root = ft.Column(expand=True, spacing=0, horizontal_alignment=STRETCH)
        self.draw()

    def t(self, key: str) -> str:
        return translate(key, self.lang)

    def language(self, lang: str) -> None:
        self.lang = lang
        self.draw()

    def fill(self, number: str, year: str) -> None:
        self.number, self.year = number, year
        self.error = ""
        self.draw()

    def verify(self, _: ft.ControlEvent | None = None) -> None:
        number, year = self.number.strip(), self.year.strip()
        self.record = lookup(number, year)
        if self.record:
            self.number = self.year = self.error = ""
        else:
            self.error = "missing" if not number or len(year) != 4 or not year.isdigit() else "mismatch"
        self.draw()

    def logout(self, _: ft.ControlEvent | None = None) -> None:
        self.record = None
        self.tab = "status"
        self.flagged = False
        self.fill("", "")

    def navigate(self, tab: str) -> None:
        self.tab = tab
        self.draw()

    def filter(self, flagged: bool) -> None:
        self.flagged = flagged
        self.draw()

    def header(self) -> ft.Container:
        switches = []
        for key, name, short in [("en", "English", "EN"), ("ceb", "Bisaya", "BIS")]:
            active = key == self.lang
            switches.append(action(
                text(short if self.record else name, 13, WHITE if active else BODY, True),
                lambda e, lang=key: self.language(lang),
                bg=PINE if active else PAPER, width=49 if self.record else 72,
                height=40, key=key, pad=3,
            ))
        switch = ft.Container(ft.Row(switches, spacing=0, tight=True), padding=3,
                              bgcolor=PAPER, border_radius=9, border=ft.Border.all(1, LINE))
        items = [brand(), text(self.t("portal"), 18, INK, True, expand=True), switch]
        if self.record:
            items.append(ft.IconButton(icon=ft.Icons.LOGOUT_ROUNDED, icon_color=PINE,
                                       tooltip=self.t("logout"), on_click=self.logout, key="logout"))
        return ft.Container(ft.Row(items, spacing=8), bgcolor=WHITE,
                            padding=PAD(horizontal=18, vertical=10),
                            border=None if self.record else ft.Border.only(bottom=ft.BorderSide(1, LINE)))

    def field(self, key: str, value: str, hint: str, icon: ft.IconData) -> ft.TextField:
        last = key == "year"
        def remember(e: ft.ControlEvent) -> None:
            if last:
                self.year = e.control.value
            else:
                self.number = e.control.value

        return ft.TextField(
            key=key, value=value, on_change=remember, hint_text=hint, label=self.t(key),
            label_style=ft.TextStyle(color=BODY, size=15),
            prefix_icon=ft.Icon(icon, size=20, color=MUTED),
            text_style=ft.TextStyle(size=17, color=INK),
            hint_style=ft.TextStyle(color=MUTED, size=16),
            keyboard_type=ft.KeyboardType.NUMBER, autocorrect=False,
            text_input_action=ft.TextInputAction.DONE if last else ft.TextInputAction.NEXT,
            on_submit=self.verify if last else None, cursor_color=PINE,
            border={
                ft.ControlState.DEFAULT: ft.OutlineInputBorder(side=ft.BorderSide(1, "#95AAA6"), border_radius=7),
                ft.ControlState.FOCUSED: ft.OutlineInputBorder(side=ft.BorderSide(2, PINE), border_radius=7),
            },
            filled=True, fill_color=WHITE,
        )

    def login(self) -> list[ft.Control]:
        number = self.field("number", self.number, "1001", ft.Icons.BADGE_OUTLINED)
        year = self.field("year", self.year, "1997", ft.Icons.CALENDAR_TODAY_OUTLINED)
        fields = [number, year]
        if self.error:
            fields.append(ft.Semantics(content=text(self.t(self.error), 14, RED),
                                       live_region=True, container=True))
        primary = action(
            ft.Row([text(self.t("open"), 16, WHITE, True),
                    ft.Icon(ft.Icons.ARROW_FORWARD_ROUNDED, size=20, color=WHITE)],
                   alignment=ft.MainAxisAlignment.CENTER),
            self.verify, bg=PINE, color=WHITE, height=52, key="verify")
        scan = action(
            ft.Row([ft.Icon(ft.Icons.QR_CODE_SCANNER, size=21, color=PINE),
                    text(self.t("scan"), 14, PINE, True)],
                   spacing=10, tight=True, alignment=ft.MainAxisAlignment.CENTER),
            lambda e: self.fill("1001", "1997"), bg=PALE, height=48, key="scan", pad=14)
        samples = []
        for number, year, state, color in [
            ("1001", "1997", "RELEASED", PINE), ("1002", "1992", "PROCESSING", GOLD)
        ]:
            samples.append(action(
                ft.Row([
                    ft.Container(width=7, height=7, bgcolor=color, border_radius=4),
                    text(self.t(state), 11, color, True, expand=True),
                    text(f"{number}  /  {year}", 14, INK, True),
                    ft.Icon(ft.Icons.ARROW_OUTWARD_ROUNDED, color=MUTED, size=16),
                ]), lambda e, n=number, y=year: self.fill(n, y), key=number, height=46, pad=12))
        return [
            stack(label(self.t("lookup")), title(self.t("title"), 34),
                  text(self.t("intro"), 15, BODY), gap=7),
            card(*fields, stack(primary, scan, gap=10), gap=18, pad=19),
            stack(ft.Row([label(self.t("sample"), MUTED), text(self.t("fill"), 12, MUTED)],
                         alignment=BETWEEN),
                  card(samples[0], rule(), samples[1], pad=3, gap=0), gap=9),
            stack(ft.Row([ft.Icon(ft.Icons.LOCK_OUTLINE_ROUNDED, size=15, color=MUTED),
                          text(self.t("demo"), 13, MUTED, True, expand=True)], spacing=7),
                  text(self.t("short"), 13, MUTED), gap=5),
        ]

    def navigation(self) -> ft.Container:
        buttons = []
        for key, icon in [("status", ft.Icons.SCHEDULE_ROUNDED),
                          ("results", ft.Icons.DESCRIPTION_OUTLINED),
                          ("guide", ft.Icons.FORUM_OUTLINED)]:
            active = self.tab == key
            color = PINE if active else MUTED
            caption = ft.Column([
                ft.Icon(icon, size=22, color=color), text(self.t(key), 12, color, True),
            ], spacing=3, tight=True, horizontal_alignment=ft.CrossAxisAlignment.CENTER)
            buttons.append(action(caption, lambda e, target=key: self.navigate(target),
                                  bg=PALE if active else WHITE, height=58, expand=True, key=key))
        return ft.Container(ft.Row(buttons, spacing=4), padding=PAD(horizontal=12, vertical=8),
                            bgcolor=WHITE, border=ft.Border.only(top=ft.BorderSide(1, LINE)))

    def draw(self) -> None:
        items = [self.header()]
        if self.record:
            items.append(patient_header(self.record, self.t))
            body = report_body(self.record, self.tab, self.lang, self.flagged, self.filter)
            items.append(ft.ListView(body, expand=True, padding=18, spacing=13,
                                     key=f"{self.tab}-{self.flagged}"))
            items.append(ft.Container(
                stack(text(self.t("short"), 12, BODY),
                      text(self.t("demo"), 11, MUTED, True), gap=3),
                padding=PAD(horizontal=18, vertical=7)))
            items.append(self.navigation())
        else:
            items.append(ft.ListView(self.login(), expand=True, spacing=22,
                                     padding=PAD(horizontal=20, vertical=26), key="lookup"))
        self.root.controls = items
        if self.page.controls:
            self.page.update()


def main(page: ft.Page) -> None:
    page.title = "LIS Patient Portal"
    page.theme_mode = ft.ThemeMode.LIGHT
    page.theme = ft.Theme(color_scheme_seed=PINE, use_material3=True)
    page.padding = 0
    page.spacing = 0
    page.bgcolor = PAPER
    portal = Portal(page)
    if page.web or page.platform in (ft.PagePlatform.IOS, ft.PagePlatform.ANDROID):
        page.add(ft.SafeArea(content=portal.root, expand=True))
        return

    # The OS can reduce the usable height for a title bar or display scaling.
    # Keep the mobile layout at its requested logical size even on short screens.
    page.window.width, page.window.height = WIDTH, HEIGHT
    page.bgcolor = "#D8E1DE"
    phone = ft.Container(content=portal.root, width=WIDTH, height=HEIGHT, bgcolor=PAPER)

    def fit(_: ft.ControlEvent | None = None) -> None:
        width, height = page.width or WIDTH, page.height or HEIGHT
        phone.left, phone.top = (width - WIDTH) / 2, (height - HEIGHT) / 2
        phone.scale = min(1, width / WIDTH, height / HEIGHT)

    fit()
    page.on_resize = fit
    page.add(ft.Stack([phone], expand=True))


if __name__ == "__main__":
    ft.run(main)
