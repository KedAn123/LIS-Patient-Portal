"""Fictional records. The UI receives only a verified, read-only projection."""
from dataclasses import dataclass, replace


@dataclass(frozen=True)
class Result:
    name: str
    value: str
    unit: str
    reference: str
    flag: str = "NORMAL"
    guidance: str = ""

    @property
    def display(self) -> str:
        space = "" if self.unit == "%" else " "
        return f"{self.value}{space}{self.unit}"


@dataclass(frozen=True)
class Report:
    number: str
    name: str
    age: int
    sex: str
    status: str
    registered: str
    collected: str
    received: str
    reported: str = ""
    estimate: str = ""
    incharge: str = ""
    pathologist: str = ""
    results: tuple[Result, ...] = ()
    referral: str = "self"

    @property
    def released(self) -> bool:
        return self.status == "RELEASED"

    @property
    def flagged(self) -> tuple[Result, ...]:
        return tuple(r for r in self.results if r.flag != "NORMAL") if self.released else ()


# Keep the source report's displayed precision, units, ranges and supplied flags.
CBC = (
    Result("Hemoglobin", "15", "g/dl", "13–17"),
    Result("Total Leukocyte Count", "5,100", "cumm", "4,800–10,800"),
    Result("Neutrophils", "79", "%", "40–80"),
    Result("Lymphocyte", "18", "%", "20–40", "L", "lymph"),
    Result("Eosinophils", "1", "%", "1–6"),
    Result("Monocytes", "1", "%", "2–10", "L", "mono"),
    Result("Basophils", "1", "%", "<2"),
    Result("Platelet Count", "3.5", "lakhs/cumm", "1.5–4.1"),
    Result("Total RBC Count", "5", "million/cumm", "4.5–5.5"),
    Result("Hematocrit (HCT)", "42", "%", "40–50"),
    Result("MCV", "84.0", "fL", "83–101"),
    Result("MCH", "30.0", "Pg", "27–32"),
    Result("MCHC", "35.7", "%", "31.5–34.5", "H", "mchc"),
)

MOCK_PATIENT_RECORDS = {
    "1001": ("1997", Report(
        "1001", "Mr. Saubhik Bhaumik", 27, "M", "RELEASED",
        "17/10/2024 04:55 PM", "17/10/2024", "17/10/2024",
        reported="17/10/2024 04:55 PM", incharge="Mr. Sachin Sharma, DMLT",
        pathologist="Dr. A. K. Asthana, MBBS, MD", results=CBC,
    )),
    "1002": ("1992", Report(
        "1002", "Ms. Mara Reyes", 32, "F", "PROCESSING",
        "18/10/2024 08:15 AM", "18/10/2024 08:30 AM", "18/10/2024 08:45 AM",
        estimate="18/10/2024 12:30 PM",
    )),
}


def lookup(number: str, birth_year: str) -> Report | None:
    """Replace this boundary with a server-verified, release-filtered response."""
    entry = MOCK_PATIENT_RECORDS.get(number.strip())
    if not entry or entry[0] != birth_year.strip():
        return None
    report = entry[1]
    if not report.released:
        return replace(report, results=(), reported="", incharge="", pathologist="")
    return report
