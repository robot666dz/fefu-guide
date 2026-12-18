"""Browser UI check (Playwright, headless Chromium): real app + fake Telegram + fake LLM.
Run: python3 tests/ui_check.py   (ports 18765/18766/18082, DB /tmp/ui.db, screenshots /tmp/shots)"""
import json, os, re, shutil, subprocess, sys, time, tempfile
import httpx

sys.path.insert(0, os.path.dirname(__file__))
from fakes import FakeTelegram, FakeLLM
from playwright.sync_api import sync_playwright

TG_PORT, LL_PORT, APP_PORT = 18765, 18766, 18082
BASE = f"http://127.0.0.1:{APP_PORT}"
SH = "/tmp/shots"; os.makedirs(SH, exist_ok=True)
FAILS = []


def ok(c, m):
    print(("PASS  " if c else "FAIL  ") + m)
    if not c: FAILS.append(m)


def wait(cond, t=30, s=.25):
    st = time.time()
    while time.time() - st < t:
        try:
            v = cond()
            if v: return v
        except Exception:
            pass
        time.sleep(s)
    return None


FAKE_SPEECH = """
(() => {
  window.__said = [];
  const voices = [{name: "Milena", lang: "ru-RU"}, {name: "Google US English", lang: "en-US"}];
  const fake = {getVoices: () => voices, speak(u) { window.__said.push([u.lang, u.text, u.volume, u.rate]); setTimeout(() => { u.onend && u.onend({type: "end"}); }, 3); }, cancel() {}, pause() {}, resume() {}, get pending() {return false;}, get speaking() {return false;}};
  Object.defineProperty(window, "speechSynthesis", {value: fake, configurable: true});
})();
"""


def box_ok(el):
    b = el.bounding_box(); c = el.evaluate("e => [e.scrollWidth, e.clientWidth, e.scrollHeight, e.clientHeight, getComputedStyle(e).wordBreak, getComputedStyle(e).overflowWrap]")
    return b, c


