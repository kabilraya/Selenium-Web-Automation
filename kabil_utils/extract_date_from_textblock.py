import re

MONTHS = r"(?:Jan(?:uary)?|Feb(?:ruary)?|Mar(?:ch)?|Apr(?:il)?|May|June?|July?|Aug(?:ust)?|Sept?(?:ember)?|Oct(?:ober)?|Nov(?:ember)?|Dec(?:ember)?)"

TEXT_RE = re.compile(
    rf"\b{MONTHS}\.?\s*\d{{1,2}}(?:st|nd|rd|th)?\s*,?\s*\d{{4}}\b", re.I
)
ISO_RE = re.compile(r"(?<!\d)\d{4}[/-]\d{1,2}[/-]\d{1,2}(?!\d)")
NUMERIC_RE = re.compile(r"(?<!\d)\d{1,2}/\d{1,2}/(?:\d{4}|\d{2})(?!\d)")

def extract_raw_date(text: str, default: str = "") -> str:
    text = re.sub(r"\s+", " ", text.replace("\xa0", " "))

    # ISO first, so 2026/12/18 isn't misread as 26/12/18
    for pattern in (ISO_RE, NUMERIC_RE):
        m = pattern.search(text)
        if m:
            return m.group(0)

    m = TEXT_RE.search(text)
    if not m:
        return default
    # "February 25,2026" -> "February 25, 2026"
    return re.sub(r",\s*(?=\d{4})", ", ", m.group(0))