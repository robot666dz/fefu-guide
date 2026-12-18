"""Queue platform: daily QR codes, tickets, priority, calling, display state, notifications, re-issue for no-shows.
The queue works WITHOUT any LLM / Telegram: the bot, the web pages and the TV display only read the state.
Events are written to OUTBOX and delivered by the Telegram layer (it inserts a message into the conversation for web students).
"""
import base64, datetime, hashlib, hmac, json, re, secrets, threading, time
import config as C
import qrgen
from db import q, rows, one, kv, kv_set, kv_json, now, LOCK
from n2w import ru_num, en_num

PRIORITIES = ("normal", "urgent")
ACTIVE = ("pending", "waiting", "called", "serving")
STATUSES = ("pending", "waiting", "called", "serving", "done", "no_show", "reissued", "cancelled")
STATUS_RU = {"pending": "ждёт проверки", "waiting": "ожидает", "called": "вызван", "serving": "на приёме", "done": "обслужен", "no_show": "не пришёл", "reissued": "перенесён", "cancelled": "отменён"}
STATUS_EN = {"pending": "awaiting verification", "waiting": "waiting", "called": "called", "serving": "at the desk", "done": "done", "no_show": "no-show", "reissued": "re-issued", "cancelled": "cancelled"}

FIELD_DEFS = {
    "passport": (40, "Номер паспорта"), "birth_date": (10, "Дата рождения"), "country": (48, "Страна"),
    "student_id": (30, "Студенческий билет"), "group": (30, "Группа"), "purpose": (200, "Цель визита"),
    "arrival": (10, "Дата приезда"), "visa_until": (10, "Виза до"), "registration_until": (10, "Регистрация до"),
    "comment": (600, "Комментарий"), "phone": (40, "Телефон"), "email": (80, "E-mail"),
}


def today():
    return C.today_local()


def _d(s=None):
    if isinstance(s, datetime.date): return s
    if s in (None, "", "today"): return today()
    if s == "tomorrow": return today() + datetime.timedelta(days=1)
    s = str(s).strip()
    for fmt in ("%Y-%m-%d", "%d.%m.%Y", "%d/%m/%Y"):
        try: return datetime.datetime.strptime(s, fmt).date()
        except ValueError: pass
    return None


# ------------------------------------------------------------------ settings / secret
def settings():
    s = dict(C.QUEUE_DEFAULTS)
    saved = kv_json("queue_settings", {})
    # Remove deprecated remote TTS settings from databases created by older releases.
    legacy = {"tts_engine", "neural_voice_ru", "neural_voice_en"}
    if any(k in saved for k in legacy):
        saved = {k: v for k, v in saved.items() if k not in legacy}
        kv_set("queue_settings", saved)
    s.update(saved)
    try:
        s["desks"] = max(1, min(20, int(s.get("desks", 1))))
        s["capacity"] = max(0, min(10000, int(s.get("capacity", 80))))
        s["avg_minutes"] = max(1, min(120, int(s.get("avg_minutes", 5))))
    except (TypeError, ValueError):
        s.update(C.QUEUE_DEFAULTS)
    return s


def set_settings(d):
    if not isinstance(d, dict): raise ValueError("settings must be an object")
    cur = settings()
    for k, v in d.items():
        if k not in C.QUEUE_DEFAULTS: continue
        cur[k] = v
    if isinstance(cur.get("volume"), (int, float)): cur["volume"] = max(0.0, min(1.0, float(cur["volume"])))
    if isinstance(cur.get("rate"), (int, float)): cur["rate"] = max(0.8, min(1.2, float(cur["rate"])))
    if isinstance(cur.get("repeat"), (int, float)): cur["repeat"] = max(1, min(3, int(cur["repeat"])))
    if isinstance(cur.get("pitch"), (int, float)): cur["pitch"] = max(0.85, min(1.15, float(cur["pitch"])))
    for k in ("voice_ru", "voice_en"): cur[k] = str(cur.get(k) or "")[:120]
    kv_set("queue_settings", cur)
    return settings()


def _secret():
    if C.QUEUE_SECRET: return C.QUEUE_SECRET
    s = kv("qr_secret")
    if not s:
        s = secrets.token_hex(32); kv_set("qr_secret", s)
    return s


def daily_code(d=None):
    d = _d(d) or today()
    ep = kv("qr_epoch", "0")
    h = hmac.new(_secret().encode(), f"{d.isoformat()}|{ep}".encode(), hashlib.sha256).digest()
    return base64.b32encode(h).decode()[:8]


def check_code(code, d=None):
    code = re.sub(r"[^A-Za-z0-9]", "", str(code or "")).upper()
    if not code: return False
    return hmac.compare_digest(code, daily_code(d))


def rotate_qr():
    kv_set("qr_epoch", str(int(kv("qr_epoch", "0")) + 1))
    return daily_code()


def qr_url(code=None, base=None):
    code = code or daily_code()
    if C.TELEGRAM_BOT_TOKEN:
        return f"https://t.me/{C.TELEGRAM_BOT_USERNAME}?start=q{code}"
    # Without the bot token the QR opens the web entry page /q (it explains that booking needs the bot).
    return (C.PUBLIC_BASE_URL or base or "").rstrip("/") + f"/q?c={code}"


def bot_link(code):
    """Deep link into the student bot for a valid daily code, or None when the bot is not configured."""
    if not C.TELEGRAM_BOT_TOKEN: return None
    if not re.fullmatch(r"[A-Za-z0-9_]{5,32}", C.TELEGRAM_BOT_USERNAME or ""): return None
    return f"https://t.me/{C.TELEGRAM_BOT_USERNAME}?start=q{code}"


