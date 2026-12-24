"""Offline regression checks for both Flet flows and the mock release boundary."""
import unittest
from dataclasses import FrozenInstanceError, replace
from types import SimpleNamespace
from unittest.mock import patch

import flet as ft

from main import Portal
from mock_data import CBC, MOCK_PATIENT_RECORDS, lookup
from translations import COPY, translate


def walk(control: ft.Control):
    yield control
    child = getattr(control, "content", None)
    if isinstance(child, ft.Control):
        yield from walk(child)
    for item in getattr(control, "controls", []):
        yield from walk(item)


class PortalTest(unittest.TestCase):
    def setUp(self) -> None:
        self.app = Portal(SimpleNamespace(controls=[]))

    def visible_text(self) -> str:
        return " ".join(c.value for c in walk(self.app.root) if isinstance(c, ft.Text))

    def find(self, key: str) -> ft.Control:
        return next(c for c in walk(self.app.root) if c.key == key)

    def press(self, key: str) -> None:
        self.find(key).on_click(None)

    def test_requires_both_fields(self) -> None:
        self.press("verify")
        self.assertIsNone(self.app.record)
        self.assertIn(translate("missing", "en"), self.visible_text())
        for number, year in [("1001", "1992"), ("9999", "1997")]:
            self.app.fill(number, year)
            self.press("verify")
            self.assertIsNone(self.app.record)
            self.assertIn(translate("mismatch", "en"), self.visible_text())
            self.assertNotIn("Bhaumik", self.visible_text())

    def test_language_retains_manual_entry(self) -> None:
        field = self.find("year")
        field.value = "1997"
        field.on_change(SimpleNamespace(control=field))
        self.press("ceb")
        self.assertEqual(self.find("year").value, "1997")
        self.find("year").on_submit(None)
        self.assertIn("GI-RELEASE NA", self.visible_text())
        self.assertIn("Mr. Sachin Sharma, DMLT", self.visible_text())
        self.assertIn("Dr. A. K. Asthana, MBBS, MD", self.visible_text())

    def test_mock_scan_does_not_submit(self) -> None:
        self.press("scan")
        self.assertIsNone(self.app.record)
        self.assertEqual((self.app.number, self.app.year), ("1001", "1997"))

    def test_results_filter_and_language(self) -> None:
        self.press("1001")
        self.press("verify")
        self.press("results")
        self.assertEqual(len(CBC), 13)
        for item in CBC:
            for value in (item.name, item.display, item.reference):
                self.assertIn(value, self.visible_text())
        self.press("only")
        self.press("ceb")
        self.assertIn("Gimarkahan lang (3)", self.visible_text())
        self.assertNotIn("Hemoglobin", self.visible_text())
        for value in ("Lymphocyte", "Monocytes", "MCHC", "Ubos (L)", "Taas (H)"):
            self.assertIn(value, self.visible_text())
        self.press("all")
        self.assertIn("Hemoglobin", self.visible_text())

    def test_read_only_and_disclaimers(self) -> None:
        self.press("scan")
        self.press("verify")
        for key in ("status", "results", "guide"):
            self.press(key)
            self.assertFalse(any(isinstance(c, ft.TextField) for c in walk(self.app.root)))
            self.assertIn(translate("short", "en"), self.visible_text())
        for lang in ("ceb", "en"):
            self.press(lang)
            for key in ("lymph", "mono", "mchc", "disclaimer"):
                self.assertIn(translate(key, lang), self.visible_text())
        with self.assertRaises(FrozenInstanceError):
            self.app.record.results[0].value = "0"

    def test_processing_never_exposes_unreleased_content(self) -> None:
        year, report = MOCK_PATIENT_RECORDS["1002"]
        hidden = replace(report, results=CBC, pathologist="Draft reviewer", reported="Draft date")
        with patch.dict(MOCK_PATIENT_RECORDS, {"1002": (year, hidden)}):
            self.assertEqual(lookup("1002", year).results, ())
            self.press("1002")
            self.press("verify")
            for key in ("status", "results", "guide"):
                self.press(key)
                self.assertIn(report.estimate, self.visible_text())
                self.assertIn("PROCESSING", self.visible_text())
                for secret in ("Draft", "Hemoglobin", "MCHC", "Monocytes"):
                    self.assertNotIn(secret, self.visible_text())

    def test_logout_clears_session(self) -> None:
        self.press("scan")
        self.press("verify")
        self.press("results")
        self.press("only")
        self.press("logout")
        self.assertIsNone(self.app.record)
        self.assertEqual((self.app.number, self.app.year), ("", ""))
        self.assertFalse(self.app.flagged)
        self.assertEqual(self.app.tab, "status")
        self.assertNotIn("Bhaumik", self.visible_text())

    def test_both_languages_present(self) -> None:
        for key in COPY:
            for lang in ("en", "ceb"):
                self.assertTrue(translate(key, lang).strip())


if __name__ == "__main__":
    unittest.main()
