import re
from datetime import date

_MONTHS = {
    "jan": 1, "feb": 2, "mar": 3, "apr": 4, "may": 5, "jun": 6,
    "jul": 7, "aug": 8, "sep": 9, "oct": 10, "nov": 11, "dec": 12,
}
_MONTH_NAMES = [
    "", "January", "February", "March", "April", "May", "June", "July",
    "August", "September", "October", "November", "December",
]

_MON = (
    r"(?:Jan(?:uary)?|Feb(?:ruary)?|Mar(?:ch)?|Apr(?:il)?|May|June?|July?|"
    r"Aug(?:ust)?|Sept?(?:ember)?|Oct(?:ober)?|Nov(?:ember)?|Dec(?:ember)?)"
)
_ORD = r"(?:st|nd|rd|th)?"

# 2026-12-23, 2026/12/23, 2026.12.23
_ISO = re.compile(r"(?<!\d)(\d{4})[-/.](\d{1,2})[-/.](\d{1,2})(?!\d)")

# December 23, 2026 | Dec. 23rd 2026 | Dec 23,2026
_MDY_TEXT = re.compile(
    rf"\b({_MON})\.?\s+(\d{{1,2}}){_ORD}\s*,?\s*(\d{{4}})\b", re.I
)

# 23 December 2026 | 23rd of Dec, 2026
_DMY_TEXT = re.compile(
    rf"\b(\d{{1,2}}){_ORD}\s+(?:of\s+)?({_MON})\.?\s*,?\s*(\d{{4}})\b", re.I
)

# 12-23-2026 | 12/23/26 | 12.23.2026
_NUMERIC = re.compile(r"(?<![\d/.-])(\d{1,2})[-/.](\d{1,2})[-/.](\d{4}|\d{2})(?![\d/.-])")


def _fmt(year: int, month: int, day: int):
    """Return 'Month D, YYYY' if it's a real calendar date, else None."""
    try:
        date(year, month, day)
    except ValueError:
        return None
    return f"{_MONTH_NAMES[month]} {day}, {year}"


def extract_raw_date(text: str, default: str = "") -> str:
    if not text:
        return default
    text = re.sub(r"\s+", " ", text.replace("\xa0", " "))

    # 1. ISO: year first
    for m in _ISO.finditer(text):
        y, mo, d = map(int, m.groups())
        out = _fmt(y, mo, d)
        if out:
            return out

    # 2. Month name first: "December 23, 2026"
    for m in _MDY_TEXT.finditer(text):
        mon, d, y = m.groups()
        out = _fmt(int(y), _MONTHS[mon[:3].lower()], int(d))
        if out:
            return out

    # 3. Day first with month name: "23 December 2026"
    for m in _DMY_TEXT.finditer(text):
        d, mon, y = m.groups()
        out = _fmt(int(y), _MONTHS[mon[:3].lower()], int(d))
        if out:
            return out

    # 4. Numeric: assume US order (M/D/Y); swap if that is impossible
    for m in _NUMERIC.finditer(text):
        a, b, y = m.groups()
        a, b = int(a), int(b)
        y = int(y) + 2000 if len(y) == 2 else int(y)
        out = _fmt(y, a, b) or _fmt(y, b, a)   # fall back to D/M/Y
        if out:
            return out

    return default