def qr_svg(base=None, code=None, scale=10):
    return qrgen.qr_svg(qr_url(code, base), scale=scale)


def public_url(path=""):
    return (C.PUBLIC_BASE_URL + path) if C.PUBLIC_BASE_URL else ""


# ------------------------------------------------------------------ names
_NAME_OK = re.compile(r"^[А-Яа-яЁё][А-Яа-яЁё\- ]*$")


def clean_name(s):
    s = re.sub(r"[\u0000-\u001f\u200b-\u200f\u202a-\u202e]", "", str(s or ""))
    s = re.sub(r"\s+", " ", s.replace("ё", "ё")).strip(" .'\"«»")
    return s[:100]


def validate_name(s):
    """-> (ok, cleaned, reason). Russian full name: 2-5 words, only Cyrillic letters, hyphen and space."""
    s = clean_name(s)
    if not s: return False, s, "empty"
    if re.search(r"\d", s): return False, s, "digits"
    if re.search(r"[A-Za-z]", s): return False, s, "latin"
    words = [w for w in re.split(r"[\s\-]+", s) if w]
    if len(words) < 2: return False, s, "short"
    if len(words) > 5 or len(s) > 80: return False, s, "long"
    if not all(_NAME_OK.match(w) for w in words): return False, s, "letters"
    if not all(2 <= len(w) <= 30 for w in words): return False, s, "letters"
    return True, s, ""


_TR = [("shch", "щ"), ("sch", "щ"), ("sh", "ш"), ("ch", "ч"), ("zh", "ж"), ("kh", "х"), ("ts", "ц"), ("yu", "ю"), ("ya", "я"), ("yo", "ё"),
       ("iy", "ий"), ("yy", "ый"), ("ay", "ай"), ("ey", "ей"), ("oy", "ой"), ("uy", "уй"), ("ay", "ай"), ("ia", "ия"), ("y", "ы"),
       ("a", "а"), ("b", "б"), ("v", "в"), ("h", "х"), ("g", "г"), ("d", "д"), ("e", "е"), ("z", "з"), ("i", "и"), ("j", "й"), ("k", "к"), ("l", "л"),
       ("m", "м"), ("n", "н"), ("o", "о"), ("p", "п"), ("r", "р"), ("s", "с"), ("t", "т"), ("u", "у"), ("f", "ф"), ("x", "кс"), ("c", "к"), ("q", "к"), ("w", "в")]


def transliterate(s):
    """Approximate Latin -> Cyrillic (only a hint for the student; the student or the admin can correct it)."""
    s = clean_name(s)
    out = []
    for word in s.split(" "):
        w = word.lower()
        if len(w) >= 2 and w[-1] == "y" and w[-2] not in "aeiouy":
            pre = {"r": "ri", "t": "ti", "n": "ni", "l": "li", "s": "si", "v": "vi", "m": "mi", "d": "di", "k": "ki", "g": "gi", "p": "pi", "f": "fi", "z": "zi", "b": "bi", "c": "si", "h": "hi"}.get(w[-2])
            if pre: w = w[:-2] + pre + "y"
        res = ""; i = 0
        while i < len(w):
            ch = w[i]
            if ch == "-" or not ch.isalpha():
                res += ch; i += 1; continue
            for a, b in _TR:
                if w.startswith(a, i):
                    res += b; i += len(a); break
            else:
                res += ch; i += 1
        out.append(res.capitalize())
    return " ".join(out)


# ------------------------------------------------------------------ tickets
def _mk_token():
    return secrets.token_urlsafe(18)


def _seq_for(d):
    r = one("select max(seq) m from q_ticket where qdate=?", d.isoformat())
    return (r["m"] or 0) + 1.0 if r and r["m"] is not None else 1.0


def _no_for(d):
    r = one("select max(no) m from q_ticket where qdate=?", d.isoformat())
    return (r["m"] or 0) + 1


def count_for(d, exclude=None):
    sql = "select count(*) n from q_ticket where qdate=? and status!='cancelled'"
    args = [d.isoformat()]
    if exclude is not None:
        sql += " and id!=?"; args.append(int(exclude))
    return one(sql, *args)["n"]


def get_ticket(tid):
    t = one("select * from q_ticket where id=?", int(tid)) if str(tid).isdigit() or isinstance(tid, int) else None
    return _with_display_no(t) if t else None


def get_by_token(token):
    t = one("select * from q_ticket where token=?", str(token or "")) if token else None
    return _with_display_no(t) if t else None


def display_no(no, priority="normal"):
    """Human-facing queue number: О-<n> for regular, С-<n> for urgent."""
    if not int(no): return "—"   # not verified yet: no number
    prefix = "С" if priority == "urgent" else "О"
    return f"{prefix}-{int(no)}"


def _with_display_no(ticket):
    t = dict(ticket)
    t["display_no"] = display_no(t["no"], t.get("priority"))
    return t


def active_ticket(conv, d=None):
    d = _d(d) or today()
    return one("select * from q_ticket where conv=? and qdate=? and status in ('pending','waiting','called','serving')", conv, d.isoformat())


def tickets_for_conv(conv, limit=10):
    return [_with_display_no(t) for t in rows("select * from q_ticket where conv=? order by id desc limit ?", conv, limit)]


