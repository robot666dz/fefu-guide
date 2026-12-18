"""Text formatting for model answers (website + Telegram).

Problem this solves: the model sometimes answers with markdown tables, <br> tags and
**bold** markers. The website and Telegram do not render those the same way, so the
student saw raw "|---|", "<br>" and "**".

clean_md()  - normalises any answer to one simple markdown subset
              (**bold**, "-" bullets with 2-space nesting, "1." steps, "##" headings).
              Tables become bullet lists, <br> becomes a line break, HTML tags are removed.
tg_html()   - turns that subset into Telegram-safe HTML (balanced tags, escaped text).
tg_chunks() - splits a long answer into Telegram-sized parts at paragraph borders.
plain_text()- last-resort fallback: same text with every marker removed.
"""
import re

_BR = re.compile(r"\s*<\s*/?\s*br\s*/?\s*>\s*", re.I)
_SEP = re.compile(r"^\s*\|?\s*:?-{2,}:?\s*(\|\s*:?-{2,}:?\s*)*\|?\s*$")
_EMPTY = {"", "-", "\u2013", "\u2014", "n/a", "\u043d/\u0434"}


# ---------------------------------------------------------------- tables
def _cells(line):
    s = line.strip()
    if s.startswith("|"): s = s[1:]
    if s.endswith("|"): s = s[:-1]
    return [c.strip() for c in s.split("|")]


def _unbold(s):
    return re.sub(r"\*\*|__", "", s).strip()


def _cell_lines(c):
    out = []
    for part in _BR.split(c):
        part = re.sub(r"^\s*[-\u2022\u00b7]\s+", "", part).strip()
        if part: out.append(part)
    return out


def _table_to_list(rows):
    head, body = rows[0], rows[1:]
    out = []
    for r in body:
        r = r + [""] * (len(head) - len(r))
        title = _unbold(_BR.sub(" ", r[0]))
        rest = [(_unbold(head[i]) if i < len(head) else "", c) for i, c in enumerate(r) if i > 0]
        rest = [(h, c) for h, c in rest if _unbold(_BR.sub(" ", c)).lower() not in _EMPTY]
        if not title and rest:
            title = _unbold(_BR.sub(" ", rest[0][1])); rest = rest[1:]
        if not title: continue
        if not rest:
            out.append(f"- **{title}**"); continue
        if len(rest) == 1:
            lines = _cell_lines(rest[0][1])
            if len(lines) <= 1:
                out.append(f"- **{title}**: {lines[0] if lines else ''}")
            else:
                out.append(f"- **{title}**")
                out += [f"  - {x}" for x in lines]
            continue
        out.append(f"- **{title}**")
        for h, c in rest:
            lines = _cell_lines(c)
            label = f"{h}: " if h else ""
            if len(lines) <= 1:
                out.append(f"  - {label}{lines[0] if lines else ''}")
            else:
                out.append(f"  - {h}:" if h else "  -")
                out += [f"    - {x}" for x in lines]
    return out


def _convert_tables(text):
    lines, out, i = text.split("\n"), [], 0
    while i < len(lines):
        ln = lines[i]
        if "|" in ln and i + 1 < len(lines) and "|" in lines[i + 1] and _SEP.match(lines[i + 1]):
            rows = [_cells(ln)]
            i += 2
            while i < len(lines) and "|" in lines[i] and lines[i].strip():
                rows.append(_cells(lines[i])); i += 1
            out.append("")
            out += _table_to_list(rows)
            out.append("")
            continue
        out.append(ln); i += 1
    return "\n".join(out)


# ---------------------------------------------------------------- normalise
def clean_md(text):
    if not text: return text or ""
    t = str(text).replace("\r", "")
    t = _convert_tables(t)
    t = re.sub(r"</?\s*(b|strong)\s*>", "**", t, flags=re.I)
    t = re.sub(r"</?\s*(i|em)\s*>", "*", t, flags=re.I)
    t = re.sub(r"<\s*li\s*>", "\n- ", t, flags=re.I)
    t = re.sub(r"</?\s*(span|u)\b[^>]*>", "", t, flags=re.I)
    t = re.sub(r"</?\s*(p|div|ul|ol|li|h[1-6])\b[^>]*>", "\n", t, flags=re.I)
    t = _BR.sub("\n", t)
    lines = []
    for ln in t.split("\n"):
        s = ln.rstrip()
        if re.fullmatch(r"\s*([-*_])\1{2,}\s*", s): continue          # horizontal rules
        m = re.match(r"^(\s*)[\u2022\u00b7\u25aa\u25e6\u2023]\s*(.*)$", s)  # • bullets
        if m: s = f"{m.group(1)}- {m.group(2)}"
        else:
            m = re.match(r"^(\s*)\*\s+(.*)$", s)                         # * bullets
            if m: s = f"{m.group(1)}- {m.group(2)}"
        lines.append(s)
    t = "\n".join(lines)
    t = re.sub(r"\*\*\s*([^*\n]+?)\s*\*\*", r"**\1**", t)            # "** text **" -> "**text**"
    t = re.sub(r"\n{3,}", "\n\n", t)
    return t.strip()


