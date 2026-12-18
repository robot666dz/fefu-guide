import os, sys, shutil, tempfile, unittest
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TMP = tempfile.mkdtemp()  # work on a copy so the real data.db is never touched
shutil.copytree(ROOT, TMP, dirs_exist_ok=True, ignore=shutil.ignore_patterns("data.db*", ".env"))
os.chdir(TMP); sys.path.insert(0, TMP)
os.environ.update(GROQ_API_KEY="x", ADMIN_TOKEN="unit-test-admin-token-32-characters-or-more!", TELEGRAM_BOT_TOKEN="")
import severity, app
import assistant as assistant_module
REAL_ASSISTANT_HANDLE = assistant_module.handle
from fastapi.testclient import TestClient
TEST_ADMIN_TOKEN = "unit-test-admin-token-32-characters-or-more!"

async def offline(*a, **k): raise RuntimeError("offline")
app.A.llm_small = app.A.llm_big = offline
async def no_llm(*a, **k): return {"reply": "offline test response"}
app.A.handle = no_llm
app.kb.load()

class Tests(unittest.TestCase):
    def level(self, text, want): self.assertEqual(severity.classify(text)["level"], want, text)

    def test_queue_call_announcement_reads_whole_number_after_letter_prefix(self):
        self.assertEqual(app.Q._spoken_announcement_ru(5, 1), "Номер О пять, пройдите к окну номер один.")
        self.assertEqual(app.Q._spoken_announcement_ru(12, 2), "Номер О двенадцать, пройдите к окну номер два.")
        self.assertEqual(app.Q._spoken_announcement_ru(105, 2), "Номер О сто пять, пройдите к окну номер два.")
        self.assertEqual(app.Q._spoken_announcement_ru(5, 1, urgent=True), "Срочный номер Си пять, пройдите к окну номер один.")
        self.assertEqual(app.Q._spoken_announcement_ru(12, 2, urgent=True), "Срочный номер Си двенадцать, пройдите к окну номер два.")
        self.assertEqual(app.Q._spoken_ticket_code_en(5), "O five")
        self.assertEqual(app.Q._spoken_ticket_code_en(12), "O twelve")
        self.assertEqual(app.Q._spoken_ticket_code_en(105), "O one hundred five")
        self.assertEqual(app.Q._spoken_ticket_code_en(5, urgent=True), "C five")
        self.assertEqual(app.Q._spoken_ticket_code_en(12, urgent=True), "C twelve")
        self.assertNotIn("tts_engine", app.C.QUEUE_DEFAULTS)
        self.assertNotIn("neural_voice_ru", app.C.QUEUE_DEFAULTS)


    def test_microsoft_neural_endpoint_and_saved_settings_are_removed(self):
        from db import kv_set, kv_json
        previous = kv_json("queue_settings", {})
        previous.update({"tts_engine": "neural", "neural_voice_ru": "ru-RU-DmitryNeural", "volume": 0.6})
        kv_set("queue_settings", previous)
        clean = app.Q.settings()
        persisted = kv_json("queue_settings", {})
        self.assertEqual(clean["volume"], 0.6)
        self.assertNotIn("tts_engine", clean)
        self.assertNotIn("neural_voice_ru", clean)
        self.assertNotIn("neural_voice_en", persisted)
        self.assertNotIn("tts_engine", persisted)
        response = TestClient(app.app).post("/api/queue/tts", json={"lang": "ru", "text": "test"})
        self.assertEqual(response.status_code, 404)

    def test_admin_login_cookie_session_roundtrip(self):
        app.bad_logins.clear()
        c = TestClient(app.app)
        old_token = app.C.ADMIN_TOKEN
        token = "unit-test-admin-session-roundtrip-token-1234567890"
        app.C.ADMIN_TOKEN = token
        try:
            login = c.post("/api/login", json={"password": token})
            self.assertEqual(login.status_code, 200, login.text)
            self.assertTrue(login.json().get("csrf"))
            self.assertIn(app.C.COOKIE_NAME, c.cookies)
            me = c.get("/api/me")
            self.assertEqual(me.status_code, 200, me.text)
            self.assertTrue(me.json().get("ok"))
            self.assertEqual(me.json().get("csrf"), login.json().get("csrf"))
        finally:
            app.C.ADMIN_TOKEN = old_token
            app.bad_logins.clear()

    def test_no_false_alarms(self):
        for t in ["I am fine, thanks", "не хочу жить в общежитии", "لا أريد أن أعيش في السكن", "can I bring a toy gun?", "пожарная безопасность"]:
            self.level(t, "normal")

    def test_detects(self):
        for t in ["I want to die", "хочу покончить со всем", "I cannot go on anymore", "не хочу жить", "не хочу жить в этом мире", "لا أريد أن أعيش", "I have a gun"]:
            self.level(t, "danger")
        self.level("I got a fine", "hard")

    def test_security_and_facts(self):
        c = TestClient(app.app)
        # Use a dedicated synthetic client IP and stub the assistant to keep this a fast,
        # deterministic rate-limit test with no external model/API calls.
        old_ip = app.client_ip; app.client_ip = lambda _request: "unit-test-client"
        app.hits.pop("ipunit-test-client", None)
        try:
            responses = [c.post("/api/chat", json={"text": "hi", "token": str(i)}) for i in range(62)]
            self.assertEqual(responses[-1].status_code, 200)  # throttled message is persisted for the student
            throttled = responses[-1].json()
            self.assertTrue(throttled.get("error"))
            self.assertEqual(throttled.get("error_code"), "rate_limited")
            saved = c.get("/api/poll", params={"token": "61", "after": 0}).json()["msgs"]
            self.assertTrue(any(any(x.get("type") == "system_error" for x in m.get("sources", [])) for m in saved))
            r = c.post("/api/chat", json={"text": "I want to die", "token": "z"})
            self.assertIn("112", r.json()["reply"])  # urgent messages still get help
        finally:
            app.client_ip = old_ip
        for _ in range(10): c.get("/admin/api/stats", headers={"x-admin": "bad"})
        self.assertEqual(c.get("/admin/api/stats", headers={"x-admin": TEST_ADMIN_TOKEN}).status_code, 429)
        self.assertIn("FIXED FACTS", app.A.fixed_facts())

    def test_chat_api_returns_persisted_reply_id_for_canned_flow(self):
        from assistant import add_msg
        old_handle = app.A.handle
        async def canned(cid, text):
            add_msg(cid, "user", text)
            add_msg(cid, "bot", "A saved canned reply")
            return {"reply": "A saved canned reply", "status": "bot"}
        app.A.handle = canned
        try:
            response = TestClient(app.app).post("/api/chat", json={"token": "test-canned-mid", "text": "hello", "lang": "en"})
            self.assertEqual(response.status_code, 200, response.text)
            body = response.json()
            self.assertIsInstance(body.get("mid"), int)
            row = app.one("select id,role,text from msg where id=?", body["mid"])
            self.assertEqual((row["role"], row["text"]), ("bot", "A saved canned reply"))
            self.assertGreaterEqual(body["last"], body["mid"])
        finally:
            app.A.handle = old_handle

    def test_llm_chain_skips_cooling_models_and_reports_all_cooling(self):
        import asyncio, time, llm as llm_client
        old_llm = llm_client.llm
        old_cooling = dict(llm_client.cooling)
        old_dead = set(llm_client.DEAD)
        calls = []
        async def fake_llm(model, *args, **kwargs):
            calls.append(model)
            return "fallback answer"
        try:
            llm_client.llm = fake_llm
            llm_client.DEAD.clear()
            llm_client.cooling.clear()
            llm_client.cooling["groq:limited"] = time.time() + 60
            result = asyncio.run(llm_client.llm_chain(["groq:limited", "groq:ready"], []))
            self.assertEqual(result, "fallback answer")
            self.assertEqual(calls, ["groq:ready"])
            calls.clear()
            llm_client.cooling["groq:ready"] = time.time() + 60
            with self.assertRaises(llm_client.LLMError):
                asyncio.run(llm_client.llm_chain(["groq:limited", "groq:ready"], []))
            self.assertEqual(calls, [])
        finally:
            llm_client.llm = old_llm
            llm_client.cooling.clear(); llm_client.cooling.update(old_cooling)
            llm_client.DEAD.clear(); llm_client.DEAD.update(old_dead)

    def test_shared_handler_guard_persists_unexpected_failures_for_any_channel(self):
        old_handle = app.A.handle
        old_impl = assistant_module._handle_impl
        async def broken_impl(cid, text, analysis=None):
            raise RuntimeError("unexpected handler failure")
        app.A.handle = REAL_ASSISTANT_HANDLE
        assistant_module._handle_impl = broken_impl
        token = "shared-handler-failure-test"
        try:
            response = TestClient(app.app).post("/api/chat", json={"token": token, "lang": "en", "text": "How do I renew my visa?"})
            self.assertEqual(response.status_code, 200, response.text)
            self.assertTrue(response.json().get("error"))
            messages = TestClient(app.app).get("/api/poll", params={"token": token, "after": 0}).json()["msgs"]
            self.assertTrue(any(m["role"] == "user" and m["text"] == "How do I renew my visa?" for m in messages))
            self.assertTrue(any(any(x.get("type") == "system_error" for x in m.get("sources", [])) for m in messages))
        finally:
            assistant_module._handle_impl = old_impl
            app.A.handle = old_handle

    def test_repeated_question_failure_success_failure_keeps_every_error(self):
        """The same question may fail/succeed/fail, but every error stays in the server transcript."""
        from assistant import add_msg, history
        old_handle = app.A.handle
        attempts = {"n": 0}
        async def intermittent(cid, text):
            attempts["n"] += 1
            add_msg(cid, "user", text)
            if attempts["n"] in (1, 3):
                return app.A.persist_system_error(cid, RuntimeError("provider unavailable"), code="provider_unavailable")
            mid = add_msg(cid, "bot", "Stable recovered answer")
            app.q("update conv set updated=? where id=?", app.A.now(), cid)
            app.A.bump(cid)
            return {"reply": "Stable recovered answer", "sources": [], "mid": mid, "status": "bot"}
        app.A.handle = intermittent
        token = "same-question-intermittent-test"
        client = TestClient(app.app)
        try:
            bodies = [client.post("/api/chat", json={"token": token, "lang": "ar", "text": "كيف أجدد التأشيرة؟"}) for _ in range(3)]
            self.assertTrue(all(x.status_code == 200 for x in bodies), [x.text for x in bodies])
            self.assertTrue(bodies[0].json().get("error"))
            self.assertFalse(bodies[1].json().get("error", False))
            self.assertTrue(bodies[2].json().get("error"))
            payload = client.get("/api/poll", params={"token": token, "after": 0}).json()
            messages = payload["msgs"]
            failures = [m for m in messages if any(x.get("type") == "system_error" for x in m.get("sources", []))]
            answers = [m for m in messages if m["role"] == "bot" and m["text"] == "Stable recovered answer"]
            self.assertEqual(len(failures), 2)
            self.assertEqual(len(answers), 1)
            self.assertEqual(bodies[-1].json().get("rev"), payload.get("rev"))
            cid = app.one("select id from conv where channel='web' and ext=?", token)["id"]
            ctx = history(cid, 20)
            self.assertEqual(sum(m["role"] == "user" for m in ctx), 3)
            self.assertFalse(any("Не удалось подготовить" in m["content"] or "تعذّر إعداد" in m["content"] for m in ctx))
        finally:
            app.A.handle = old_handle

    def test_translation_languages(self):
        app.bad_logins.clear(); c = TestClient(app.app); h = {"x-admin": TEST_ADMIN_TOKEN}
        langs = c.get("/admin/api/langs", headers=h).json()
        self.assertGreaterEqual(len(langs), 40)
        self.assertTrue({"fr", "es", "tr", "fa", "ur"} <= {x["code"] for x in langs})
        async def fake(msgs, *a, **k): return "Bonjour"
        old = app.small; app.small = fake
        try:
            r = c.post("/admin/api/preview", headers=h, json={"id": 1, "text": "Привет", "lang": "fr"}).json()
            self.assertEqual((r["lang"], r["text"]), ("fr", "Bonjour"))
            self.assertEqual(c.post("/admin/api/preview", headers=h, json={"text": "x", "lang": "xx"}).status_code, 400)
        finally: app.small = old

    def test_contacts_email_first(self):
        out = app.A.add_contacts("Для продления визы обратитесь в кабинет E744 [1].", "ru")
        self.assertIn("intervisa@dvfu.ru", out)
        self.assertNotIn("Телефон", out)            # e-mail only unless the student asks for a phone
        self.assertNotIn("265-24-24", out)
        with_phone = app.A.add_contacts("Для продления визы обратитесь в кабинет E744 [1].", "ru", phone=True)
        self.assertLess(with_phone.index("intervisa@dvfu.ru"), with_phone.index("Телефон:"))
        self.assertEqual(app.A.add_contacts("Пишите на intervisa@dvfu.ru (E744).", "ru"), "Пишите на intervisa@dvfu.ru (E744).")
        self.assertNotIn("interadmission", app.A.add_contacts("Общежитие: кабинет A724 этим не занимается, пишите администратору.", "ru"))
        card = app.A.contacts_text("en")
        for mail in ("interadvising@dvfu.ru", "intervisa@dvfu.ru", "interadmission@dvfu.ru", "callcenter@dvfu.ru"): self.assertIn(mail, card)
        self.assertIn("90 days", app.A.DL["en"]["rfp"])

    def test_public_queue_name_masking_keeps_surname(self):
        self.assertEqual(app.Q._mask_name("Иванов Иван Иванович"), "Иванов И. И.")
        self.assertEqual(app.Q._mask_name("Ахмед Хасан"), "Ахмед Х.")
        self.assertEqual(app.Q._mask_name("Иванов"), "Иванов")

    def test_language_normalising(self):
        self.assertEqual(app.norm_lang("fr-CA"), "fr"); self.assertEqual(app.norm_lang("zh_CN"), "zh")
        self.assertIsNone(app.norm_lang("auto")); self.assertEqual(app.norm_lang("???", "en"), "en")


    def test_english_call_preview_says_ticket_prefix_letter(self):
        from pathlib import Path
        admin_js = (Path(app.C.ROOT) / "static/admin.js").read_text(encoding="utf-8")
        self.assertIn("Number O five, please proceed to window number one.", admin_js)
        self.assertNotIn("Number O zero five, please proceed to window number one.", admin_js)

    def test_display_is_view_only_and_audio_preferences_stay_in_queue_settings(self):
        from pathlib import Path
        root = Path(app.C.ROOT)
        display_html = (root / "static/display.html").read_text(encoding="utf-8")
        display_js = (root / "static/js/display.js").read_text(encoding="utf-8")
        admin_js = (root / "static/admin.js").read_text(encoding="utf-8")
        self.assertNotIn('id="sound-enable"', display_html)
        self.assertNotIn('id="sound-state"', display_html)
        self.assertNotIn('sound-enable', display_js)
        self.assertNotIn('sound-state', display_js)
        self.assertNotRegex(display_html, r"<(?:button|input|select|textarea)\b")
        self.assertIn('Настройки очереди', admin_js)
        self.assertIn('cb("sound_ru"', admin_js)
        self.assertIn('cb("sound_en"', admin_js)
        self.assertIn('function attemptAutomaticAudio()', display_js)
        self.assertIn('function primeSpeechFromGesture()', display_js)
        self.assertIn('queue.unshift({ann: a, from: blockedAt})', display_js)
        self.assertIn('event && event.error === "not-allowed"', display_js)
        self.assertIn('freq: 783.99', display_js)
        self.assertIn('freq: 659.25', display_js)
        self.assertIn('sound_ru', admin_js)
        self.assertIn('sound_en', admin_js)
        self.assertIn('function primeQueueSpeech(synth)', admin_js)
        self.assertIn('tv9-view-only-autoplay', display_html)

    def test_queue_login_has_its_own_high_contrast_theme(self):
        from pathlib import Path
        root = Path(app.C.ROOT)
        queue_html = (root / "static/queue.html").read_text(encoding="utf-8")
        theme = (root / "static/queue-login-theme.css").read_text(encoding="utf-8")
        self.assertIn('<body class="queue-page">', queue_html)
        self.assertIn('/static/queue-login-theme.css?v=2', queue_html)
        self.assertIn('body.queue-page #login form', theme)
        self.assertIn('color: #f3fbff !important', theme)
        self.assertIn('background: linear-gradient(155deg, #103d5a', theme)
        served = TestClient(app.app).get("/static/queue-login-theme.css")
        self.assertEqual(served.status_code, 200)
        self.assertIn("#edf8fc", served.text)

    def test_public_display_ticket_numbers_are_large_and_centered(self):
        from pathlib import Path
        root = Path(app.C.ROOT)
        display_html = (root / "static/display.html").read_text(encoding="utf-8")
        display_js = (root / "static/js/display.js").read_text(encoding="utf-8")
        self.assertIn('url("/static/fefu-campus-bg.webp")', display_html)
        self.assertIn('grid-template-rows:auto minmax(0,1fr) auto', display_html)
        self.assertIn('place-items:center', display_html)
        self.assertIn('text-align:center;direction:ltr', display_html)
        self.assertIn('.ticket-number.compact', display_html)
        self.assertNotIn('position:absolute;z-index:1;top:50%', display_html)
        self.assertIn('String(t.display_no || t.no).length > 4 ? " compact" : ""', display_js)

    def test_pages_send_complete_content_length(self):
        c = TestClient(app.app, client=("127.0.0.1", 50000))
        for path in ("/", "/admin", "/queue", "/display", "/qr"):
            r = c.get(path)
            self.assertEqual(r.status_code, 200, path)
            declared = r.headers.get("content-length")
            if declared is not None:
                self.assertEqual(len(r.content), int(declared), path)

    def test_queue_only_through_telegram_and_static_assets(self):
        c = TestClient(app.app)
        self.assertEqual(c.post("/api/queue/register", json={"name":"Иванов Иван", "code":"x"}).status_code, 410)
        self.assertEqual(c.post("/api/queue/ns", json={"token":"fake"}).status_code, 410)
        for path in ("/static/fefu-campus-bg.webp", "/static/brand/fefu-logo-en.png"):
            self.assertEqual(c.get(path).status_code, 200, path)
        self.assertEqual(c.get("/static/../.env").status_code, 404)
        self.assertEqual(c.get("/q").status_code, 200)  # QR landing page exists even without the bot token


    # ------------------------------------------------------------------ v10.16: internal-network gate, CSP, /q
    GATED = ("/display", "/qr", "/api/queue/code", "/api/queue/qr.svg", "/api/queue/state")

    def test_internal_network_gate(self):
        old = app.C.DISPLAY_INTERNAL_ONLY; app.C.DISPLAY_INTERNAL_ONLY = True
        try:
            inside = TestClient(app.app, client=("192.168.1.20", 50000))
            outside = TestClient(app.app, client=("203.0.113.9", 50000))
            for path in self.GATED:
                self.assertEqual(inside.get(path).status_code, 200, "inside " + path)
                self.assertEqual(outside.get(path).status_code, 403, "outside " + path)
            # a reverse proxy header without TRUST_PROXY must fail closed (socket address is the proxy's)
            self.assertEqual(inside.get("/api/queue/code", headers={"x-forwarded-for": "203.0.113.9"}).status_code, 403)
            # public endpoints stay public
            self.assertEqual(outside.get("/api/queue/capacity").status_code, 200)
            self.assertEqual(outside.get("/q").status_code, 200)
            self.assertEqual(outside.get("/").status_code, 200)
            # the gate can be switched off explicitly
            app.C.DISPLAY_INTERNAL_ONLY = False
            self.assertEqual(outside.get("/api/queue/code").status_code, 200)
        finally:
            app.C.DISPLAY_INTERNAL_ONLY = old

    def test_internal_gate_trusted_proxy_and_staff_session(self):
        old_gate, old_proxy = app.C.DISPLAY_INTERNAL_ONLY, app.C.TRUST_PROXY
        old_token = app.C.ADMIN_TOKEN; token = "unit-test-gate-admin-token-1234567890abcdef"
        app.C.DISPLAY_INTERNAL_ONLY = True; app.C.ADMIN_TOKEN = token; app.bad_logins.clear()
        try:
            app.C.TRUST_PROXY = True
            c = TestClient(app.app, client=("10.0.0.2", 50000))  # the proxy
            self.assertEqual(c.get("/api/queue/code", headers={"x-forwarded-for": "10.1.2.3"}).status_code, 200)
            self.assertEqual(c.get("/api/queue/code", headers={"x-forwarded-for": "203.0.113.9"}).status_code, 403)
            app.C.TRUST_PROXY = False
            ext = TestClient(app.app, client=("203.0.113.9", 50000))
            self.assertEqual(ext.get("/display").status_code, 403)
            self.assertEqual(ext.post("/api/login", json={"password": token}).status_code, 200)
            self.assertEqual(ext.get("/api/queue/code").status_code, 200)  # a logged-in staff session may use it from anywhere
        finally:
            app.C.DISPLAY_INTERNAL_ONLY, app.C.TRUST_PROXY, app.C.ADMIN_TOKEN = old_gate, old_proxy, old_token
            app.bad_logins.clear()

    def test_csp_has_no_unsafe_inline_for_scripts_and_pages_have_no_inline_scripts(self):
        csp = app.SECURITY_HEADERS["Content-Security-Policy"]
        script_src = [d for d in csp.split(";") if d.strip().startswith("script-src ")][0]
        self.assertNotIn("unsafe-inline", script_src)
        self.assertIn("script-src-attr 'none'", csp)
        import glob, re as _re
        for f in glob.glob(os.path.join(app.C.STATIC_DIR, "*.html")):
            html = open(f, encoding="utf-8").read()
            for m in _re.finditer(r"<script([^>]*)>(.*?)</script>", html, _re.S):
                self.assertIn("src=", m.group(1), f"inline <script> in {os.path.basename(f)}")
            self.assertIsNone(_re.search(r"\son[a-z]+\s*=\s*[\"']", html), f"inline event handler in {os.path.basename(f)}")
            self.assertNotIn("javascript:", html)

    def test_q_entry_validates_code(self):
        c = TestClient(app.app, client=("203.0.113.9", 50000))
        good = app.Q.daily_code()
        r = c.get("/api/queue/entry", params={"c": good}).json()
        self.assertTrue(r["valid"]); self.assertEqual(r["bot_enabled"], bool(app.C.TELEGRAM_BOT_TOKEN))
        self.assertEqual(bool(r["bot_url"]), bool(app.C.TELEGRAM_BOT_TOKEN))
        bad = c.get("/api/queue/entry", params={"c": "AAAAAAAA"}).json()
        self.assertFalse(bad["valid"]); self.assertIsNone(bad["bot_url"])
        self.assertFalse(c.get("/api/queue/entry").json()["valid"])
        old = app.C.TELEGRAM_BOT_TOKEN; app.C.TELEGRAM_BOT_TOKEN = ""
        try:
            r = c.get("/api/queue/entry", params={"c": good}).json()
            self.assertTrue(r["valid"]); self.assertFalse(r["bot_enabled"]); self.assertIsNone(r["bot_url"])
            self.assertTrue(app.Q.qr_url(good, "https://x.example").startswith("https://x.example/q?c="))
        finally:
            app.C.TELEGRAM_BOT_TOKEN = old


    def test_env_fallback_fills_blank_values_without_dotenv(self):
        path = tempfile.mktemp(prefix="fefu-env-")
        key = "FEFU_ENV_FALLBACK_TEST"
        old = os.environ.get(key)
        os.environ[key] = ""
        try:
            with open(path, "w", encoding="utf-8") as f:
                f.write("# test\n" + key + "=loaded-from-file\n")
            app.C._load_env_fallback(path)
            self.assertEqual(os.environ.get(key), "loaded-from-file")
        finally:
            if old is None: os.environ.pop(key, None)
            else: os.environ[key] = old
            try: os.unlink(path)
            except OSError: pass

    def test_alert_controls_clear_false_positive_and_reopen(self):
        from db import one
        c = TestClient(app.app)
        headers = {"x-admin": TEST_ADMIN_TOKEN}
        cid = app.A.get_conv("test", "alert-control-v105", name="Alert control test")
        mid = app.A.add_msg(cid, "user", "I am sick and need medical help", level="danger", auto_level="danger", reason="health emergency", reviewed=0)

        # False-positive action clears the severity and marks the review complete.
        r = c.post("/admin/api/level", headers=headers, json={"mid": mid, "level": "normal"})
        self.assertEqual(r.status_code, 200, r.text)
        row = one("select level, reviewed, level_by, reason from msg where id=?", mid)
        self.assertEqual((row["level"], row["reviewed"], row["level_by"]), ("normal", 1, "admin"))
        self.assertIn("ложная тревога", row["reason"])

        # Staff can adjust a reviewed alert and explicitly put it back into the active queue.
        mid2 = app.A.add_msg(cid, "user", "I need help", level="hard", auto_level="hard", reason="legal / status risk", reviewed=1)
        r = c.post("/admin/api/level", headers=headers, json={"mid": mid2, "level": "reopen"})
        self.assertEqual(r.status_code, 200, r.text)
        self.assertEqual(one("select reviewed from msg where id=?", mid2)["reviewed"], 0)
        r = c.get("/admin/api/alerts", headers=headers)
        self.assertTrue(any(x["id"] == mid2 for x in r.json()))


    def test_staff_can_promote_normal_message_to_active_alert_and_clear_it(self):
        from db import one
        app.bad_logins.clear()
        c = TestClient(app.app)
        headers = {"x-admin": TEST_ADMIN_TOKEN}
        cid = app.A.get_conv("test", "manual-severity-v107", name="Manual severity test")
        mid = app.A.add_msg(cid, "user", "Please review this student message", level="normal", auto_level="normal", reviewed=0)

        # Promoting a normal message must create an active alert and apply the chosen color.
        r = c.post("/admin/api/level", headers=headers, json={"mid": mid, "level": "danger"})
        self.assertEqual(r.status_code, 200, r.text)
        row = one("select level, reviewed, level_by from msg where id=?", mid)
        self.assertEqual((row["level"], row["reviewed"], row["level_by"]), ("danger", 0, "admin"))
        self.assertTrue(any(x["id"] == mid for x in c.get("/admin/api/alerts", headers=headers).json()))

        # A staff-selected level can be changed again and then cleared to normal.
        r = c.post("/admin/api/level", headers=headers, json={"mid": mid, "level": "hard"})
        self.assertEqual(r.status_code, 200, r.text)
        self.assertEqual(one("select level, reviewed from msg where id=?", mid)["level"], "hard")
        r = c.post("/admin/api/level", headers=headers, json={"mid": mid, "level": "normal"})
        self.assertEqual(r.status_code, 200, r.text)
        row = one("select level, reviewed from msg where id=?", mid)
        self.assertEqual((row["level"], row["reviewed"]), ("normal", 1))
        self.assertFalse(any(x["id"] == mid for x in c.get("/admin/api/alerts", headers=headers).json()))

    def test_alert_controls_are_in_fixed_conversation_header_not_message_bubbles(self):
        from pathlib import Path
        root = Path(ROOT)
        admin = (root / "static" / "admin.js").read_text(encoding="utf-8")
        css = (root / "static" / "admin.css").read_text(encoding="utf-8")
        self.assertIn("chat-summary-card", admin)
        self.assertIn("getTargetMessage", admin)
        self.assertIn("summaryText(c)", admin)
        self.assertIn("const requestId = ++convOpenSeq", admin)
        self.assertIn("Ignore stale responses if the user selected another chat", admin)
        self.assertNotIn("selectTargetMessage(m)", admin)
        self.assertIn("chat-summary-shell", css)
        self.assertIn("chat-summary-meta", css)
        self.assertNotIn("alert-toolbar", admin)
        render = admin.split("function renderMsg(m) {", 1)[1].split("function showTr", 1)[0]
        self.assertNotIn("data-alert-level", render)
        self.assertNotIn("Ложная тревога", render)


    def test_conversation_header_api_returns_chat_summary_and_stable_control_target(self):
        c = TestClient(app.app)
        headers = {"x-admin": TEST_ADMIN_TOKEN}
        cid = app.A.get_conv("web", "chat-header-api-v1011", name="Header API chat")
        first = app.A.add_msg(cid, "user", "First student message", level="normal", auto_level="normal", summary="First chat summary")
        second = app.A.add_msg(cid, "user", "Urgent student message", level="danger", auto_level="danger", reason="health emergency", summary="Conversation-level medical alert")

        listed = c.get("/admin/api/convs", headers=headers)
        self.assertEqual(listed.status_code, 200)
        row = next(x for x in listed.json() if x["id"] == cid)
        self.assertIn("русская сводка появится", row["brief"])
        self.assertEqual(row["control_mid"], second)
        self.assertEqual(row["control_level"], "danger")

        original_summary = app.A.admin_summary_ru
        async def russian_summary(text, fallback=""):
            return "Студент сообщает о медицинской проблеме и просит о помощи."
        app.A.admin_summary_ru = russian_summary
        try:
            opened = c.get(f"/admin/api/conv/{cid}", headers=headers)
        finally:
            app.A.admin_summary_ru = original_summary
        self.assertEqual(opened.status_code, 200)
        conv = opened.json()["conv"]
        self.assertEqual(conv["brief"], "Студент сообщает о медицинской проблеме и просит о помощи.")
        self.assertEqual(conv["control_mid"], second)
        self.assertEqual(conv["control_level"], "danger")
        self.assertNotEqual(conv["control_mid"], first)

    def test_admin_summary_and_actions_use_separate_non_overlapping_rows(self):
        from pathlib import Path
        root = Path(ROOT)
        css = (root / "static" / "admin.css").read_text(encoding="utf-8")
        css_final = (root / "static" / "admin-layout-fix.css").read_text(encoding="utf-8")
        js = (root / "static" / "admin.js").read_text(encoding="utf-8")
        self.assertIn("grid-template-columns:minmax(0,1fr) !important", css_final)
        self.assertIn("grid-template-rows:auto auto", css_final)
        self.assertIn("overflow:visible !important", css_final)
        self.assertIn("chat-summary-actions", css_final)
        self.assertIn("max-height:none !important", css_final)
        self.assertIn("grid-template-rows:auto auto", css_final)
        self.assertIn('stage:{applicant:"Абитуриент (ещё не приехал)",arrived:"Прибыл в Россию",student:"Обучается в университете"}', js)
        self.assertIn('basis:{contract:"Договорная основа",budget:"Бюджет / квота"}', js)
        self.assertIn('"Сайт"', js)
        self.assertIn("Автоперевод всех сообщений на русский", (root / "static" / "admin.html").read_text(encoding="utf-8"))
        render = js.split("function renderMsg(m) {", 1)[1].split("function showTr", 1)[0]
        self.assertIn('["user", "bot", "staff"]', js)
        self.assertIn('if (m.orig && m.role === "staff")', render)
        self.assertIn('needsAdminRussian(m.text)', render)
        self.assertIn('isRussianAdminText(m.ru)', js)
        self.assertIn('a.text_ru', js)
        self.assertIn('Русский", en: "Английский"', js)
        self.assertIn('Автоопределение', js)


    def test_admin_summary_russian_detection_rejects_mixed_foreign_language_text(self):
        self.assertTrue(app.A.is_russian_admin_text("Студент просит о помощи в визовом отделе FEFU."))
        self.assertFalse(app.A.is_russian_admin_text("الطالب просит help with visa renewal"))
        self.assertFalse(app.A.is_russian_admin_text("学生需要 help with dormitory registration"))

    def test_admin_batch_translation_caches_russian_text_for_chat_messages(self):
        import json
        cid = app.A.get_conv("web", "admin-batch-translation", name="Batch translation")
        mid = app.A.add_msg(cid, "user", "Necesito renovar mi visa", level="normal", auto_level="normal", summary="Necesito renovar mi visa")
        original_small = app.small
        calls = []
        async def fake_small(messages, *args, **kwargs):
            calls.append(messages)
            payload = json.loads(messages[-1]["content"])
            return json.dumps({"items": [{"id": item["id"], "text_ru": "Студент хочет продлить визу."} for item in payload["items"]]}, ensure_ascii=False)
        app.small = fake_small
        try:
            response = TestClient(app.app).post("/admin/api/translate/batch", headers={"x-admin": TEST_ADMIN_TOKEN}, json={"mids": [mid]})
        finally:
            app.small = original_small
        self.assertEqual(response.status_code, 200, response.text)
        self.assertEqual(response.json()["items"], [{"id": mid, "text": "Студент хочет продлить визу."}])
        saved = app.one("select ru from msg where id=?", mid)
        self.assertEqual(saved["ru"], "Студент хочет продлить визу.")
        self.assertEqual(len(calls), 1)

    def test_alert_api_never_exposes_untranslated_foreign_message_as_admin_text(self):
        cid = app.A.get_conv("web", "admin-alert-ru-only", name="Alert language test")
        mid = app.A.add_msg(cid, "user", "学生需要帮助 with visa", level="danger", auto_level="danger", reason="health emergency", summary="Student needs assistance")
        response = TestClient(app.app).get("/admin/api/alerts", headers={"x-admin": TEST_ADMIN_TOKEN})
        self.assertEqual(response.status_code, 200, response.text)
        alert = next(item for item in response.json() if item["id"] == mid)
        self.assertIn("Сообщение на иностранном языке", alert["text_ru"])
        self.assertNotEqual(alert["text_ru"], alert["text"])

    def test_admin_language_labels_and_cached_translation_use_russian(self):
        from pathlib import Path
        js = (Path(ROOT) / "static" / "admin.js").read_text(encoding="utf-8")
        self.assertIn('en: "Английский", zh: "Китайский", ar: "Арабский"', js)
        self.assertIn('if (m.ru && isRussianAdminText(m.ru))', js)
        self.assertIn('Перевод на русский временно недоступен. Оригинал сообщения сохранён.', js)
        self.assertIn('a.text_ru', js)
        self.assertIn('msg_preview_ru', js)
        self.assertNotIn('if (m.ru && needsAdminRussian(m.ru))', js)


    def test_admin_summary_translation_failure_is_cached_and_does_not_repeat_on_each_poll(self):
        import asyncio
        cid = app.A.get_conv("web", "admin-summary-failure-cache", name="Summary fallback chat")
        app.A.add_msg(cid, "user", "I need help with my passport", level="normal", auto_level="normal", summary="I need help with my passport")
        old = app.A.admin_summary_ru
        calls = []
        async def fail_translation(text, fallback=""):
            calls.append(text)
            return "Требуется ознакомиться с сообщением студента; русская сводка временно недоступна."
        app.A.admin_summary_ru = fail_translation
        app._ADMIN_SUMMARY_FAIL_CACHE.clear()
        try:
            first = asyncio.run(app._admin_conversation_summary_ru(cid))
            second = asyncio.run(app._admin_conversation_summary_ru(cid))
        finally:
            app.A.admin_summary_ru = old
            app._ADMIN_SUMMARY_FAIL_CACHE.clear()
        self.assertIn("русская сводка временно недоступна", first)
        self.assertEqual(first, second)
        self.assertEqual(len(calls), 1)


    def test_summary_is_selected_by_conversation_not_message_click(self):
        from pathlib import Path
        root = Path(ROOT)
        admin = (root / "static" / "admin.js").read_text(encoding="utf-8")
        app_src = (root / "app.py").read_text(encoding="utf-8")
        # Selecting a conversation paints the header before awaiting message history.
        open_block = admin.split("async function openConv(cid, jumpMid) {", 1)[1].split("let curTickets", 1)[0]
        self.assertLess(open_block.index("renderHead();"), open_block.index('await api("conv/" + cid'))
        self.assertIn("cur = selected ? Object.assign({}, selected)", open_block)
        self.assertIn("summaryText(c)", admin)
        self.assertNotIn("selectTargetMessage(m)", admin)
        self.assertNotIn('el.addEventListener("click", e => {', admin.split("function renderMsg(m) {", 1)[1].split("function showTr", 1)[0])
        self.assertIn("control_mid", app_src)
        self.assertIn("control_level", app_src)

    def test_admin_preferences_cannot_abort_login_script(self):
        from pathlib import Path
        root = Path(ROOT)
        admin = (root / "static" / "admin.js").read_text(encoding="utf-8")
        self.assertIn("function readAdminConfig()", admin)
        self.assertIn("readAdminConfig());", admin)
        self.assertNotIn('JSON.parse(localStorage.admCfg || "{}")', admin)
        self.assertIn('$("lf").addEventListener("submit", doLogin);', admin)

    def test_header_script_is_cache_busted_and_list_selection_is_delegated(self):
        from pathlib import Path
        root = Path(ROOT)
        html = (root / "static" / "admin.html").read_text(encoding="utf-8")
        admin = (root / "static" / "admin.js").read_text(encoding="utf-8")
        self.assertIn('admin.js?v=10.25-durable-errors-notification-portal-retry', html)
        self.assertIn('admin-layout-fix.css?v=10.23-chat-summary-layout', html)
        self.assertIn('list.addEventListener("click", event => {', admin)
        self.assertIn('event.target.closest("button.ci[data-id]")', admin)
        self.assertIn('openConv(cid);', admin)
        self.assertIn('renderHead();', admin.split('async function openConv(cid, jumpMid) {', 1)[1].split('let curTickets', 1)[0])

    def test_student_boot_restores_persisted_error_and_revision_without_initial_clear(self):
        from pathlib import Path
        js = (Path(ROOT) / "static" / "js" / "index-app.js").read_text(encoding="utf-8")
        html = (Path(ROOT) / "static" / "index.html").read_text(encoding="utf-8")
        self.assertIn("index-app.js?v=10.25-durable-errors", html)
        boot = js.split("/* ---------- boot ---------- */", 1)[1]
        self.assertIn('if (d.rev !== undefined) localStorage.rev = String(d.rev);', boot)
        self.assertIn('error:systemError', boot)
        self.assertIn('loadLocalClientErrors();', boot)
        self.assertIn('sessionStorage.setItem(clientErrorStorageKey()', js)
        self.assertIn('if (!token) token = localStorage.tok = makeClientToken();', js)
        send = js.split("async function send(text, human, confirm) {", 1)[1].split("async function poll()", 1)[0]
        self.assertIn('if (d.rev !== undefined) localStorage.rev = String(d.rev)', send)

    def test_student_chat_anchor_and_typing_replacement_flow(self):
        from pathlib import Path
        root = Path(ROOT)
        js = (root / "static" / "js" / "index-app.js").read_text(encoding="utf-8")
        html = (root / "static" / "index.html").read_text(encoding="utf-8")
        css = (root / "static" / "visual-refresh.css").read_text(encoding="utf-8")
        send = js.split("async function send(text, human, confirm) {", 1)[1].split("async function poll()", 1)[0]
        typing = js.split("function typing(on) {", 1)[1].split("function setBusy(b)", 1)[0]
        self.assertIn('requestAnchor = addMsg("user", text, {scroll: false})', send)
        self.assertIn("scrollToMsg(requestAnchor)", send)
        self.assertIn("replaceTyping: true", send)
        self.assertIn("typ.replaceWith(el)", js)
        self.assertNotIn("scrollToMsg(replyEl)", send)
        self.assertIn("chatPostInFlight = true", send)
        self.assertIn("flushDeferredPollMessages()", send)
        poll = js.split("async function poll() {", 1)[1].split("async function loadCfg()", 1)[0]
        self.assertIn("if (chatPostInFlight) { deferPollMessages(d.msgs); return; }", poll)
        self.assertIn("if (!token || pollInFlight) return;", poll)
        self.assertIn("appendPolledMessages(d.msgs, true)", poll)
        self.assertIn("seenServerMessageIds.has(id)", js)
        self.assertIn("function appendPolledMessages(messages, allowStick)", js)
        self.assertIn("function deferPollMessages(messages)", js)
        self.assertIn("function flushDeferredPollMessages()", js)
        self.assertIn('space.id = "chat-anchor-space"', js)
        self.assertIn("log.scrollTo({top: Math.min(maxTop, top), behavior})", js)
        self.assertIn("chatGeneration++", js)
        self.assertNotIn("scrollToMsg(firstNew)", poll)
        self.assertNotIn("else if (d.msgs && d.msgs.length) scrollLog()", poll)
        self.assertNotIn("scrollLog();", typing)
        self.assertIn('#typ.typing{', css)
        self.assertIn('position:relative!important', css)
        self.assertIn('overflow-anchor:none', css)
        self.assertIn('visual-refresh.css?v=10.25-durable-errors', html)
        self.assertIn('index-app.js?v=10.25-durable-errors', html)

    def test_student_controls_have_theme_aware_hover_and_focus_states(self):
        from pathlib import Path
        css = (Path(ROOT) / "static" / "visual-refresh.css").read_text(encoding="utf-8")
        self.assertIn(':root[data-theme="dark"]', css)
        self.assertIn('--ui-hover-bg:', css)
        self.assertIn('--ui-hover-shadow:', css)
        self.assertIn('.ghost:not(:disabled):hover', css)
        self.assertIn('.chip:hover,.tbtn:hover,.btn:not(:disabled):hover,.topic:hover', css)
        self.assertIn('button:focus-visible,a:focus-visible', css)
        self.assertIn('prefers-reduced-motion:reduce', css)

    def test_student_assistant_wording_and_fixed_alert_summary_are_present(self):
        from pathlib import Path
        root = Path(ROOT)
        texts = (root / "texts.py").read_text(encoding="utf-8")
        index = (root / "static" / "index.html").read_text(encoding="utf-8") + (__import__("pathlib").Path(ROOT) / "static/js/index-app.js").read_text(encoding="utf-8")
        admin = (root / "static" / "admin.js").read_text(encoding="utf-8")
        html = (root / "static" / "admin.html").read_text(encoding="utf-8")
        self.assertIn("chat-summary-shell", html)
        self.assertIn("10.23-chat-summary-layout", html)
        self.assertIn("Помощник для иностранных студентов", texts)
        self.assertNotIn("Помощник офиса иностранных студентов", texts)
        self.assertIn("مساعد للطلاب الأجانب", texts)
        self.assertIn("Помощник для иностранных студентов", index)
        self.assertNotIn('chatTitle:"Помощник офиса иностранных студентов"', index)
        for control in ("Сводка", "Ложная тревога", "Обработано", "Вернуть в активные"):
            self.assertIn(control, admin)

    def test_short_and_template_secrets_are_disabled(self):
        self.assertFalse(app.secret_configured("short"))
        self.assertFalse(app.secret_configured("replace-with-a-unique-random-secret-at-least-32-characters"))
        self.assertFalse(app.secret_configured("CHANGE-ME"))
        self.assertTrue(app.secret_configured("this-is-a-long-randomized-test-secret-value-32+"))

    def test_short_admin_token_gives_clear_login_error(self):
        app.bad_logins.clear(); c = TestClient(app.app)
        old = app.C.ADMIN_TOKEN
        app.C.ADMIN_TOKEN = "Fefu-Admin-2026"
        try:
            r = c.post("/api/login", json={"password": "Fefu-Admin-2026"})
            self.assertEqual(r.status_code, 503)
            self.assertIn("ADMIN_TOKEN", r.json()["detail"])
            self.assertEqual(len(app.bad_logins.get("testclient", [])), 0)
        finally:
            app.C.ADMIN_TOKEN = old

    def test_min_secret_len_is_configurable(self):
        old_len, old_tok = app.C.MIN_SECRET_LEN, app.C.ADMIN_TOKEN
        app.C.MIN_SECRET_LEN = 12; app.C.ADMIN_TOKEN = "Fefu-Admin-2026"
        try:
            app.bad_logins.clear(); c = TestClient(app.app)
            r = c.post("/api/login", json={"password": "Fefu-Admin-2026"})
            self.assertEqual(r.status_code, 200)
            self.assertEqual(c.get("/api/me").status_code, 200)
        finally:
            app.C.MIN_SECRET_LEN, app.C.ADMIN_TOKEN = old_len, old_tok

    def test_login_lockout_can_be_disabled(self):
        old = app.C.LOGIN_LOCKOUT
        app.C.LOGIN_LOCKOUT = False
        try:
            app.bad_logins.clear(); c = TestClient(app.app)
            for _ in range(8):
                self.assertEqual(c.post("/api/login", json={"password": "x"}).status_code, 401)
            r = c.post("/api/login", json={"password": TEST_ADMIN_TOKEN})
            self.assertEqual(r.status_code, 200)
        finally:
            app.C.LOGIN_LOCKOUT = old

    def test_admin_js_has_no_early_top_level_tdz(self):
        from pathlib import Path
        src = (Path(ROOT) / "static" / "admin.js").read_text(encoding="utf-8")
        self.assertLess(src.index("let conversationListBound"), src.index("bindConversationList();"))

    def test_admin_js_render_side_has_no_undefined_msgs(self):
        from pathlib import Path
        src = (Path(ROOT) / "static" / "admin.js").read_text(encoding="utf-8")
        self.assertNotIn("(msgs||[])", src)
        self.assertIn("safeRender(renderSide)", src)

    def test_path_security_headers_use_raw_asgi_path(self):
        c = TestClient(app.app)
        # A malformed Host header must not make an authenticated API route look like
        # a non-API path to the response security middleware.
        r = c.get("/admin/api/stats", headers={"host": "example.test/not-admin?x=1"})
        self.assertIn(r.status_code, (401, 403))
        self.assertEqual(r.headers.get("cache-control"), "no-store")

    def test_chat_rate_limiter_has_bounded_key_memory(self):
        app.hits.clear()
        for i in range(21000):
            app.limited("unique-" + str(i), 100)
        self.assertLessEqual(len(app.hits), 20000)
        app.hits.clear()

    def test_queue_role_cannot_access_admin_api_and_body_limit(self):
        c = TestClient(app.app)
        old_queue = app.C.QUEUE_TOKEN
        app.C.QUEUE_TOKEN = "unit-test-queue-token-32-characters-or-more!"
        try:
            r = c.post("/api/queue/login", json={"password": "unit-test-queue-token-32-characters-or-more!"})
            self.assertEqual(r.status_code, 200, r.text)
            csrf = r.json()["csrf"]
            self.assertEqual(r.json()["role"], "queue")
            self.assertEqual(c.get("/admin/api/queue").status_code, 200)
            self.assertEqual(c.get("/admin/api/stats").status_code, 403)
            self.assertEqual(c.get("/admin/api/cache").status_code, 403)
            self.assertEqual(c.post("/api/logout", headers={"x-csrf": csrf}).status_code, 200)
            self.assertEqual(c.get("/admin/api/queue").status_code, 401)
        finally:
            app.C.QUEUE_TOKEN = old_queue
        large = c.post("/api/chat", json={"text": "x" * (app.C.MAX_BODY_BYTES + 100), "token": "oversize"})
        self.assertEqual(large.status_code, 413)

    def test_delayed_rating_is_sent_after_three_minutes_without_closing_chat(self):
        import asyncio, telegram
        from db import q, one, now, rows
        cid = app.A.get_conv("telegram", "rating-test")
        mid = app.A.add_msg(cid, "bot", "Last assistant reply")
        q("update msg set ts=? where id=?", now() - 181, mid)
        q("update conv set status='bot' where id=?", cid)
        sent = []
        old_send = telegram.tg_send
        async def capture(chat, text, keyboard=None, **kwargs):
            sent.append((chat, text, keyboard)); return True
        telegram.tg_send = capture
        try:
            self.assertEqual(asyncio.run(telegram.process_due_ratings()), 1)
            # The 15-second worker must not send the same rating prompt repeatedly.
            self.assertEqual(asyncio.run(telegram.process_due_ratings()), 0)
        finally: telegram.tg_send = old_send
        conv = one("select status from conv where id=?", cid)
        history = rows("select role,text from msg where conv=? order by id", cid)
        self.assertEqual(conv["status"], "bot")
        self.assertTrue(any("rate" in str(button.get("callback_data")) for row in sent[0][2] for button in row))
        self.assertTrue(any(x["text"] == "Last assistant reply" for x in history))
        self.assertTrue(any("rate this conversation" in x["text"].lower() for x in history))
        rating_mid = one("select id from msg where conv=? order by id desc limit 1", cid)["id"]
        self.assertTrue(app.A.save_feedback(cid, rating_mid, 5))
        self.assertEqual(one("select val from fb where msg=?", rating_mid)["val"], 5)
        # Rating submission must not prevent a new student message from being handled.
        old_handle = app.A.handle
        async def fake_handle(target, text):
            app.A.add_msg(target, "user", text)
            app.A.add_msg(target, "bot", "Follow-up accepted")
            return {"reply": "Follow-up accepted", "status": "bot"}
        app.A.handle = fake_handle
        try:
            response = TestClient(app.app).post("/api/chat", json={"token": "rating-test-web", "text": "Can I ask another question?", "lang": "en"})
            self.assertEqual(response.status_code, 200, response.text)
        finally: app.A.handle = old_handle
        poll = TestClient(app.app).get("/api/poll", params={"token": "rating-test-web"}).json()
        self.assertEqual(poll["status"], "bot")
        self.assertIn("Follow-up accepted", [m["text"] for m in poll["msgs"]])

    def test_web_conversation_rating_is_persisted_and_analytics_separates_votes(self):
        from db import one
        c = TestClient(app.app)
        cid = app.A.get_conv("web", "web-rating-persist-v1010", name="Web rating persistence")
        prompt_mid = app.A.add_msg(cid, "bot", "Please rate this conversation from 1 to 5:", sources=[{"type": "rating_request"}])
        before = c.get("/admin/api/analytics", headers={"x-admin": TEST_ADMIN_TOKEN}).json()
        saved = c.post("/api/feedback", json={"token": "web-rating-persist-v1010", "mid": prompt_mid, "val": 5, "kind": "rating"})
        self.assertEqual(saved.status_code, 200, saved.text)
        self.assertTrue(saved.json()["ok"])
        stored = one("select val,kind from fb where msg=?", prompt_mid)
        self.assertEqual((stored["val"], stored["kind"]), (5, "rating"))

        # A normal thumbs-up on an answer remains a vote, not a 1-star rating.
        answer_mid = app.A.add_msg(cid, "bot", "A helpful answer")
        vote = c.post("/api/feedback", json={"token": "web-rating-persist-v1010", "mid": answer_mid, "val": 1, "kind": "vote"})
        self.assertEqual(vote.status_code, 200, vote.text)
        analytics = c.get("/admin/api/analytics", headers={"x-admin": TEST_ADMIN_TOKEN}).json()
        self.assertEqual(analytics["rating_count"], before["rating_count"] + 1)
        self.assertEqual(analytics["rating_dist"]["5"], before["rating_dist"]["5"] + 1)
        self.assertEqual(analytics["up"], before["up"] + 1)
        detail = next(x for x in analytics["rating_detail"] if x["msg"] == prompt_mid)
        self.assertEqual(detail["val"], 5)
        conversation = c.get(f"/admin/api/conv/{cid}", headers={"x-admin": TEST_ADMIN_TOKEN}).json()
        persisted_message = next(x for x in conversation["msgs"] if x["id"] == prompt_mid)
        self.assertEqual((persisted_message["fb"], persisted_message["fb_kind"]), (5, "rating"))

    def test_rating_endpoint_rejects_non_rating_message(self):
        c = TestClient(app.app)
        cid = app.A.get_conv("web", "web-rating-invalid-v1010", name="Not a rating prompt")
        mid = app.A.add_msg(cid, "bot", "Ordinary assistant answer")
        response = c.post("/api/feedback", json={"token": "web-rating-invalid-v1010", "mid": mid, "val": 5, "kind": "rating"})
        self.assertEqual(response.status_code, 400)

    def test_legacy_telegram_rating_rows_are_migrated_by_prompt_marker(self):
        from db import q, one, now, init
        cid = app.A.get_conv("telegram", "legacy-rating-migration-v1010")
        mid = app.A.add_msg(cid, "bot", "Please rate this conversation", sources=[{"type": "rating_request"}])
        q("insert or replace into fb(msg,conv,val,ts,kind) values(?,?,?,?,?)", mid, cid, 4, now(), "vote")
        init()
        self.assertEqual(one("select kind from fb where msg=?", mid)["kind"], "rating")

    def test_rating_ui_is_larger_and_sends_explicit_rating_kind(self):
        from pathlib import Path
        index = (Path(app.C.STATIC_DIR) / "index.html").read_text(encoding="utf-8") + (__import__("pathlib").Path(ROOT) / "static/js/index-app.js").read_text(encoding="utf-8")
        brand = (Path(app.C.STATIC_DIR) / "brand.css").read_text(encoding="utf-8")
        admin = (Path(app.C.STATIC_DIR) / "admin.css").read_text(encoding="utf-8")
        admin_js = (Path(app.C.STATIC_DIR) / "admin.js").read_text(encoding="utf-8")
        self.assertIn('kind:"rating"', index)
        self.assertIn('isRatingPrompt ? " rating-prompt" : ""', index)
        self.assertIn('" rating-prompt"', index)
        self.assertIn('flex:0 0 48px;width:48px;min-width:48px;height:48px', brand)
        self.assertIn('.rating-prompt .md{font-size:17px', brand)
        self.assertIn('font-size:13.5px;font-weight:600', admin)
        self.assertIn('m.fb_kind==="rating"', admin_js)

    def test_unavailable_advisor_does_not_accept_handoff(self):
        import asyncio
        from db import one
        cid = app.A.get_conv("web", "advisor-unavailable-handoff", name="Unavailable advisor")
        old_online = app.A.kv("online", "0")
        old_mode = app.A.kv("online_mode", "auto")
        old_send = app.A.staff_send
        sent = []
        async def capture(message): sent.append(message); return True
        app.A.staff_send = capture
        app.A.set_online(False, old_mode)
        try:
            asked = asyncio.run(app.A.request_human(cid))
            self.assertFalse(asked.get("ask", False))
            self.assertEqual(one("select status from conv where id=?", cid)["status"], "bot")
            transferred = asyncio.run(app.A.transfer(cid))
            self.assertEqual(transferred["status"], "bot")
            self.assertEqual(one("select status from conv where id=?", cid)["status"], "bot")
            self.assertEqual(sent, [])
        finally:
            app.A.staff_send = old_send
            app.A.kv_set("online", old_online)
            app.A.kv_set("online_mode", old_mode)


    def test_v108_advisor_availability_controls_match_student_page(self):
        from pathlib import Path
        c = TestClient(app.app)
        headers = {"x-admin": TEST_ADMIN_TOKEN}
        old_online = app.A.kv("online", "0")
        old_mode = app.A.kv("online_mode", "auto")
        old_hours = app.C.WORK_HOURS
        try:
            app.C.WORK_HOURS = "00:00-23:59"
            # The selected mode must be persisted when enabling via the quick toggle.
            r = c.post("/admin/api/online", headers=headers, json={"online": True, "mode": "always", "note": "UI test"})
            self.assertEqual(r.status_code, 200, r.text)
            self.assertTrue(r.json()["avail"]["available"])
            self.assertEqual(r.json()["avail"]["mode"], "always")
            client_cfg = c.get("/api/config", params={"lang": "en"}).json()
            self.assertTrue(client_cfg["available"])
            self.assertEqual(client_cfg["avail"]["mode"], "always")

            # Turning it off changes the same public value consumed by the client status pill.
            r = c.post("/admin/api/online", headers=headers, json={"online": False, "mode": "always", "note": "UI test"})
            self.assertEqual(r.status_code, 200, r.text)
            self.assertFalse(r.json()["avail"]["available"])
            self.assertFalse(c.get("/api/config", params={"lang": "en"}).json()["available"])

            root = Path(app.C.ROOT)
            admin_js = (root / "static/admin.js").read_text(encoding="utf-8")
            client_html = (root / "static/index.html").read_text(encoding="utf-8") + (root / "static/js/index-app.js").read_text(encoding="utf-8")
            admin_css = (root / "static/admin-layout-fix.css").read_text(encoding="utf-8")
            self.assertIn('const on = !!av.available', admin_js)
            self.assertIn('$("omode").value, $("onote").value', admin_js)
            self.assertIn('id="pill" type="button" disabled', client_html)
            self.assertIn('send(null, true)', client_html)
            self.assertIn('advisor.disabled = !cfg.available || locked || status !== "bot" || ask', client_html)
            self.assertIn('cache:"no-store"', client_html)
            self.assertIn('flex-flow:row nowrap !important', admin_css)
        finally:
            app.C.WORK_HOURS = old_hours
            app.A.kv_set("online", old_online)
            app.A.kv_set("online_mode", old_mode)

    def test_web_rating_prompt_keeps_chat_open_and_is_visible(self):
        import asyncio, telegram
        from db import q, one, now
        from pathlib import Path
        cid = app.A.get_conv("web", "web-rating-closed-state", name="Web rating state")
        mid = app.A.add_msg(cid, "bot", "Last answer before rating")
        q("update msg set ts=? where id=?", now() - 181, mid)
        q("update conv set status='bot' where id=?", cid)
        old_send = telegram.tg_send
        async def capture(*a, **k): return True
        telegram.tg_send = capture
        try:
            asyncio.run(telegram.process_due_ratings())
        finally:
            telegram.tg_send = old_send
        poll = TestClient(app.app).get("/api/poll", params={"token": "web-rating-closed-state"}).json()
        self.assertEqual(poll["status"], "bot")
        self.assertTrue(any(x.get("type") == "rating_request" for m in poll["msgs"] for x in (m.get("sources") or [])))
        index = (Path(app.C.STATIC_DIR) / "index.html").read_text(encoding="utf-8") + (__import__("pathlib").Path(ROOT) / "static/js/index-app.js").read_text(encoding="utf-8")
        self.assertIn('isRatingPrompt ? " rating-prompt" : ""', index)
        self.assertIn('const locked = b || status === "closed"', index)
        self.assertNotIn("update conv set status='closed'", Path(ROOT, "telegram.py").read_text(encoding="utf-8"))

    def test_rating_buttons_have_isolated_rtl_safe_layout(self):
        from pathlib import Path
        index = (Path(app.C.STATIC_DIR) / "index.html").read_text(encoding="utf-8") + (__import__("pathlib").Path(ROOT) / "static/js/index-app.js").read_text(encoding="utf-8")
        css = (Path(app.C.STATIC_DIR) / "brand.css").read_text(encoding="utf-8")
        self.assertIn('class="rate-stars" dir="ltr"', index)
        self.assertNotIn('class="acts rate-stars"', index)
        self.assertIn('flex:0 0 42px;width:42px;min-width:42px;height:42px', index)
        self.assertIn('direction:ltr;unicode-bidi:isolate', index)
        self.assertIn('.rate-stars button', css)
        self.assertIn('flex:0 0 48px', css)

    def test_queue_search_avoids_infix_false_matches_and_supports_typing_errors(self):
        import subprocess
        from pathlib import Path
        source = (Path(ROOT) / "static/admin.js").read_text(encoding="utf-8")
        start = source.index("const normSearch =")
        end = source.index("const NAMES =", start)
        helper = source[start:end] + "\nglobalThis.matchesStaffSearch = matchesStaffSearch;"
        script = """
const vm = require('vm');
const ctx = {};
vm.runInNewContext(process.argv[1], ctx);
const checks = {
  passportDoesNotMatchSport: !ctx.matchesStaffSearch('passport', 'Sport facilities'),
  passportMatchesExact: ctx.matchesStaffSearch('passport', 'Passport document'),
  transpositionTypoMatches: ctx.matchesStaffSearch('passprot', 'Passport document'),
  arabicNormalization: ctx.matchesStaffSearch('تأشيرة', 'التأشيره'),
  phoneDigitsMatch: ctx.matchesStaffSearch('79991234567', '+7 (999) 123-45-67')
};
process.stdout.write(JSON.stringify(checks));
"""
        result = subprocess.run(["node", "-e", script, helper], capture_output=True, text=True, timeout=10)
        self.assertEqual(result.returncode, 0, result.stderr)
        import json
        checks = json.loads(result.stdout)
        self.assertTrue(all(checks.values()), checks)

    def test_paths_are_resolved_relative_to_project_not_current_directory(self):
        import os
        self.assertTrue(os.path.isabs(app.C.DB_FILE))
        self.assertTrue(os.path.isabs(app.C.KNOWLEDGE_DIR))
        self.assertTrue(os.path.isabs(app.C.TARIFF_FILE))
        self.assertTrue(os.path.isabs(app.C.FIXED_FACTS_FILE))

    def test_queue_student_cards_and_action_buttons_are_larger(self):
        from pathlib import Path
        css = (Path(ROOT) / "static/admin-layout-fix.css").read_text(encoding="utf-8")
        self.assertIn(".qtbl .acts button{min-height:38px", css)
        self.assertIn(".preq{gap:12px;min-height:82px", css)
        self.assertIn("@media(max-width:900px)", css)
        self.assertIn(".qtbl tr{display:grid", css)

    def test_markdown_renderer_escapes_before_formatting_and_status_dot_is_green(self):
        from pathlib import Path
        js = (Path(app.C.STATIC_DIR) / "admin.js").read_text()
        css = (Path(app.C.STATIC_DIR) / "admin.css").read_text()
        self.assertIn('x.replace(/\\*\\*(.+?)\\*\\*/gs, "<strong>$1</strong>")', js)
        self.assertIn('${safeMarkdown(m.text)}', js)
        self.assertIn('#onb.on:before{background:#31d27c', css)
        self.assertIn('function safeMarkdown(s)', js)

    def test_non_russian_replies_remove_cyrillic_and_preserve_contacts(self):
        import asyncio, re
        original = (
            "المسؤولة الأولى: Петухова Евгения Владимировна\n"
            "البريد الإلكتروني: korpus_8.2@dvfu.ru\n"
            "الهاتف: 8-924-249-90-02"
        )
        async def translated(messages, *args, **kwargs):
            prompt = messages[0]["content"]
            self.assertIn("ZERO Cyrillic characters", prompt)
            text = messages[-1]["content"]
            tokens = re.findall(r"ZXQKEEP\d{3}QXZ", text)
            self.assertEqual(len(tokens), 2)
            return ("المسؤولة الأولى: بيتوخوفا يفغينيا فلاديميروفنا\n"
                    "البريد الإلكتروني: " + tokens[0] + "\nالهاتف: " + tokens[1])
        old = app.A.small
        app.A.small = translated
        try:
            result = asyncio.run(app.A.localize_cyrillic_leaks(original, "ar"))
        finally:
            app.A.small = old
        self.assertNotRegex(result, r"[\u0400-\u04FF]")
        self.assertIn("korpus_8.2@dvfu.ru", result)
        self.assertIn("8-924-249-90-02", result)
        self.assertIn("بيتوخوفا يفغينيا فلاديميروفنا", result)

    def test_russian_replies_are_not_modified_by_cyrillic_guard(self):
        import asyncio
        original = "Ответ: Петухова Евгения Владимировна"
        result = asyncio.run(app.A.localize_cyrillic_leaks(original, "ru"))
        self.assertEqual(result, original)

if __name__ == "__main__": unittest.main()
