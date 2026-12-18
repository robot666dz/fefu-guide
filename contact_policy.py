"""Contact policy for chat answers: e-mail is the default way to reach an office; phone numbers appear only
when the student asks for them (or when an answer has no e-mail at all, so the phone is the only way).

Pure Python, no third-party imports, so it can be unit-tested on its own (tests/test_contact_policy.py).
Emergency numbers (112, 101, 102, 103) are never touched.
"""
import re

# ---- does the student ask for a phone number / a call? (ru, en, ar, zh, plus common es/fr words) ----
_ASK_PHONE = re.compile(
    r"(?:"
    r"тел(?:ефон\w*|\.)?(?![а-я])|номер\w*\s+(?:телефон|для\s+связи|администратор|дежурн|горяч|call|центр)|контактн\w+\s+номер"
    r"|позвон\w*|звонить|звонок|звонк\w+|набрать|горяч\w+\s+лини\w*|мобильн\w+|сотов\w+"
    r"|phone|telephone|\bcall(?:ing)?\b|\bring\b|hotline|mobile\s+number|contact\s+number|cell\s*phone|whatsapp\s+number"
    r"|t[ée]l[ée]phone|tel[ée]fono|llamar|appeler"
    r"|هاتف|تلفون|تليفون|جوال|موبايل|اتصال|اتصل\w*|أتصل|رقم\s+(?:ال)?(?:هاتف|جوال|تلفون|تليفون|موبايل|تواصل|اتصال)"
    r"|电话|打电话|致电|联系电话|手机|号码|座机"
    r")",
    re.I,
)


def asks_for_phone(text):
    """True if the message explicitly asks for a phone number or a way to call."""
    return bool(_ASK_PHONE.search(text or ""))


# ---- phone numbers ----
_EXT = r"(?:\s*[,;]?\s*(?:доб(?:авочный)?\.?|ext\.?|extension|داخلي|分机)\s*\d{2,5})?"
_NUM = (
    r"(?:"
    r"\+\d[\d\s\-‐‑–().]{7,}\d"                                   # +7 (423) 265-24-24
    r"|(?<![\d.])8[\s\-‐‑–]?\(?\d{3}\)?[\s\-‐‑–]?\d{2,3}[\s\-‐‑–]?\d{2}[\s\-‐‑–]?\d{2}(?![\d.])"   # 8-924-250-07-17, 8 800 550 38 38
    r"|(?<![\d\-.])\d{3}[\-‐‑–]\d{2}[\-‐‑–]\d{2}(?![\d\-.])"       # 265-24-24
    r")"
)
PHONE = re.compile(_NUM + _EXT)

# words that introduce a phone number: «Телефон:», «по телефону», "Phone:", "call us at" ...
_LABEL = (
    r"(?:(?:по\s+)?тел(?:ефон\w*|\.)?|звоните(?:\s+по\s+номеру)?|позвоните(?:\s+по\s+номеру)?"
    r"|(?:by\s+|via\s+)?phone|tel\.?|call(?:\s+us)?(?:\s+(?:at|on))?|ring"
    r"|(?:على\s+|ب)?(?:الهاتف|هاتف|الرقم)|اتصل\s+(?:على|ب)|电话|致电|拨打)"
)
_LABELLED = re.compile(r"(?:(?<=[\s(,;—–\-])|^)" + _LABEL + r"\s*(?:\([^)]{0,20}\)\s*)?[:：\-–—]?\s*" + _NUM + _EXT, re.I | re.M)
_EMAIL = re.compile(r"[\w.+\-]+@[\w\-]+(?:\.[\w\-]+)+")

_DANGLING = [
    (re.compile(r"\(\s*[,;]?\s*\)"), ""),                              # empty brackets
    (re.compile(r"\s+(?:или|or|and|и|أو|و|或|或者)\s*(?=[.,;:!?)]|$)", re.I | re.M), ""),   # "... or" left at the end
    (re.compile(r"(?:^|(?<=[\s(]))(?:или|or)\s*(?=[,;])", re.I | re.M), ""),
    (re.compile(r"\s*[,;]\s*(?=[,;.!?)]|$)", re.M), ""),                # ", ," or ", ." or trailing ","
    (re.compile(r"[ \t]+([,.;:!?])"), r"\1"),                           # space before punctuation
    (re.compile(r"(?<=\S)[ \t]{2,}"), " "),                              # never touches leading indentation of nested bullets
    (re.compile(r"\n{3,}"), "\n\n"),
]


def has_email(text):
    return bool(_EMAIL.search(text or ""))


def strip_phones(text):
    """Remove phone numbers (with their label and extension) from an answer.

    Only done when the answer contains at least one e-mail address; otherwise the phone is the student's only
    way to reach the office and it stays. Emergency numbers such as 112 are not phone patterns and stay.
    """
    if not text or not has_email(text) or not PHONE.search(text):
        return text
    lines = []
    for line in text.split("\n"):
        if PHONE.search(line):
            line = PHONE.sub("", _LABELLED.sub("", line))
            if not re.sub(r"[\s\-•*:;,.()\u2013\u2014]", "", line):
                continue                      # the whole line was only a phone number: drop it
        lines.append(line)
    out = "\n".join(lines)
    for rx, rep in _DANGLING:
        out = rx.sub(rep, out)
    # a line that lost its phone may now end with a connector like "; " or "- "
    out = re.sub(r"[ \t]*[;,\-–—][ \t]*$", "", out, flags=re.M)
    return out.strip()