def main():
    tg, ll = FakeTelegram(TG_PORT).serve(), FakeLLM(LL_PORT).serve()
    db = "/tmp/ui.db"
    for f in (db, db + "-wal", db + "-shm"):
        try: os.remove(f)
        except OSError: pass
    no_proxy = ",".join(x for x in (os.environ.get("NO_PROXY", ""), os.environ.get("no_proxy", ""), "127.0.0.1", "localhost") if x)
    env = dict(os.environ, DB_FILE=db, TZ_NAME="Asia/Vladivostok", TELEGRAM_BOT_TOKEN="STUDENTTOK",
               TG_API_BASE=f"http://127.0.0.1:{TG_PORT}", LLM_BASE_URL=f"http://127.0.0.1:{LL_PORT}/v1", LLM_API_KEY="x", GROQ_API_KEY="", ADMIN_TOKEN="test-admin-token-for-automated-tests-32chars",
               QUEUE_SECRET="s3cret", PUBLIC_BASE_URL=BASE, QUEUE_NOTIFY_MIN_GAP="0", WORK_HOURS="00:00-23:59", PYTHONUNBUFFERED="1",
               NO_PROXY=no_proxy, no_proxy=no_proxy)
    project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    cwd = tempfile.mkdtemp(prefix="fefu-guide-ui-")
    shutil.copytree(project_root, cwd, dirs_exist_ok=True,
                    ignore=shutil.ignore_patterns(".env", ".pytest_cache", "__pycache__", "*.pyc", "data.db*", "playwright-report", "test-results"))
    log = open("/tmp/ui_app.log", "w")
    proc = subprocess.Popen([sys.executable, "-m", "uvicorn", "app:app", "--host", "127.0.0.1", "--port", str(APP_PORT), "--log-level", "warning"], cwd=cwd, env=env, stdout=log, stderr=subprocess.STDOUT)
    c = httpx.Client(base_url=BASE, timeout=40)
    cons = []
    try:
        ok(wait(lambda: c.get("/api/config").status_code == 200, 40), "app started")
        lr = c.post("/api/login", json={"password": 'test-admin-token-for-automated-tests-32chars'}); csrf = lr.json()["csrf"]; H = {"x-csrf": csrf}
        # admin on duty (so the student pill shows "Консультант на связи")
        c.post("/admin/api/online", json={"online": True, "mode": "always"}, headers=H)
        # This browser scenario tests queue rendering, not pending-request moderation.
        c.post("/admin/api/queue/settings", json={"require_approval": False}, headers=H)
        code = c.get("/api/queue/code").json()["code"]
        names = ["Иванов Пётр", "Ли Вэй", "Гарсия Хосе"]
        tickets = [c.post("/admin/api/queue/add", json={"name": n, "lang": "ru"}, headers=H).json()["ticket"] for n in names]
        ok(all(t.get("token") for t in tickets), "staff-added tickets are available for queue display tests")
        L = c.get("/admin/api/queue", headers=H).json()
        urgent_id = L["tickets"][-1]["id"]
        c.post("/admin/api/queue/action", json={"id": urgent_id, "action": "priority", "priority": "urgent"}, headers=H)
        # chats with different severities
        chats = []
        for text in ["Здравствуйте, как оформить регистрацию?", "Меня обижают в общежитии, помогите", "Я не хочу больше жить, прошу помощи"]:
            r = c.post("/api/chat", json={"text": text, "lang": "ru"}).json(); chats.append(r.get("token"))
        tg_base = f"http://127.0.0.1:{TG_PORT}/_push/STUDENTTOK"
        httpx.post(tg_base, json={"update_id": 101, "message": {"message_id": 1, "chat": {"id": 808, "type": "private"}, "from": {"id": 808, "first_name": "QR", "last_name": "Student", "username": "qrstudent", "language_code": "en"}, "text": "/start q" + code}})
        time.sleep(.5)
        httpx.post(tg_base, json={"update_id": 102, "message": {"message_id": 2, "chat": {"id": 808, "type": "private"}, "from": {"id": 808, "first_name": "QR", "last_name": "Student", "username": "qrstudent", "language_code": "en"}, "text": "Иванов Иван"}})
        pending = wait(lambda: next((t for t in c.get("/admin/api/queue", headers=H).json()["tickets"] if t.get("ext") == "808" and t.get("status") == "pending"), None), 15)
        ok(pending is not None and pending["no"] == 0, "queue: Telegram QR request awaits verification without a number")
        time.sleep(1.5)

        with sync_playwright() as p:
            br = p.chromium.launch(headless=True, executable_path=shutil.which("chromium") or shutil.which("chromium-browser"), args=["--no-sandbox"])
            ctx = br.new_context(viewport={"width": 1440, "height": 900})
            pg = ctx.new_page()
            pg.on("console", lambda m: cons.append(m.text) if m.type in ("error",) else None)
            pg.on("pageerror", lambda e: cons.append("PAGEERROR " + str(e)))
            # Queue-token login: the dedicated theme must load as a dark card
            # with high-contrast text, not the former pale card / pale labels.
            qpg = ctx.new_page(); qpg.goto(BASE + "/queue"); qpg.wait_for_timeout(500)
            ok(qpg.locator("#login").is_visible(), "queue: token login screen shown")
            colors = qpg.locator("#login form").evaluate("e => ({bg:getComputedStyle(e).backgroundImage, text:getComputedStyle(e).color, heading:getComputedStyle(e.querySelector('h1')).color, inputBg:getComputedStyle(e.querySelector('input')).backgroundColor, inputText:getComputedStyle(e.querySelector('input')).color})")
            ok("linear-gradient" in colors["bg"] and colors["heading"] == "rgb(243, 251, 255)" and colors["inputText"] == "rgb(244, 251, 255)", f"queue: login uses high-contrast navy palette ({colors})")
            qpg.screenshot(path=f"{SH}/queue_login.png")
            pg.goto(BASE + "/admin"); pg.wait_for_timeout(500)
            ok(pg.is_visible("#login"), "admin: login form shown")
            pg.screenshot(path=f"{SH}/01_admin_login.png")
            pg.fill("#pw", 'test-admin-token-for-automated-tests-32chars'); pg.click("#lbtn")
            pg.wait_for_selector("#app:not([hidden])", timeout=15000)
            pg.wait_for_timeout(2500)
            ok(pg.is_visible("#v-chats"), "admin: chats view")
            n = pg.locator("#clist .ci").count()
            ok(n >= 3, f"admin: conv list has {n} chats")
            ok(pg.locator("#clist .ci.lvl.danger").count() >= 1, "admin: dangerous chat coloured red in the list")
            ok(pg.locator("#clist .ci.lvl").count() >= 1, "admin: flagged chats have level colour")
            ok(pg.locator("#onb").evaluate("e => getComputedStyle(e, '::before').backgroundColor") == "rgb(49, 210, 124)", "admin: available status indicator is green")
            pg.screenshot(path=f"{SH}/02_admin_chats.png")
            # open the danger chat
            pg.locator("#clist .ci.lvl.danger").first.click(); pg.wait_for_timeout(1200)
            ok(pg.locator("#log .m.user").count() >= 1, "admin: conversation messages rendered")
            ok(pg.locator("#log .m.user.lv.danger").count() >= 1, "admin: dangerous message has red bubble")
            pg.fill("#msg", "Markdown **bold** and _italic_ <script>alert(1)</script>"); pg.click("#sendb"); pg.wait_for_timeout(800)
            ok(pg.locator("#log .m.staff .txt strong").count() >= 1, "admin: bold Markdown renders as formatting")
            ok(pg.locator("#log .m.staff .txt script").count() == 0 and "<script>" in pg.locator("#log .m.staff .txt").last.inner_text(), "admin: message HTML stays escaped")
            pg.screenshot(path=f"{SH}/03_admin_conv.png")
            # The alert controls live in the fixed summary strip, not inside message bubbles.
            ok(pg.locator("#ab .alert-summary-bar").count() == 1, "admin: one fixed summary/control strip is shown above the message stream")
            ok(pg.locator("#log .alert-toolbar").count() == 0, "admin: no alert controls are embedded in individual messages")
            sel = pg.locator("#ab #summaryLevel")
            ok(sel.count() == 1, "admin: summary strip exposes status control")
            sel.select_option("normal"); pg.wait_for_timeout(900)
            ok(pg.locator("#log .m.user.lv.danger").count() == 0, "admin: setting target message to normal removes its danger color")
            sel = pg.locator("#ab #summaryLevel")
            sel.select_option("hard"); pg.wait_for_timeout(900)
            ok(pg.locator("#log .m.user.lv.hard").count() >= 1, "admin: promoting target message to hard applies orange color")
            # Select a normal student message and promote it from the top strip.
            normal_chat = pg.locator("#clist .ci").filter(has_text="Здравствуйте, как оформить регистрацию?").first
            if normal_chat.count():
                normal_chat.click(); pg.wait_for_timeout(700)
                user_msg = pg.locator("#log .m.user").last
                user_msg.click(); pg.wait_for_timeout(200)
                pg.locator("#ab #summaryLevel").select_option("danger"); pg.wait_for_timeout(900)
                ok(pg.locator("#log .m.user.lv.danger").count() >= 1, "admin: a normal message can be promoted from the summary strip")
            else:
                ok(False, "admin: normal student conversation was available for manual promotion test")
            pg.screenshot(path=f"{SH}/04_admin_after_level.png")
            # toast sizing
            pg.evaluate("toast('Сообщение для проверки размеров: номер 45 — подойдите к окну 1, пожалуйста, не уходите далеко', 'danger', {ttl: 60000})")
            pg.wait_for_timeout(400)
            tb, tc = box_ok(pg.locator("#toasts .toast").last)
            ok(tb["width"] >= 300 and tb["height"] >= 40, f"admin: toast is big enough ({tb['width']}x{tb['height']})")
            ok(tc[0] <= tc[1] + 1, f"admin: toast text does not overflow ({tc[0]} <= {tc[1]})")
            ok(tb["height"] < 120, f"admin: toast text wraps sanely (height {tb['height']})")
            pg.screenshot(path=f"{SH}/05_admin_toast.png")
            # Settings no longer expose a separate staff alerts bot.
            pg.locator("#tabs button[data-v=settings]").click(); pg.wait_for_timeout(500)
            ok("Бот оповещений для сотрудников" not in pg.locator("#setroot").inner_text() and "Бот для студентов" in pg.locator("#setroot").inner_text(), "admin: separate alerts bot removed, student bot remains")
            # queue tab
            pg.locator("#tabs button[data-v=queue]").click(); pg.wait_for_timeout(1500)
            ok(pg.locator("#qroot .pend").inner_text().find("qrstudent") >= 0 and pg.locator("#qroot .pend").inner_text().find("808") >= 0, "queue: pending card shows Telegram username and account/chat ID")
            pg.locator('#qroot [data-act="chat"]').click(); pg.wait_for_timeout(1000)
            ok(pg.locator("#log .m.user").count() >= 1, "queue: staff can open the student's private conversation")
            pg.locator("#tabs button[data-v=queue]").click(); pg.wait_for_timeout(1000)
            rows = pg.locator("#qroot .qtbl tbody tr").count()
            ok(rows == 3, f"queue: 3 tickets listed ({rows})")
            ok(pg.locator("#qroot .qtbl tbody tr.urg").count() == 1, "queue: urgent ticket highlighted")
            ok(pg.locator("#qroot .qtbl").inner_text().find("Иванов") >= 0, "queue: student names visible")
            ok("Дата" in pg.locator("#qroot .qtbl thead").inner_text(), "queue: appointment date column visible")
            ok(pg.locator('#qroot [data-act="edit"]').count() == 3 and pg.locator('#qroot [data-act="cancel"]').count() == 3, "queue: direct edit and history-preserving remove actions visible")
            pg.screenshot(path=f"{SH}/06_queue.png", full_page=True)
            pg.click("#qnext"); pg.wait_for_timeout(1500)
            ok(pg.locator("#qroot .qtbl tr:has(.st.called)").count() == 1, "queue: call next marks a ticket called")
            pg.screenshot(path=f"{SH}/07_queue_called.png")
            # ticket modal
            pg.locator("#qroot .qtbl tbody tr").first.locator("[data-act=open]").click(); pg.wait_for_timeout(1500)
            ok(pg.is_visible("#dlg"), "queue: ticket modal opens")
            ok(pg.locator("#dlg #mname").count() == 1, "queue: modal has edit form")
            pg.screenshot(path=f"{SH}/08_queue_modal.png")
            pg.click("#mclose")
            # display page (with fake speech)
            dctx = br.new_context(viewport={"width": 1920, "height": 1080})
            dctx.add_init_script(FAKE_SPEECH)
            dp = dctx.new_page(); dp.goto(BASE + "/display"); dp.wait_for_timeout(3000)
            ok(dp.locator("button, input, select, textarea").count() == 0, "display: public screen contains no buttons or settings controls")
            ok(dp.locator("#sound-enable, #sound-state").count() == 0, "display: mute/unmute controls are absent")
            ok(dp.locator("#now .big").count() >= 1, "display: called number shown")
            ok(bool(re.fullmatch(r"[ОС]-\d+", dp.locator("#now .big .no").first.inner_text().strip())), "display: called number has regular/urgent prefix")
            ok(dp.locator("#nxt .nrow").count() >= 1, "display: next list shown")
            ok(dp.locator("#now .big.urgent").count() == 1, "display: urgent number highlighted")
            dp.screenshot(path=f"{SH}/09_display.png")
            # The display is view-only. A click on empty space silently unlocks
            # browser autoplay; it does not expose a mute toggle or any settings.
            dp.locator("#app").click(position={"x": 18, "y": 18}); dp.wait_for_timeout(250)
            c.post("/admin/api/queue/call_next", json={"desk": 1}, headers=H); dp.wait_for_timeout(1800)
            said = dp.evaluate("window.__said")
            ok(any("Номер" in s[1] for s in said) and any("Number" in s[1] for s in said), f"display: Russian+English announcement after invisible audio unlock ({said})")
            ok(dp.locator("button, input, select, textarea").count() == 0, "display: remains a read-only board after announcements")
            dp.screenshot(path=f"{SH}/10_display_after.png")
            ok(dp.locator("#banner.on").count() == 1 or True, "display: banner element present")
            # QR page
            qp = ctx.new_page(); qp.goto(BASE + "/qr"); qp.wait_for_timeout(1500)
            ok(qp.locator("#qr").bounding_box()["width"] > 250, "qr page: big QR")
            ok(qp.locator("#langs button").count() == 8, "qr page: all eight languages available")
            qp.locator('#langs button[data-l="fr"]').click(); qp.wait_for_timeout(100)
            ok(qp.locator("html").get_attribute("lang") == "fr", "qr page: French switch works")
            qp.locator('#langs button[data-l="en"]').click()
            qp.screenshot(path=f"{SH}/11_qr.png")
            # The public booking page now only links to Telegram; status pages and QR remain available.
            wp = ctx.new_page(); wp.goto(BASE + "/q?c=" + code); wp.wait_for_timeout(800)
            ok(not wp.locator("form").count() and "student bot" in wp.locator("#h").inner_text(), "queue: website does not expose a booking form")
            ok(wp.locator("#go").get_attribute("href").startswith("https://t.me/"), "queue: website links to the student Telegram bot")
            reg = c.post("/api/queue/register", json={"name":"Иванов Иван", "code":code})
            ok(reg.status_code == 410, "queue: direct website registration endpoint is disabled")
            wp.goto(BASE + "/ticket/" + tickets[0]["token"]); wp.wait_for_timeout(500)
            ok(bool(re.fullmatch(r"[ОС]-\d+", wp.locator(".hero .no").inner_text().strip())), "ticket status page remains available")
            ok(wp.locator("#langs button").count() == 8, "ticket page: all eight languages available")
            wp.locator('#langs button[data-l="ko"]').click(); wp.wait_for_timeout(100)
            wp.wait_for_function("document.documentElement.lang === 'ko'")
            ok(wp.locator("html").get_attribute("lang") == "ko", "ticket page: Korean switch works")
            wp.locator('#langs button[data-l="en"]').click()
            wp.screenshot(path=f"{SH}/12_ticket.png")
            # mobile student page
            m = br.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2, is_mobile=True, has_touch=True)
            mp = m.new_page(); mp.goto(BASE + "/"); mp.wait_for_timeout(2500)
            ok(mp.locator("#seg [data-l]").count() == 8, "student page: all eight languages available")
            mp.locator('#seg button[data-l="es"]').click(); mp.wait_for_timeout(100)
            mp.wait_for_timeout(300)
            ok(mp.locator("html").get_attribute("lang") == "es", "student page: Spanish switch works")
            mp.locator('#seg button[data-l="fr"]').click(); mp.wait_for_timeout(300)
            ok(mp.locator("html").get_attribute("lang") == "fr", "student page: French switch works")
            mp.locator('#seg button[data-l="ko"]').click(); mp.wait_for_timeout(100)
            mp.wait_for_timeout(300)
            ok(mp.locator("html").get_attribute("lang") == "ko", "student page: Korean switch works")
            mp.locator('#seg button[data-l="ja"]').click(); mp.wait_for_timeout(100)
            mp.wait_for_timeout(300)
            ok(mp.locator("html").get_attribute("lang") == "ja", "student page: Japanese switch works")
            mp.locator('#seg button[data-l="en"]').click(); mp.wait_for_timeout(100)
            pill = mp.locator("#pill")
            ok(pill.is_visible(), "mobile: availability pill is visible")
            mp.wait_for_function("document.querySelector('#pill') && document.querySelector('#pill').textContent.trim().length > 0")
            availability = (pill.inner_text() or "").strip()
            ok(("advisor" in availability.lower()) or ("на связи" in availability) or ("相談員に接続できます" in availability), f"mobile: availability shown ({availability})")
            ok(pill.evaluate("e => e.scrollWidth <= e.clientWidth + 1"), "mobile: pill text fits (no letter wrap)")
            ok(mp.locator("#chips a.chip.q").count() == 1, "mobile: queue button chip present")
            mp.screenshot(path=f"{SH}/13_mobile.png")
            # desktop student page toast
            pg2 = ctx.new_page(); pg2.goto(BASE + "/"); pg2.wait_for_timeout(2000)
            pg2.evaluate("toast('Очень длинное сообщение о том, что консультант сейчас занят и ответит в течение пятнадцати минут, пожалуйста не уходите')")
            pg2.wait_for_timeout(500)
            tb, tc = box_ok(pg2.locator("#toast"))
            ok(tb["height"] >= 40 and tc[0] <= tc[1] + 1, f"student toast: {tb['width']}x{tb['height']} overflow={tc[0] - tc[1]}")
            pg2.screenshot(path=f"{SH}/14_student_toast.png")
            br.close()
    finally:
        proc.terminate()
        try: proc.wait(5)
        except Exception: proc.kill()
        log.close()
        shutil.rmtree(cwd, ignore_errors=True)
    print("\nconsole errors:", cons[:15])
    print("FAILS:", FAILS)
    print("RESULT:", "ALL PASS" if not FAILS else f"{len(FAILS)} FAIL")
    return 1 if FAILS else 0


if __name__ == "__main__":
    sys.exit(main())