def plain_text(md):
    t = clean_md(md)
    t = re.sub(r"\[([^\]\n]+)\]\((https?://[^\s)]+)\)", r"\1 (\2)", t)
    t = re.sub(r"\*\*|__|`", "", t)
    t = re.sub(r"^\s*#{1,6}\s*", "", t, flags=re.M)
    return t


# ---------------------------------------------------------------- telegram
def _esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


_TAG = re.compile(r"<(/?)(b|i|code|a)\b[^>]*>")


def _balanced(h):
    st = []
    for m in _TAG.finditer(h):
        if m.group(1):
            if not st or st.pop() != m.group(2): return False
        else:
            st.append(m.group(2))
    return not st


def _inline(s):
    keep = []

    def hold(h):
        keep.append(h); return f"\x00{len(keep) - 1}\x00"

    s = re.sub(r"`([^`\n]+)`", lambda m: hold("<code>" + _esc(m.group(1)) + "</code>"), s)
    s = re.sub(r"\[([^\]\n]+)\]\((https?://[^\s)]+)\)",
               lambda m: hold('<a href="%s">%s</a>' % (_esc(m.group(2)).replace('"', "&quot;"), _esc(_unbold(m.group(1))))), s)
    s = _esc(s)
    s = re.sub(r"\*\*(\S(?:.*?\S)?)\*\*", r"<b>\1</b>", s)
    s = re.sub(r"(^|[^\w*])\*([^\s*](?:[^*\n]*?[^\s*])?)\*(?![\w*])", r"\1<i>\2</i>", s)
    s = s.replace("**", "")
    return re.sub(r"\x00(\d+)\x00", lambda m: keep[int(m.group(1))], s)


def _line(s):
    h = _inline(s)
    return h if _balanced(h) else _esc(plain_text(s))


def tg_html(md):
    out = []
    for ln in clean_md(md).split("\n"):
        m = re.match(r"^\s*#{1,6}\s*(.+?)\s*#*\s*$", ln)
        if m:
            h = _inline(_unbold(m.group(1)))
            out.append(f"<b>{h}</b>" if _balanced(h) else _esc(_unbold(m.group(1)))); continue
        m = re.match(r"^(\s*)[-*]\s+(.*)$", ln)
        if m:
            d = len(m.group(1)) // 2
            out.append("\u00a0\u00a0" * d + ("\u2022 " if d == 0 else "\u25e6 ") + _line(m.group(2))); continue
        m = re.match(r"^(\s*)(\d+[.)])\s+(.*)$", ln)
        if m:
            out.append("\u00a0\u00a0" * (len(m.group(1)) // 2) + m.group(2) + " " + _line(m.group(3))); continue
        out.append(_line(ln.strip()) if ln.strip() else "")
    return re.sub(r"\n{3,}", "\n\n", "\n".join(out)).strip()


def _split_long(p, n):
    out, cur = [], ""
    for ln in p.split("\n"):
        while len(ln) > n:
            cut = ln.rfind(" ", 0, n); cut = cut if cut > n // 2 else n
            if cur: out.append(cur); cur = ""
            out.append(ln[:cut]); ln = ln[cut:].lstrip()
        if cur and len(cur) + 1 + len(ln) > n: out.append(cur); cur = ln
        else: cur = (cur + "\n" + ln) if cur else ln
    if cur: out.append(cur)
    return out


def tg_chunks(text, n=3000):
    """Split by paragraphs BEFORE conversion (HTML tags add length; Telegram limit is 4096)."""
    t = clean_md(text); out, cur = [], ""
    for para in re.split(r"\n{2,}", t):
        for p in ([para] if len(para) <= n else _split_long(para, n)):
            if cur and len(cur) + 2 + len(p) > n: out.append(cur); cur = p
            else: cur = (cur + "\n\n" + p) if cur else p
    if cur: out.append(cur)
    return out or [""]