def create_ticket(conv, name, lang="ru", code=None, priority="normal", qdate=None, fields=None, channel=None, ext=None,
                  source="qr", by_admin=False, phone=None, email=None, note=None, old=None, force_pending=False):
    """Create a ticket. Returns dict(ok, reason, ticket). Emits 'created' for today's tickets."""
    if qdate not in (None, "", "today") and _d(qdate) is None:
        return dict(ok=False, reason="bad_date")
    d = _d(qdate) or today()
    st = settings()
    if not by_admin:
        if not check_code(code): return dict(ok=False, reason="bad_code")
        if not st.get("accept_new", True): return dict(ok=False, reason="closed")
        if d < today(): return dict(ok=False, reason="past")
    ok, nm, why = validate_name(name)
    if not ok: return dict(ok=False, reason="name", why=why)
    if conv is not None and not old:
        a = active_ticket(conv, d)
        if a: return dict(ok=False, reason="exists", ticket=a)
    if st.get("capacity", 0) and count_for(d) >= int(st["capacity"]):
        return dict(ok=False, reason="full")
    if priority not in PRIORITIES: priority = "normal"
    c = one("select channel, ext from conv where id=?", conv) if conv is not None else None
    channel = channel or (c["channel"] if c else "web")
    ext = ext or (c["ext"] if c else "")
    fld = dict(fields or {})
    if phone: fld.setdefault("phone", str(phone)[:40])
    if email: fld.setdefault("email", str(email)[:80])
    # Telegram QR sign-ups always require staff verification, even if the optional
    # approval setting is disabled for web registrations.
    pending = bool(force_pending) or (not by_admin and (channel == "telegram" and source == "qr" or bool(st.get("require_approval", True))))
    no, seq = (0, 0) if pending else (_no_for(d), _seq_for(d))
    tok = _mk_token()
    tid = q("""insert into q_ticket(token,conv,channel,ext,name,lang,phone,email,no,qdate,priority,status,seq,created,fields,code,reissued_from,note,version)
               values(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,0)""",
            tok, conv, channel, ext, nm, lang or "ru", phone, email, no, d.isoformat(), priority, "pending" if pending else "waiting", seq, now(),
            json.dumps(fld, ensure_ascii=False), (code or "")[:16], old, note).lastrowid
    t = get_ticket(tid)
    log(tid, "created" if not old else "reissued", f"{nm} · no {no} · {d}")
    if pending: emit("pending", t)
    elif old: emit("reissued", t, old=old)
    elif d == today(): emit("created", t)
    else: emit("future", t)
    return dict(ok=True, ticket=t)


def approve(tid):
    """Staff verified a QR request: issue the number and put it into the queue."""
    with LOCK:
        t = get_ticket(tid)
        if not t or t["status"] != "pending": return dict(ok=False, reason="status")
        d = max(_d(t["qdate"]), today())
        if settings().get("capacity", 0) and count_for(d, exclude=t["id"]) >= int(settings()["capacity"]):
            return dict(ok=False, reason="full")
        q("update q_ticket set status='waiting', qdate=?, no=?, seq=?, version=coalesce(version,0)+1 where id=?",
          d.isoformat(), _no_for(d), _seq_for(d), t["id"])
    t = get_ticket(tid); log(t["id"], "approved", f"no {t['no']}")
    emit("created" if d == today() else "future", t)
    return dict(ok=True, ticket=t)


def reject(tid, reason=""):
    t = get_ticket(tid)
    if not t or t["status"] != "pending": return dict(ok=False, reason="status")
    q("update q_ticket set status='cancelled', done_at=?, version=coalesce(version,0)+1 where id=?", now(), t["id"])
    log(t["id"], "rejected", reason); t = get_ticket(tid)
    emit("rejected", t, why=str(reason)[:300])
    return dict(ok=True, ticket=t)


def update_ticket(tid, data, by="admin"):
    t = get_ticket(tid)
    if not t: return None
    st = data if isinstance(data, dict) else {}
    sets, vals = [], []
    for k, v in st.items():
        if k == "name":
            ok, nm, why = validate_name(v)
            if not ok: return dict(ok=False, reason="name")
            sets.append("name=?"); vals.append(nm)
        elif k == "lang":
            import texts as TX
            nl = TX.norm_lang(v)
            if nl: sets.append("lang=?"); vals.append(nl)
        elif k in ("phone", "email"):
            sets.append(f"{k}=?"); vals.append(str(v or "")[:80])
        elif k == "priority" and v in PRIORITIES:
            sets.append("priority=?"); vals.append(v)
        elif k == "note":
            sets.append("note=?"); vals.append(str(v or "")[:300])
        elif k == "qdate" and t["status"] == "pending":
            d = _d(v)
            if not d: return dict(ok=False, reason="bad_date")
            if d < today(): return dict(ok=False, reason="past")
            cap = int(settings().get("capacity", 0) or 0)
            if cap and count_for(d, exclude=tid) >= cap: return dict(ok=False, reason="full")
            sets.append("qdate=?"); vals.append(d.isoformat())
        elif k == "fields" and isinstance(v, dict):
            f = dict(json.loads(t["fields"] or "{}"))
            for fk, fv in v.items():
                if fk == "tags":
                    if isinstance(fv, list): f["tags"] = [str(x).strip()[:24] for x in fv if str(x).strip()][:8]
                elif fk in FIELD_DEFS:
                    f[fk] = str(fv or "")[:FIELD_DEFS[fk][0]]
            sets.append("fields=?"); vals.append(json.dumps(f, ensure_ascii=False))
    if not sets: return dict(ok=True, ticket=t)
    sets.append("version=coalesce(version,0)+1"); vals.append(tid)
    q(f"update q_ticket set {', '.join(sets)} where id=?", *vals)
    log(tid, "updated", ",".join(k for k in st if k not in ("fields",)))
    return dict(ok=True, ticket=get_ticket(tid))


def log(tid, kind, detail=""):
    q("insert into q_event(ts,ticket,kind,detail) values(?,?,?,?)", now(), tid, kind, str(detail)[:200])


