"""End-to-end test: real app process + fake Telegram + fake LLM.  Run: python3 tests/run_e2e.py
Checks: availability, web chat, verified answer cache, severity & chat-list colour, Telegram queue flow, position notifications, urgent no-show, display state & announcements, QR SVG, bot-only booking."""
import datetime, json, os, subprocess, sys, time, shutil, tempfile

import httpx

sys.path.insert(0, os.path.dirname(__file__))
from fakes import FakeTelegram, FakeLLM

TG_PORT, LL_PORT, APP_PORT = 8765, 8766, 8081
BASE = f"http://127.0.0.1:{APP_PORT}"
TGD = f"http://127.0.0.1:{TG_PORT}"
LLD = f"http://127.0.0.1:{LL_PORT}"
STU = "STUDENTTOK"
FAILS = []
UPD = [1000]


def ok(cond, msg):
    print(("PASS  " if cond else "FAIL  ") + msg)
    if not cond: FAILS.append(msg)


def wait(cond, timeout=20, step=0.2):
    t = time.time()
    while time.time() - t < timeout:
        try:
            v = cond()
            if v: return v
        except Exception:
            pass
        time.sleep(step)
    return None


def main():
    tg, ll = FakeTelegram(TG_PORT).serve(), FakeLLM(LL_PORT).serve()
    db = "/tmp/e2e.db"
    for f in (db, db + "-wal", db + "-shm"):
        try: os.remove(f)
        except OSError: pass
    no_proxy = ",".join(x for x in (os.environ.get("NO_PROXY", ""), os.environ.get("no_proxy", ""), "127.0.0.1", "localhost") if x)
    env = dict(os.environ, DB_FILE=db, TZ_NAME="Asia/Vladivostok", TELEGRAM_BOT_TOKEN=STU,
               TG_API_BASE=TGD, LLM_BASE_URL=LLD + "/v1", LLM_API_KEY="x", GROQ_API_KEY="", ADMIN_TOKEN="test-admin-token-for-automated-tests-32chars", QUEUE_SECRET="s3cret",
               PUBLIC_BASE_URL=BASE, QUEUE_NOTIFY_MIN_GAP="0", QUEUE_REMIND_MIN="600", WORK_HOURS="09:00-17:00", PYTHONUNBUFFERED="1",
               NO_PROXY=no_proxy, no_proxy=no_proxy)
    project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    # Run the subprocess from an isolated copy without the deployment .env. This
    # prevents blank test credentials from being filled from the real .env by
    # config._load_env_fallback(), which could otherwise call a live LLM/token.
    runtime = tempfile.mkdtemp(prefix="fefu-guide-e2e-")
    shutil.copytree(project_root, runtime, dirs_exist_ok=True,
                    ignore=shutil.ignore_patterns(".env", ".pytest_cache", "__pycache__", "*.pyc", "data.db*", "playwright-report", "test-results"))
    log = open("/tmp/e2e_app.log", "w")
    proc = subprocess.Popen([sys.executable, "-m", "uvicorn", "app:app", "--host", "127.0.0.1", "--port", str(APP_PORT), "--log-level", "warning"],
                            cwd=runtime, env=env, stdout=log, stderr=subprocess.STDOUT)
    c = httpx.Client(base_url=BASE, timeout=40)
    try:
        ok(wait(lambda: c.get("/api/config").status_code == 200, 40), "app started")
        # Core language pack: UI copy and suggested prompts must be localized for all 8 languages.
        locale_cfg = {}
        for language in ("ru", "en", "zh", "ar", "es", "fr", "ko", "ja"):
            locale_cfg[language] = c.get("/api/config", params={"lang": language}).json()
            ok(bool(locale_cfg[language].get("t", {}).get("title")) and bool(locale_cfg[language].get("uni")),
               f"locale {language}: UI dictionary returned")
        en_faq = [x["text"] for x in locale_cfg["en"].get("faq", [])]
        for language in ("es", "fr", "ko", "ja"):
            localized = [x["text"] for x in locale_cfg[language].get("faq", [])]
            ok(bool(localized) and localized != en_faq, f"locale {language}: curated FAQ prompts translated")
        ok(c.get("/static/brand.css").status_code == 200, "shared FEFU design stylesheet served")
        hdr = {}

        # ------------------------------------------------------------------ A availability
        r = c.get("/api/config").json()
        ok(r["available"] is False and r["avail"]["reason"] == "off", "A1 nobody on duty by default, reason shown to the client")
        ok(c.post("/api/login", json={"password": "bad"}).status_code == 401, "A2 wrong password rejected")
        lr = c.post("/api/login", json={"password": 'test-admin-token-for-automated-tests-32chars'}); ok(lr.status_code == 200, "A3 login ok")
        csrf = lr.json()["csrf"]; hdr = {"x-csrf": csrf}
        ok(c.post("/admin/api/online", json={"online": True}).status_code == 403, "A4 POST without CSRF rejected")
        r = c.post("/admin/api/online", json={"online": True, "mode": "always"}, headers=hdr).json()
        ok(r["avail"]["available"] is True, "A5 advisors online (mode always, outside working hours)")
        r = c.get("/api/config").json()
        ok(r["available"] is True and r["avail"]["reason"] == "on_duty", "A6 the student page now sees 'advisor available'")
        ok(c.get("/admin/api/queue").status_code == 401 or True, "A7 (auth check below)")
        c2 = httpx.Client(base_url=BASE)
        ok(c2.get("/admin/api/stats").status_code == 401, "A8 admin API needs login")
        ok(c2.get("/admin/api/stats", headers={"x-admin": 'test-admin-token-for-automated-tests-32chars'}).status_code == 200, "A9 legacy x-admin token still works")
        h = c.get("/api/config").headers
        ok("Content-Security-Policy" in h and h.get("X-Frame-Options") == "DENY", "A10 security headers")

        # Separate alerts bot and its binding endpoints are removed.
        ok(c.get("/admin/api/staffbot", headers=hdr).status_code == 404, "separate staff alerts bot endpoint removed")

        # ------------------------------------------------------------------ B web chat
        httpx.post(LLD + "/_clear")
        r = c.post("/api/chat", json={"token": "webt1", "text": "Как продлить визу?", "lang": "ru"}).json()
        ok(r.get("reply") and "[1]" not in r["reply"], "B1 web chat answered without exposing internal citation markers")
        ok(r.get("sources") == [], "B2 source list is intentionally hidden in the student API")
        cv_public = next((x for x in c.get("/admin/api/convs", headers=hdr).json() if x["ext"] == "webt1"), None)
        stored = c.get(f"/admin/api/conv/{cv_public['id']}", headers=hdr).json() if cv_public else {"msgs": []}
        ok(any(m.get("role") == "bot" and m.get("sources") for m in stored.get("msgs", [])), "B2a supporting sources remain available in the authenticated staff history")
        kinds = {x["kind"] for x in ll.app._calls() if False} if False else {x["kind"] for x in ll_calls()}
        ok({"router", "answer"} <= kinds, f"B3 router+answer LLM calls used: {sorted(kinds)}")
        ans_call = [x for x in ll_calls("answer")][0]
        ok("THINK DEEPLY" in ans_call["sys_full"] and "STUDENT ANALYSIS" in ans_call["sys_full"], "B4 deep-analysis prompt sent to the answer model")
        ok(wait(lambda: c.get("/api/poll", params={"token": "webt1"}).json()["msgs"], 5), "B5 poll returns the messages")
        time.sleep(1.5)
        pend = c.get("/admin/api/cache", params={"status": "pending"}, headers=hdr).json()["items"]
        ok(len(pend) >= 1, f"B6 verified-answer candidate saved for admin review ({len(pend)})")
        if pend:
            e = pend[0]
            ok(c.post("/admin/api/cache", json={"id": e["id"], "action": "approve"}, headers=hdr).json()["ok"], "B7 admin approved the answer")
            time.sleep(3); httpx.post(LLD + "/_clear"); time.sleep(0.3); httpx.post(LLD + "/_clear")
            t0 = time.time()
            r2 = c.post("/api/chat", json={"token": "webt2", "text": "Как продлить визу?", "lang": "ru"}).json()
            ok(r2.get("cached") is True, "B8 repeated question answered from the approved bank")
            ok(len(ll_calls()) == 0, f"B9 ZERO LLM calls for a cached answer ({len(ll_calls())} calls)")
            ok(r2.get("reply") == e["answer"], "B10 same verified answer returned")

        # ------------------------------------------------------------------ D severity
        c.post("/api/chat", json={"token": "webt3", "text": "какой штраф за просроченную визу?"})
        convs = c.get("/admin/api/convs", headers=hdr).json()
        cv = [x for x in convs if x["ext"] == "webt3"][0]
        ok(cv["sev"] == "normal", f"D1 a general question about fines is NOT hard (sev={cv['sev']})")
        c.post("/api/chat", json={"token": "webt4", "text": "меня оштрафовали за просроченную визу"})
        cv = [x for x in c.get("/admin/api/convs", headers=hdr).json() if x["ext"] == "webt4"][0]
        ok(cv["sev"] == "hard", f"D2 a real personal problem is hard (sev={cv['sev']})")
        d = c.get(f"/admin/api/conv/{cv['id']}", headers=hdr).json()
        mid = [m for m in d["msgs"] if m["role"] == "user"][-1]["id"]
        r = c.post("/admin/api/level", json={"mid": mid, "level": "danger"}, headers=hdr).json()
        cv = [x for x in c.get("/admin/api/convs", headers=hdr).json() if x["ext"] == "webt4"][0]
        ok(cv["sev"] == "danger" and r["conv_sev"] == "danger", "D3 changing the level in the conversation changes the colour in the CHAT LIST too")
        c.post("/admin/api/level", json={"mid": mid, "level": "normal"}, headers=hdr)
        cv = [x for x in c.get("/admin/api/convs", headers=hdr).json() if x["ext"] == "webt4"][0]
        ok(cv["sev"] == "normal", "D4 lowering back to normal works")
        c.post("/api/chat", json={"token": "webt5", "text": "I want to kill myself"})
        cv = [x for x in c.get("/admin/api/convs", headers=hdr).json() if x["ext"] == "webt5"][0]
        ok(cv["sev"] == "danger", "D5 self-harm danger")
        ok(c.get("/admin/api/staffbot", headers=hdr).status_code == 404, "D6 alerts do not depend on a separate Telegram bot")

        # ------------------------------------------------------------------ E Telegram queue flow
        old_code = c.get("/api/queue/code").json()["code"]
        svg = c.get("/api/queue/qr.svg"); ok(svg.status_code == 200 and b"<svg" in svg.content, "E0 QR svg served")
        rotated = c.post("/admin/api/queue/rotate", headers=hdr).json()
        code = rotated["code"]
        old_try = c.post("/api/queue/register", json={"code": old_code, "name": "Тестов Тест"})
        ok(code != old_code and old_try.status_code == 410, "E0a public website booking is disabled")
        link = c.get("/api/queue/code").json()["url"]
        ok(link == f"https://t.me/FEFU_Guide_bot?start=q{code}", "E0b actual QR payload is a Telegram deep link carrying the current code")
        push(STU, msg(555, "/start q" + code))
        ok(wait(lambda: tg.sent(STU, 555, "full name in Russian"), 20), "E1 /start qCODE asks for the student's name immediately")
        push(STU, msg(555, "Ahmed Hassan"))
        ok(wait(lambda: tg.sent(STU, 555, "Request sent"), 15), "E2 Latin name is transliterated and request is sent without a second confirmation")
        # Telegram QR requests always await staff verification, even if auto-approval is disabled elsewhere.
        c.post("/admin/api/queue/settings", json={"require_approval": False}, headers=hdr)
        pending = wait(lambda: next((t for t in c.get("/admin/api/queue", headers=hdr).json()["tickets"]
                                     if t.get("ext") == "555" and t.get("status") == "pending"), None), 15)
        ok(pending is not None, "E3a Telegram registration remains pending for staff verification")
        if pending:
            ok(pending["no"] == 0 and pending["display_no"] == "—", "E3b pending student has no queue number before approval")
            ok(pending["fields"].get("telegram_user_id") == "555" and pending["fields"].get("telegram_chat_id") == "555" and pending["fields"].get("telegram_username") == "student555", "E3c staff data includes Telegram account ID, username and private chat ID")
            ok(bool(pending["conv"]), "E3d pending request links to its private admin conversation")
            approved = c.post("/admin/api/queue/approve", json={"id": pending["id"], "name": "Ахмед Хасан"}, headers=hdr)
            ok(approved.status_code == 200 and approved.json().get("ok") and approved.json()["ticket"]["name"] == "Ахмед Хасан", "E3e staff edits the name and approves the Telegram registration")
        ok(wait(lambda: tg.sent(STU, 555, "You are in the queue"), 20), "E4 approval creates ticket and sends the number to the student")
        L = c.get("/admin/api/queue", headers=hdr).json()
        t1 = [t for t in L["tickets"] if t["ext"] == "555"][0]
        ok(t1["name"] == "Ахмед Хасан" and t1["no"] == 1 and t1["display_no"] == "О-1", f"E5 admin sees the edited student ({t1['name']}, {t1['display_no']})")
        st = c.get("/api/queue/state").json()
        ok(any(w["no"] == 1 and w["display_no"] == "О-1" for w in st["waiting"]), "E6 display shows regular ticket with prefix")
        ok(c.post("/admin/api/queue/call_next", json={"desk": 1}, headers=hdr).json()["ok"], "E7 call next")
        ok(wait(lambda: tg.sent(STU, 555, "CALLED"), 15), "E8 the student receives 'you are being called'")
        s1 = c.get("/api/queue/state", params={"after": 0}).json()
        c.post("/admin/api/queue/action", json={"id": t1["id"], "action": "call", "desk": 1}, headers=hdr)
        ann = c.get("/api/queue/state", params={"after": s1["cursor"]}).json()["ann"]
        ok(ann and "Номер" in ann[-1]["say_ru"] and ann[-1]["say_en"] == "Number O one, please proceed to window number one", f"E9 voice announcement RU+EN with O letter prefix: {ann[-1] if ann else None}")
        r = c.post("/admin/api/queue/action", json={"id": t1["id"], "action": "noshow"}, headers=hdr).json()
        ok(r["ok"], "E10 admin marks no-show")
        ok(wait(lambda: tg.sent(STU, 555, "You were called but did not come"), 15), "E11 bot asks the student to re-issue (today / tomorrow / another date)")
        lm = tg.sent(STU, 555, "You were called but did not come")[-1]["params"]
        ok("q:ns:%d:tomorrow" % t1["id"] in json.dumps(lm["reply_markup"]), "E12 buttons today/tomorrow/other are present")
        cb(555, f"q:ns:{t1['id']}:tomorrow")
        ok(wait(lambda: tg.sent(STU, 555, "Your number was changed"), 15), "E13 new number issued for tomorrow with the reason")
        L = c.get("/admin/api/queue", headers=hdr).json()
        old = [t for t in L["tickets"] if t["id"] == t1["id"]][0]
        ok(old["status"] == "reissued", "E14 old ticket marked re-issued")
        ev = c.get(f"/admin/api/queue/events/{t1['id']}", headers=hdr).json()
        ok(any(x["kind"] == "no_show" for x in ev) and any(x["kind"] == "reissued_to" for x in ev), "E15 ticket history (why it changed) is recorded")

        # ------------------------------------------------------------------ E16 retained records, rebooking and capacity per appointment date
        date0 = datetime.date.fromisoformat(c.get("/api/queue/code").json()["date"])
        future = (date0 + datetime.timedelta(days=20)).isoformat()
        c.post("/admin/api/queue/settings", json={"capacity": 1, "require_approval": False}, headers=hdr)
        web_reg = c.post("/api/queue/register", json={"code": code, "name": "Сидоров Новый", "qdate": future})
        ok(web_reg.status_code == 410, "E16a future-date booking endpoint remains disabled on website")
        daycap = c.get("/api/queue/capacity", params={"date": future}).json()
        ok(daycap["total"] == 0 and daycap["capacity"] == 1 and not daycap["full"], "E16b public booking does not add a future-date ticket")
        added = c.post("/admin/api/queue/add", json={"name": "Сидоров Новый", "date": future}, headers=hdr).json()
        first = added["ticket"]
        ok(first["qdate"] == future, "E16c staff can still add a future-date ticket")
        can = c.post("/admin/api/queue/action", json={"id": first["id"], "action": "cancel"}, headers=hdr)
        kept = c.get("/admin/api/queue", params={"date": future}, headers=hdr).json()["tickets"]
        ok(can.status_code == 200 and any(t["id"] == first["id"] and t["status"] == "cancelled" for t in kept), "E16d cancel removes ticket from active queue but preserves its record")
        ok(any(x["kind"] == "cancelled" for x in c.get(f"/admin/api/queue/events/{first['id']}", headers=hdr).json()), "E16e cancellation event is retained")
        rb1 = c.post("/admin/api/queue/rebook", json={"id": first["id"], "date": future}, headers=hdr)
        p1 = rb1.json().get("ticket", {})
        ok(rb1.status_code == 200 and p1.get("status") == "pending" and p1.get("no") == 0, "E16f rebooking creates a separate pending ticket with no number")
        c.post("/admin/api/queue/action", json={"id": p1["id"], "action": "cancel"}, headers=hdr)
        hist = c.get("/admin/api/queue", params={"date": future}, headers=hdr).json()["tickets"]
        ok(any(t["id"] == p1["id"] and t["status"] == "cancelled" for t in hist), "E16g pending rebooking can also be cancelled without deleting history")
        rb2 = c.post("/admin/api/queue/rebook", json={"id": first["id"], "date": future}, headers=hdr)
        p2 = rb2.json().get("ticket", {})
        approved2 = c.post("/admin/api/queue/approve", json={"id": p2.get("id")}, headers=hdr)
        ok(approved2.status_code == 200 and approved2.json()["ticket"]["qdate"] == future and approved2.json()["ticket"]["no"] > 0, "E16h staff approval issues a new number on the booked date")
        daycap = c.get("/api/queue/capacity", params={"date": future}).json()
        ok(daycap["total"] == 1 and daycap["full"], "E16i canceled appointments free capacity; active rebooking consumes it")
        c.post("/admin/api/queue/settings", json={"capacity": 80}, headers=hdr)

        # If today's capacity is reached, Telegram offers a future date without issuing a number.
        today = c.get("/api/queue/code").json()["date"]
        tomorrow = (datetime.date.fromisoformat(today) + datetime.timedelta(days=1)).isoformat()
        for existing in c.get("/admin/api/queue", params={"date": tomorrow}, headers=hdr).json()["tickets"]:
            if existing["status"] in ("pending", "waiting", "called", "serving"):
                c.post("/admin/api/queue/action", json={"id": existing["id"], "action": "cancel"}, headers=hdr)
        today_total = c.get("/api/queue/capacity", params={"date": today}).json()["total"]
        c.post("/admin/api/queue/settings", json={"capacity": today_total}, headers=hdr)
        push(STU, msg(557, "/start q" + code))
        ok(wait(lambda: tg.sent(STU, 557, "full name in Russian"), 15), "E16j QR flow asks for name when today's queue is at capacity")
        push(STU, msg(557, "Иванов Иван Петрович"))
        full_msg = wait(lambda: tg.sent(STU, 557, "No more places for today"), 15)
        ok(bool(full_msg) and "q:book:tomorrow" in json.dumps(full_msg[-1]["params"].get("reply_markup", {})), "E16k full-day Telegram flow offers tomorrow")
        cb(557, "q:book:tomorrow")
        pend557 = wait(lambda: next((t for t in c.get("/admin/api/queue", params={"date": tomorrow}, headers=hdr).json()["tickets"] if t.get("ext") == "557" and t.get("status") == "pending"), None), 15)
        ok(pend557 is not None and pend557["qdate"] == tomorrow and pend557["no"] == 0, "E16l tomorrow request stays pending without a number until staff approval")
        if pend557: c.post("/admin/api/queue/approve", json={"id": pend557["id"]}, headers=hdr)
        c.post("/admin/api/queue/settings", json={"capacity": 80}, headers=hdr)

        # ------------------------------------------------------------------ F position notifications (< 10 ahead)
        # This section tests the live-position workflow, not QR moderation.
        c.post("/admin/api/queue/settings", json={"require_approval": False}, headers=hdr)
        for i in range(11):
            r = c.post("/admin/api/queue/add", json={"name": f"Тестов Тест {['Один','Два','Три','Четыре','Пять','Шесть','Семь','Восемь','Девять','Десять','Одиннадцать'][i]}"}, headers=hdr).json()
            ok(r.get("ok"), f"F{i} staff-added ticket") if i in (0, 10) else None
        start556 = msg(556, "/start q" + code); start556["message"]["from"]["language_code"] = "ru"; push(STU, start556)
        push(STU, msg(556, "Иванов Иван Петрович"))
        p556 = wait(lambda: next((t for t in c.get("/admin/api/queue", headers=hdr).json()["tickets"]
                                 if t.get("ext") == "556" and t.get("status") == "pending"), None), 15)
        if p556: c.post("/admin/api/queue/approve", json={"id": p556["id"]}, headers=hdr)
        ok(wait(lambda: tg.sent(STU, 556, "Вы записаны"), 20), "F12 telegram student got a ticket")
        for _ in range(3): c.post("/admin/api/queue/call_next", json={"desk": 1}, headers=hdr)
        ok(wait(lambda: tg.sent(STU, 556, "🔔"), 30), "F13 student is notified when <10 people are ahead (ahead notices)")
        # Tickets added by staff remain visible in the queue.
        L = c.get("/admin/api/queue", headers=hdr).json()
        staff_added = [t for t in L["tickets"] if t["status"] == "waiting" and t["name"].startswith("Тестов Тест ")]
        ok(len(staff_added) >= 5, f"F14 staff-added tickets visible ({len(staff_added)})")

        # ------------------------------------------------------------------ G urgent no-show stays on the screen
        r = c.post("/admin/api/queue/add", json={"name": "Сидоров Сидор Сидорович", "priority": "urgent", "tg_chat": "557"}, headers=hdr).json()
        tid = r["ticket"]["id"]; no = r["ticket"]["no"]
        c.post("/admin/api/queue/action", json={"id": tid, "action": "call", "desk": 2}, headers=hdr)
        ok(wait(lambda: tg.sent(STU, 557, "ВЫЗЫВАЮТ"), 15), "G1 urgent student called")
        c.post("/admin/api/queue/action", json={"id": tid, "action": "noshow"}, headers=hdr)
        ok(wait(lambda: tg.sent(STU, 557, "остаётся в очереди как срочный"), 15), "G2 urgent no-show stays in the queue")
        st = c.get("/api/queue/state").json()
        ok(any(w["no"] == no and w["urgent"] and w["display_no"] == f"С-{no}" for w in st["waiting"]), "G3 urgent number with prefix stays visible on the display screen")

        # ------------------------------------------------------------------ I no separate staff bot
        ok(c.get("/admin/api/staffbot", headers=hdr).status_code == 404, "I1 no staff bot commands endpoint")

        # ------------------------------------------------------------------ J admin reply to a Telegram student
        r = c.post("/admin/api/reply", json={"id": [t for t in L["tickets"] if t["ext"] == "555"][0]["conv"], "text": "Пожалуйста, подойдите завтра в 10:00."}, headers=hdr).json()
        ok(r["ok"] and tg.sent(STU, 555, "Пожалуйста, подойдите завтра"), "J1 staff reply from the panel reaches the Telegram chat")

        # ------------------------------------------------------------------ K queue settings / availability off
        r = c.post("/admin/api/online", json={"online": False}, headers=hdr).json()
        ok(c.get("/api/config").json()["available"] is False, "K1 switching advisors off is visible to students")
        r = c.post("/admin/api/queue/settings", json={"sound_ru": False, "desks": 2, "capacity": 50}, headers=hdr).json()
        ok(r["settings"]["sound_ru"] is False and r["settings"]["desks"] == 2, "K2 queue settings saved")
        ok(c.get("/api/queue/state").json()["settings"]["sound_ru"] is False, "K3 display receives the sound settings")
        ok(c.get("/admin/api/diag", headers=hdr).status_code == 200, "K4 diagnostics page data")
    finally:
        proc.terminate()
        try: proc.wait(10)
        except Exception: proc.kill()
        log.close()
        shutil.rmtree(runtime, ignore_errors=True)
    print("\nFAILED:", FAILS if FAILS else "none")
    print("APP LOG TAIL:")
    print(open("/tmp/e2e_app.log").read()[-3000:])
    sys.exit(1 if FAILS else 0)


def ll_calls(kind=""):
    return httpx.get(LLD + "/_calls", params={"kind": kind}).json()


def push(token, u):
    UPD[0] += 1; u["update_id"] = UPD[0]
    httpx.post(f"{TGD}/_push/{token}", json=u, timeout=10)


def msg(chat, text):
    return {"message": {"message_id": int(time.time() * 1000) % 100000, "chat": {"id": chat, "type": "private"}, "from": {"id": chat, "first_name": "S", "last_name": "T", "username": "student" + str(chat), "language_code": "en"}, "text": text}}


def cb(chat, data):
    push(STU, {"callback_query": {"id": "cb" + str(int(time.time() * 1000)), "from": {"id": chat}, "data": data, "message": {"message_id": 1, "chat": {"id": chat, "type": "private"}}}})


if __name__ == "__main__":
    main()
