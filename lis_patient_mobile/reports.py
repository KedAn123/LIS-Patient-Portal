"""Read-only report views. Only the released branch builds clinical controls."""
from collections.abc import Callable

import flet as ft

from mock_data import Report, Result
from translations import translate
from ui import (
    BETWEEN, BODY, CREAM, END, GOLD, INK, LINE, MUTED, PAD, PALE, PINE, WHITE,
    action, badge, card, icon_line, label, rule, stack, text, title,
)

Translate = Callable[[str], str]


def patient_header(report: Report, t: Translate) -> ft.Container:
    details = (f"{report.age} {t('years')} / {report.sex}    ·    "
               f"{t('reg')} {report.number}")
    return ft.Container(
        stack(text(report.name, 18, INK, True), text(details, 13, BODY), gap=2),
        padding=ft.Padding.only(left=20, bottom=14, right=20), bgcolor=WHITE,
        border=ft.Border.only(bottom=ft.BorderSide(1, LINE)),
    )


def timeline(report: Report, t: Translate) -> ft.Container:
    events = ("registered", "collected", "received", "reported")
    rows = []
    for i, key in enumerate(events):
        when = getattr(report, key)
        dot = ft.Icon(ft.Icons.CHECK_CIRCLE_ROUNDED if when else ft.Icons.SCHEDULE_ROUNDED,
                      size=17, color=PINE if when else GOLD)
        line = ft.Container(width=2, height=26, bgcolor=LINE)
        track = ft.Column([dot, line] if i < 3 else [dot], spacing=0, tight=True,
                          horizontal_alignment=ft.CrossAxisAlignment.CENTER)
        rows.append(ft.Row([
            track, text(t(key), 13, BODY, expand=True),
            text(when or t("pending"), 13, INK if when else GOLD, True),
        ], spacing=8, vertical_alignment=ft.CrossAxisAlignment.START))
    return card(text(t("timeline"), 16, INK, True), stack(*rows, gap=0))


def verification(report: Report, t: Translate) -> ft.Container:
    heading = icon_line(ft.Icons.VERIFIED_OUTLINED, t("verification"), size=15)
    return card(heading, rule(),
                stack(text(t("incharge"), 12, MUTED), text(report.incharge, 14, INK, True), gap=2),
                stack(text(t("pathologist"), 12, MUTED), text(report.pathologist, 14, INK, True), gap=2),
                gap=10)


def overview(report: Report, t: Translate, tab: str) -> list[ft.Control]:
    contents = [
        ft.Row([label(t("category")), badge(report.status, t(report.status))],
               alignment=BETWEEN),
        title(t("tracking" if tab == "status" else tab), 26),
        text(t("ready" if report.released else "wait"), 14, BODY),
    ]
    if not report.released:
        contents.append(card(icon_line(ft.Icons.SCHEDULE_ROUNDED, t("eta"), GOLD),
                             text(report.estimate, 18, INK, True), bg=CREAM, gap=4))
    if tab != "status":
        contents.extend([title(t("cbc"), 21),
                         card(icon_line(ft.Icons.SCHEDULE_ROUNDED, t("unsigned"), BODY),
                              text(t("hold_" + tab), 14, BODY))])
        return contents
    contents.extend([
        timeline(report, t),
        verification(report, t) if report.released else
        card(icon_line(ft.Icons.SCHEDULE_ROUNDED, t("unsigned"), BODY)),
        text(f"{t('referral')} · {t(report.referral)}", 13, MUTED),
    ])
    return contents


def result_card(result: Result, t: Translate) -> ft.Container:
    reference = f"{t('ref')}  {result.reference} {result.unit}"
    return card(
        ft.Row([text(result.name, 15, INK, True, expand=True), badge(result.flag, t(result.flag))]),
        ft.Row([
            text(reference, 12, MUTED, expand=True),
            text(result.display, 16, INK, True, text_align=ft.TextAlign.RIGHT),
        ], vertical_alignment=END), gap=6, pad=14,
    )


def measurements(report: Report, t: Translate, flagged: bool, toggle: Callable[[bool], None]) -> list[ft.Control]:
    filters = []
    for choice, key, items in [(False, "all", report.results), (True, "only", report.flagged)]:
        selected = choice == flagged
        caption = f"{t(key)} ({len(items)})"
        filters.append(action(
            text(caption, 13, WHITE if selected else PINE, True),
            lambda e, on=choice: toggle(on), bg=PINE if selected else WHITE,
            outline=PINE if selected else LINE, expand=True, key=key,
        ))
    rows = [result_card(r, t) for r in (report.flagged if flagged else report.results)]
    return [label(t("category")), title(t("cbc"), 23), ft.Row(filters, spacing=8),
            *(rows or [text(t("none"))])]


def guidance(report: Report, t: Translate, lang: str) -> list[ft.Control]:
    summary = t("count").format(n=len(report.flagged), total=len(report.results))
    other = "ceb" if lang == "en" else "en"
    notes = [
        card(ft.Row([text(r.name, 15, INK, True, expand=True), text(r.display, 15, INK, True),
                     badge(r.flag, t(r.flag))]),
             text(t(r.guidance), 14, BODY), gap=8)
        for r in report.flagged
    ]
    return [
        title(t("summary"), 25), text(summary, 15, BODY),
        card(icon_line(ft.Icons.INFO_OUTLINE, t("clinical")),
             text(t("disclaimer"), 14, INK, True),
             rule(), text(translate("disclaimer", other), 13, BODY), bg=PALE, gap=8),
        *notes,
    ]


def report_body(report: Report, tab: str, lang: str, flagged: bool, toggle: Callable[[bool], None]) -> list[ft.Control]:
    def t(key: str) -> str:
        return translate(key, lang)

    if tab == "status" or not report.released:
        body = overview(report, t, tab)
    elif tab == "results":
        body = measurements(report, t, flagged, toggle)
    else:
        body = guidance(report, t, lang)
    if tab != "status" and report.released:
        body.append(verification(report, t))
    return body