# ------------------------------------------------------------------ ordering
def waiting_list(d=None, urgent_first=True):
    d = _d(d) or today()
    w = rows("select * from q_ticket where qdate=? and status='waiting'", d.isoformat())
    w.sort(key=lambda t: ((0 if (t["priority"] == "urgent") == urgent_first else 1) if urgent_first else 0, t["seq"] or 0))
    return w


def ahead_of(t):
    if not t or t["status"] != "waiting": return None
    w = waiting_list(t["qdate"])
    for i, x in enumerate(w):
        if x["id"] == t["id"]: return i
    return None


def est_minutes(ahead, d=None):
    """Estimate wait in minutes for a ticket that has `ahead` people in front.
    Accounts for: desks, currently serving/called people, avg minutes per person,
    and remaining working time of the day (does not promise times after work_to).
    """
    st = settings()
    desks = max(1, int(st.get("desks", 1) or 1))
    avg = max(1, int(st.get("avg_minutes", 5) or 5))
    ahead = max(0, int(ahead or 0))
    # People already at the desks (called + serving) still consume time before
    # the waiting line advances. Treat each as roughly one avg slot.
    active = len(called_list(d))
    # Effective people the student must wait for: those ahead in queue + active slots.
    units = (ahead + active) / desks
    # Small positive bias so estimates are not overly optimistic when queue is non-empty.
    if units > 0:
        units += 0.35
    minutes = int(units * avg)
    # Clamp to remaining working time when we know the schedule.
    try:
        from_s = str(st.get("work_from") or "09:00")
        to_s = str(st.get("work_to") or "18:00")
        now_local = C.now_local()
        hh, mm = [int(x) for x in from_s.split(":")[:2]]
        th, tm = [int(x) for x in to_s.split(":")[:2]]
        start = now_local.replace(hour=hh, minute=mm, second=0, microsecond=0)
        end = now_local.replace(hour=th, minute=tm, second=0, microsecond=0)
        if end <= start:
            end = end + datetime.timedelta(days=1)
        remaining = max(0, int((end - now_local).total_seconds() // 60))
        # If still before opening, add time until open.
        if now_local < start:
            minutes += int((start - now_local).total_seconds() // 60)
        # Do not promise more than the remaining day window.
        if remaining > 0:
            minutes = min(minutes, remaining)
    except Exception:
        pass
    return max(0, minutes)


def called_list(d=None):
    d = _d(d) or today()
    return rows("select * from q_ticket where qdate=? and status in ('called','serving') order by called_at, id", d.isoformat())


def move(tid, where):
    t = get_ticket(tid)
    if not t or t["status"] != "waiting": return False
    w = [x for x in waiting_list(t["qdate"]) if x["priority"] == t["priority"]]
    i = next((k for k, x in enumerate(w) if x["id"] == t["id"]), None)
    if i is None: return False
    if where == "top" and i > 0:
        q("update q_ticket set seq=? where id=?", w[0]["seq"] - 1.0, t["id"])
    elif where == "bottom" and i < len(w) - 1:
        q("update q_ticket set seq=? where id=?", w[-1]["seq"] + 1.0, t["id"])
    elif where == "up" and i > 0:
        q("update q_ticket set seq=? where id=?", w[i - 1]["seq"], t["id"]); q("update q_ticket set seq=? where id=?", t["seq"], w[i - 1]["id"])
    elif where == "down" and i < len(w) - 1:
        q("update q_ticket set seq=? where id=?", w[i + 1]["seq"], t["id"]); q("update q_ticket set seq=? where id=?", t["seq"], w[i + 1]["id"])
    log(tid, "moved", where)
    return True


# ------------------------------------------------------------------ calling
def _announce(kind, t, desk, ts=None):
    d = desk if desk is not None else 0
    no = t["no"]
    return q("insert into q_announce(ts,kind,no,desk,urgent,extra) values(?,?,?,?,?,?)",
             ts or now(), kind, no, d, 1 if t["priority"] == "urgent" else 0, json.dumps({"tid": t["id"]}, ensure_ascii=False)).lastrowid


def call_next(desk=1, by="admin"):
    w = [t for t in waiting_list() if t["status"] == "waiting"]
    if not w: return None
    return call_ticket(w[0]["id"], desk, by)


def call_ticket(tid, desk=1, by="admin"):
    t = get_ticket(tid)
    if not t: return None
    if t["status"] not in ("waiting", "no_show", "called"): return None
    desk = int(desk or 1)
    if t["status"] == "called":
        q("update q_ticket set called_at=?, desk=?, version=coalesce(version,0)+1 where id=?", now(), desk, tid)
        _announce("recall", t, desk); log(tid, "recalled", f"desk {desk}")
        emit("recall", get_ticket(tid))
        return get_ticket(tid)
    q("update q_ticket set status='called', called_at=?, desk=?, version=coalesce(version,0)+1 where id=?", now(), desk, tid)
    _announce("call", t, desk); log(tid, "called", f"desk {desk}")
    # Immediately enter serving so staff only needs the single "Завершить" action
    # (the separate "Начать приём" button was removed from the UI).
    serve(tid)
    emit("called", get_ticket(tid))
    return get_ticket(tid)


def serve(tid):
    t = get_ticket(tid)
    if not t or t["status"] not in ("called", "serving"): return False
    q("update q_ticket set status='serving', served_at=coalesce(served_at,?) where id=?", now(), tid)
    log(tid, "serving"); return True


def finish(tid):
    t = get_ticket(tid)
    if not t or t["status"] in ("pending", "done", "cancelled", "reissued"): return False
    q("update q_ticket set status='done', done_at=? where id=?", now(), tid)
    log(tid, "done")
    return True


def cancel(tid):
    """Soft-cancel an active ticket. Keep the complete ticket and event history."""
    t = get_ticket(tid)
    if not t or t["status"] not in ACTIVE: return False
    q("update q_ticket set status='cancelled', done_at=?, version=coalesce(version,0)+1 where id=?", now(), tid)
    log(tid, "cancelled", "soft-cancelled by staff")
    emit("cancelled", get_ticket(tid)); return True


def noshow(tid, by="admin"):
    t = get_ticket(tid)
    if not t or t["status"] not in ("called", "serving"): return dict(ok=False, reason="status")
    if t["priority"] == "urgent":
        q("update q_ticket set status='waiting', called_at=null, desk=null, noshow_count=coalesce(noshow_count,0)+1, version=coalesce(version,0)+1 where id=?", tid)
        log(tid, "no_show_urgent")
        t = get_ticket(tid); emit("noshow_urgent", t)
        return dict(ok=True, ticket=t, urgent=True)
    q("update q_ticket set status='no_show', noshow_count=coalesce(noshow_count,0)+1, version=coalesce(version,0)+1 where id=?", tid)
    log(tid, "no_show")
    t = get_ticket(tid); emit("noshow_prompt", t)
    return dict(ok=True, ticket=t, urgent=False)


def reissue(tid, qdate, by="admin", code=None):
    t = get_ticket(tid)
    if not t: return dict(ok=False, reason="not_found")
    if t["status"] == "pending": return dict(ok=False, reason="status")
    d = _d(qdate)
    if not d: return dict(ok=False, reason="bad_date")
    if d < today() and by != "admin": return dict(ok=False, reason="past")
    st = settings()
    if st.get("capacity", 0) and count_for(d) >= int(st["capacity"]):
        return dict(ok=False, reason="full")
    if d < today(): return dict(ok=False, reason="past")
    r = create_ticket(t["conv"], t["name"], t["lang"] or "ru", qdate=d, priority="normal", fields=json.loads(t["fields"] or "{}"),
                      channel=t["channel"], ext=t["ext"], phone=t["phone"], email=t["email"], by_admin=True, old=t["id"], note="re-issued after no-show")
    if not r.get("ok"): return r
    q("update q_ticket set status='reissued', reissued_to=?, done_at=? where id=?", r["ticket"]["id"], now(), tid)
    log(tid, "reissued_to", str(r["ticket"]["id"]))
    r["old"] = get_ticket(tid)
    return r


def postpone(tid, qdate, by="admin"):
    """Staff moves a waiting/called/no-show ticket to another day: a new number is issued for that day."""
    t = get_ticket(tid)
    if not t or t["status"] in ("done", "cancelled", "reissued"): return dict(ok=False, reason="status")
    return reissue(tid, qdate, by=by)


def set_priority(tid, p):
    if p not in PRIORITIES: return False
    t = get_ticket(tid)
    if not t: return False
    q("update q_ticket set priority=?, version=coalesce(version,0)+1 where id=?", p, tid); log(tid, "priority", p)
    return True


# ------------------------------------------------------------------ events / notifications
OUTBOX = []
_OUT_LOCK = threading.Lock()


def emit(kind, t, **data):
    with _OUT_LOCK: OUTBOX.append(dict(kind=kind, ticket=t, data=data, ts=time.time()))


def drain():
    with _OUT_LOCK:
        out = list(OUTBOX); OUTBOX.clear()
    return out


def tick():
    """Position updates (when < QUEUE_NOTIFY_AHEAD ahead), reminders for no-shows, auto no-show. Call every ~20 s."""
    d = today().isoformat(); thr = int(C.QUEUE_NOTIFY_AHEAD); gap = int(C.QUEUE_NOTIFY_MIN_GAP); st = settings()
    for t in rows("select * from q_ticket where qdate=? and status='waiting'", d):
        a = ahead_of(t)
        if a is None or a <= 0: continue
        if a > thr: continue
        if t["last_notice_ahead"] == a: continue
        if now() - (t["last_notice_ts"] or 0) < gap and a > 2: continue
        q("update q_ticket set last_notice_ahead=?, last_notice_ts=? where id=?", a, now(), t["id"])
        emit("next" if a == 1 else "ahead", get_ticket(t["id"]), ahead=a, minutes=est_minutes(a))
    for t in rows("select * from q_ticket where status='no_show' and coalesce(reminded,0)=0 and qdate=?", d):
        if now() - (t["called_at"] or t["created"] or 0) > int(C.QUEUE_REMIND_MIN) * 60 and not _ns_answered(t["id"]):
            q("update q_ticket set reminded=1 where id=?", t["id"])
            emit("remind_noshow", get_ticket(t["id"]))
    if st.get("auto_noshow"):
        for t in rows("select * from q_ticket where qdate=? and status='called' and called_at<?", d, now() - int(st.get("auto_noshow_min", 10)) * 60):
            noshow(t["id"], by="auto")


def _ns_answered(tid):
    """Has the student already answered the no-show question? (state is kept in kv: ns<cid>)"""
    t = get_ticket(tid)
    if not t: return False
    s = kv_json(f"qn{t['conv']}", {})
    return bool(s) and s.get("tid") == tid


# ------------------------------------------------------------------ notices (texts for students)
def _L(d, lang):
    return d.get(lang) or d.get("en")


NOTICE = {
 "pending": {
    "ru": "🕓 Заявка отправлена. Дождитесь подтверждения сотрудника и подойдите в офис для студентов {office} с документами. Номер появится только после проверки.",
    "en": "🕓 Request sent. Please wait for staff confirmation and visit the Student Office ({office}) with your documents. Your queue number will appear only after verification.",
    "zh": "🕓 申请已提交。请到 {office} 向工作人员出示证件，核对后您将获得号码。",
    "ar": "🕓 تم إرسال طلبك. انتظر تأكيد الموظف وتوجّه إلى مكتب شؤون الطلاب ({office}) مع وثائقك. لن يظهر رقم الطابور إلا بعد التحقق."},
 "rejected": {
    "ru": "❌ Заявка не подтверждена. Обратитесь в кабинет {office}.{why}",
    "en": "❌ Your request was not approved. Please ask at {office}.{why}",
    "zh": "❌ 您的申请未通过。请到 {office} 咨询。{why}",
    "ar": "❌ لم تتم الموافقة على طلبك. راجع المكتب {office}.{why}"},
 "future": {
    "ru": "✅ Ваша запись в очередь «{service}»: **{date}**, номер **{no}**. Кабинет {office}.{link_part}",
    "en": "✅ Your queue booking for {service}: **{date}**, number **{no}**. Office {office}.{link_part}",
    "zh": "✅ 您的排队登记（{service}）：**{date}**，号码 **{no}**。办公室 {office}。{link_part}",
    "ar": "✅ حجزك في طابور {service}: **{date}**، الرقم **{no}**. المكتب {office}.{link_part}"},
 "created": {
    "ru": "✅ Вы записаны в очередь «{service}».\nВаш номер: **{no}**.\nПеред вами: **{ahead}** чел.\nОжидание: около {minutes} мин.\nКабинет: {office}.\n\nЯ напишу, когда перед вами останется меньше {thr} человек, и когда вас вызовут.{link_part}",
    "en": "✅ You are in the queue for {service}.\nYour number: **{no}**.\nPeople ahead of you: **{ahead}**.\nEstimated wait: about {minutes} min.\nOffice: {office}.\n\nI will message you when fewer than {thr} people are ahead of you and when you are called.{link_part}",
    "zh": "✅ 您已成功排队（{service}）。\n您的号码：**{no}**。\n前面还有：**{ahead}** 人。\n预计等待约 {minutes} 分钟。\n办公室：{office}。\n\n当前面少于 {thr} 人以及轮到您时，我会通知您。{link_part}",
    "ar": "✅ تم تسجيلك في طابور {service}.\nرقمك: **{no}**.\nأمامك: **{ahead}** أشخاص.\nالانتظار المتوقع: حوالي {minutes} دقيقة.\nالمكتب: {office}.\n\nسأكتب لك عندما يصبح أمامك أقل من {thr} أشخاص وعندما يأتي دورك.{link_part}"},
 "ahead": {
    "ru": "🔔 Номер **{no}**: перед вами осталось **{ahead}** чел. Примерно {minutes} мин. Оставайтесь рядом с кабинетом {office}.",
    "en": "🔔 Number **{no}**: **{ahead}** people ahead of you. About {minutes} min. Please stay near {office}.",
    "zh": "🔔 号码 **{no}**：前面还有 **{ahead}** 人，约 {minutes} 分钟。请留在 {office} 附近。",
    "ar": "🔔 رقم **{no}**: أمامك **{ahead}** أشخاص، حوالي {minutes} دقيقة. ابقَ قرب {office}."},
 "next": {
    "ru": "⏳ Вы следующий! Номер **{no}**. Подойдите к кабинету {office}, вас сейчас вызовут.",
    "en": "⏳ You are next! Number **{no}**. Please come to {office}; you will be called now.",
    "zh": "⏳ 下一位就是您！号码 **{no}**。请到 {office}，马上会叫您。",
    "ar": "⏳ أنت التالي! رقم **{no}**. تفضّل بالحضور إلى {office}، سيتم نداؤك الآن."},
 "called": {
    "ru": "🔔 **ВАС ВЫЗЫВАЮТ!** Номер **{no}** — окно **{desk}**. Подойдите к кабинету {office}.",
    "en": "🔔 **YOU ARE BEING CALLED!** Number **{no}** — window **{desk}**. Please come to {office}.",
    "zh": "🔔 **正在叫您！** 号码 **{no}**，窗口 **{desk}**。请到 {office}。",
    "ar": "🔔 **يتم نداؤك الآن!** الرقم **{no}** — النافذة **{desk}**. تفضّل بالحضور إلى {office}."},
 "recall": {
    "ru": "🔔 Повторный вызов: номер **{no}**, окно **{desk}**. Кабинет {office}.",
    "en": "🔔 Calling again: number **{no}**, window **{desk}**. Office {office}.",
    "zh": "🔔 再次呼叫：号码 **{no}**，窗口 **{desk}**。办公室 {office}。",
    "ar": "🔔 نداء مرة أخرى: الرقم **{no}**، النافذة **{desk}**. المكتب {office}."},
 "noshow_prompt": {
    "ru": "❌ Вас вызвали, но вы не подошли.\nХотите новое место в очереди? Если вы не ответите, запись не будет сохранена.\nВыберите: сегодня, завтра или другая дата.",
    "en": "❌ You were called but did not come.\nDo you want a new place in the queue? If you do not answer, your place will not be kept.\nChoose: today, tomorrow or another date.",
    "zh": "❌ 叫号时您没有到。\n需要重新排队吗？如果您不回复，您的号码将不会保留。\n请选择：今天、明天或其他日期。",
    "ar": "❌ تم نداؤك ولم تحضر.\nهل تريد مكاناً جديداً في الطابور؟ إذا لم تردّ فلن يُحفظ مكانك.\nاختر: اليوم، غداً، أو تاريخاً آخر."},
 "noshow_urgent": {
    "ru": "⚠️ Вас вызвали, но вы не подошли. Ваш номер **{no}** остаётся в очереди как срочный. Пожалуйста, подойдите к кабинету {office}.",
    "en": "⚠️ You were called but did not come. Your number **{no}** stays in the queue as urgent. Please come to {office}.",
    "zh": "⚠️ 叫号时您没有到。您的号码 **{no}** 作为紧急号保留在队列中。请到 {office}。",
    "ar": "⚠️ تم نداؤك ولم تحضر. رقمك **{no}** يبقى في الطابور كحالة عاجلة. تفضّل بالحضور إلى {office}."},
 "reissued": {
    "ru": "🔁 Ваш номер был изменён: вы не подошли, когда вас вызвали.\nНовая запись: **{date}**, номер **{no}**. Кабинет {office}.{link_part}",
    "en": "🔁 Your number was changed: you did not come when you were called.\nNew booking: **{date}**, number **{no}**. Office {office}.{link_part}",
    "zh": "🔁 您的号码已更改：叫号时您没有到。\n新的预约：**{date}**，号码 **{no}**。办公室 {office}。{link_part}",
    "ar": "🔁 تم تغيير رقمك: لم تحضر عند ندائك.\nموعد جديد: **{date}**، الرقم **{no}**. المكتب {office}.{link_part}"},
 "remind_noshow": {
    "ru": "⏰ Напоминание: вы были вызваны, но не подошли. Если хотите новое место, ответьте кнопкой ниже.",
    "en": "⏰ Reminder: you were called but did not come. If you want a new place, use the buttons below.",
    "zh": "⏰ 提醒：叫号时您没有到。如需重新排队，请点击下方按钮。",
    "ar": "⏰ تذكير: تم نداؤك ولم تحضر. إذا أردت مكاناً جديداً فاضغط على الأزرار أدناه."},
 "done": {
    "ru": "✅ Ваш визит завершён. Спасибо!", "en": "✅ Your visit is finished. Thank you!", "zh": "✅ 您的办理已结束，谢谢！", "ar": "✅ انتهت زيارتك. شكراً!"},
 "cancelled": {
    "ru": "Ваша запись в очередь отменена сотрудником.", "en": "Your queue booking was cancelled by the staff.", "zh": "工作人员已取消您的排队。", "ar": "تم إلغاء حجزك في الطابور من قبل الموظف."},
}
BTN = {
    "ru": {"today": "Сегодня", "tomorrow": "Завтра", "other": "Другая дата", "status": "Мой номер", "ticket": "Открыть мою запись", "ok": "Всё верно", "fix": "Изменить имя", "ru": "Русский", "en": "English", "zh": "中文", "ar": "العربية"},
    "en": {"today": "Today", "tomorrow": "Tomorrow", "other": "Another date", "status": "My number", "ticket": "Open my booking", "ok": "Correct", "fix": "Change the name", "ru": "Russian", "en": "English", "zh": "中文", "ar": "العربية"},
    "zh": {"today": "今天", "tomorrow": "明天", "other": "其他日期", "status": "我的号码", "ticket": "查看我的排队", "ok": "正确", "fix": "修改姓名", "ru": "Русский", "en": "English", "zh": "中文", "ar": "العربية"},
    "ar": {"today": "اليوم", "tomorrow": "غداً", "other": "تاريخ آخر", "status": "رقمي", "ticket": "فتح حجزي", "ok": "صحيح", "fix": "تعديل الاسم", "ru": "Русский", "en": "English", "zh": "中文", "ar": "العربية"},
}


def B(lang, key):
    return (BTN.get(lang) or BTN["en"]).get(key, BTN["en"].get(key, key))


def fmt_date(d, lang):
    try:
        dd = _d(d)
        months_ru = ["", "января", "февраля", "марта", "апреля", "мая", "июня", "июля", "августа", "сентября", "октября", "ноября", "декабря"]
        if lang == "ru": return f"{dd.day} {months_ru[dd.month]} {dd.year}"
        return dd.strftime("%d.%m.%Y")
    except Exception:
        return str(d)


def ticket_link(t):
    return public_url(f"/ticket/{t['token']}") if C.PUBLIC_BASE_URL else ""


def notice(kind, t, **ctx):
    """-> (text, buttons). buttons: list of rows of (text, callback_data)."""
    if not t: return "", []
    lang = t.get("lang") or "en"; st = settings()
    a = ahead_of(t) if t.get("status") == "waiting" else None
    kw = dict(service=st["service_name"], office=st["office"], thr=int(C.QUEUE_NOTIFY_AHEAD), no=display_no(t["no"], t["priority"]), desk=t.get("desk") or 1,
              ahead=(a if a is not None else ctx.get("ahead", 0)), minutes=est_minutes(ctx.get("ahead", a or 0) if ctx.get("ahead", a) is not None else 0),
              date=fmt_date(t["qdate"], lang), link_part="", why=("\n" + ctx["why"]) if ctx.get("why") else "")
    link = ticket_link(t)
    if link: kw["link_part"] = "\n\n🔗 " + link
    txt = _L(NOTICE.get(kind, {}), lang).format(**{k: v for k, v in kw.items()})
    btns = []
    if kind in ("noshow_prompt", "remind_noshow"):
        tid = t["id"]
        btns = [[(B(lang, "today"), f"q:ns:{tid}:today"), (B(lang, "tomorrow"), f"q:ns:{tid}:tomorrow")], [(B(lang, "other"), f"q:ns:{tid}:other")]]
    if link and kind in ("created", "reissued"):
        btns.append([(B(lang, "ticket"), f"q:open:{t['id']}")])
    return txt, btns


# ------------------------------------------------------------------ display / state
def _spoken_ticket_code(no, urgent=False):
    """Speak the ticket prefix as a letter, then pronounce the whole number."""
    # The urgent ticket is displayed with a Latin-C-shaped prefix; say its
    # English letter name in Russian announcements to avoid reading it as Эс.
    prefix = "Си" if urgent else "О"
    number = ru_num(max(0, int(no)))
    return f"{prefix} {number}"


def _spoken_ticket_code_en(no, urgent=False):
    """Speak the Latin ticket prefix, followed by the number as a whole cardinal."""
    prefix = "C" if urgent else "O"
    number = en_num(max(0, int(no)))
    return f"{prefix} {number}"


def _spoken_announcement_ru(no, desk, urgent=False):
    spoken_no = _spoken_ticket_code(no, urgent)
    prefix = "Срочный номер" if urgent else "Номер"
    return f"{prefix} {spoken_no}, пройдите к окну номер {ru_num(desk)}."


def announcements(after=0, limit=12):
    """Announcements with id > after. The display screen ignores the list on its first poll, so after=0 is safe."""
    out = []
    for a in rows("select * from q_announce where id>? order by id limit ?", int(after), limit):
        urgent = bool(a["urgent"]); desk = a["desk"] or 1
        say_ru = _spoken_announcement_ru(a["no"], desk, urgent)
        say_en = f"{'Urgent number ' if urgent else 'Number '}{_spoken_ticket_code_en(a['no'], urgent)}, please proceed to window number {en_num(desk)}"
        out.append(dict(id=a["id"], ts=a["ts"], kind=a["kind"], no=a["no"], display_no=display_no(a["no"], "urgent" if urgent else "normal"), desk=desk, urgent=urgent, say_ru=say_ru, say_en=say_en))
    return out


def _mask_name(n):
    """Keep the surname visible and abbreviate given name / patronymic on public screens."""
    parts = str(n or "").split()
    if len(parts) >= 2:
        return parts[0] + " " + " ".join(p[0] + "." for p in parts[1:] if p)
    return parts[0] if parts else ""


def state(after=0, date=None):
    d = _d(date) or today(); st = settings()
    cur = called_list(d)
    w = waiting_list(d)
    return dict(
        date=d.isoformat(), service=st["service_name"], office=st["office"], desks=int(st["desks"]),
        settings={k: st[k] for k in ("sound_ru", "sound_en", "volume", "rate", "repeat", "pitch", "voice_ru", "voice_en", "show_names", "show_waiting_count", "display_title", "desk_names") if k in st},
        now=now(), server_time=C.now_local().strftime("%H:%M:%S"),
        serving=[dict(no=t["no"], display_no=display_no(t["no"], t["priority"]), desk=t["desk"], status=t["status"], urgent=t["priority"] == "urgent", called_at=t["called_at"], name=(t["name"] if st.get("show_names") else _mask_name(t["name"]))) for t in cur],
        next=[dict(no=t["no"], display_no=display_no(t["no"], t["priority"]), urgent=t["priority"] == "urgent", noshow=t["noshow_count"] > 0, name=(t["name"] if st.get("show_names") else _mask_name(t["name"]))) for t in w[:6]],
        waiting=[dict(no=t["no"], display_no=display_no(t["no"], t["priority"]), urgent=t["priority"] == "urgent", noshow=t["noshow_count"] > 0) for t in w],
        counts=dict(total=count_for(d), pending=len(rows("select id from q_ticket where qdate=? and status='pending'", d.isoformat())), waiting=len(w), urgent=sum(1 for t in w if t["priority"] == "urgent"), called=len(cur),
                    done=len(rows("select id from q_ticket where qdate=? and status='done'", d.isoformat())),
                    noshow=len(rows("select id from q_ticket where qdate=? and status in ('no_show','reissued')", d.isoformat())), capacity=int(st["capacity"])),
        cursor=one("select coalesce(max(id),0) m from q_announce")["m"],
        ann=announcements(after), accept_new=bool(st.get("accept_new", True)) and d == today(),
    )


def public_ticket(token):
    t = get_by_token(token)
    if not t: return None
    st = settings()
    a = ahead_of(t) if t["status"] == "waiting" else None
    return dict(no=t["no"], display_no=display_no(t["no"], t["priority"]), qdate=t["qdate"], status=t["status"], priority=t["priority"], ahead=a, minutes=est_minutes(a) if a is not None else None,
                desk=t["desk"], office=st["office"], service=st["service_name"], name=_mask_name(t["name"]), lang=t["lang"],
                noshow=t["noshow_count"] or 0, position=(a + 1) if a is not None else None,
                waiting_total=len(waiting_list(t["qdate"])) if t["status"] == "waiting" else None,
                bot_url=("https://t.me/" + C.TELEGRAM_BOT_USERNAME.lstrip("@")) if re.fullmatch(r"[A-Za-z0-9_]{5,32}", C.TELEGRAM_BOT_USERNAME.lstrip("@")) else None)


def admin_list(date=None):
    d = _d(date) or today(); st = settings()
    ts = rows("select * from q_ticket where qdate=? order by case priority when 'urgent' then 0 else 1 end, seq, id", d.isoformat())
    w = waiting_list(d); pos = {t["id"]: i for i, t in enumerate(w)}
    out = []
    for t in ts:
        x = _with_display_no(t); x["fields"] = json.loads(t["fields"] or "{}"); x["position"] = pos.get(t["id"]); x["ahead"] = pos.get(t["id"])
        x["status_ru"] = STATUS_RU.get(t["status"], t["status"]); x["token_url"] = public_url(f"/ticket/{t['token']}")
        out.append(x)
    return dict(date=d.isoformat(), tickets=out, settings=st, counts=state(0, d)["counts"], waiting=len(w),
                code=daily_code(d), is_today=d == today())


def cleanup():
    # Ticket rows and their events are the booking history. Keep them indefinitely;
    # only transient display announcements are expired.
    q("delete from q_announce where ts<?", now() - 7 * 86400)
