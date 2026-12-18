"""Fake Telegram Bot API + fake OpenAI-compatible LLM, used by the end-to-end tests (no real network, no tokens spent)."""
import asyncio, json, re, threading, time

import uvicorn
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse


class FakeTelegram:
    def __init__(self, port):
        self.port = port
        self.updates = {}          # token -> list
        self.log = []              # {token, method, params, ts}
        self.mid = 1000
        self.lock = threading.Lock()
        self.app = FastAPI()
        a = self.app

        @a.post("/_push/{token}")
        async def push(token: str, req: Request):
            u = await req.json()
            with self.lock:
                self.updates.setdefault(token, []).append(u)
            return {"ok": True}

        @a.get("/_log")
        def log(token: str = "", method: str = "", chat: str = ""):
            with self.lock:
                return [x for x in self.log if (not token or x["token"] == token) and (not method or x["method"] == method)
                        and (not chat or str((x["params"] or {}).get("chat_id")) == str(chat))]

        @a.post("/_clear")
        def clear():
            with self.lock: self.log.clear()
            return {"ok": True}

        @a.post("/bot{token}/{method}")
        async def call(token: str, method: str, req: Request):
            try: params = await req.json()
            except Exception: params = {}
            if method == "getUpdates":
                off = params.get("offset") or 0
                for _ in range(100):  # ~5 s long-poll
                    with self.lock:
                        ups = self.updates.setdefault(token, [])
                        left = [u for u in ups if u["update_id"] >= off]
                        if left or not ups: break
                    await asyncio.sleep(0.05)
                with self.lock:
                    ups = self.updates.setdefault(token, [])
                    left = [u for u in ups if u["update_id"] >= off]
                    self.updates[token] = [u for u in ups if u["update_id"] >= off]
                return {"ok": True, "result": left}
            with self.lock:
                self.mid += 1
                mid = self.mid
                self.log.append(dict(token=token, method=method, params=params, ts=time.time(), mid=mid))
            if method == "getMe": return {"ok": True, "result": {"id": 1, "is_bot": True, "first_name": "Fake", "username": "fake_" + token}}
            if method == "sendMessage":
                if not params.get("text"): return {"ok": False, "description": "Bad Request: message text is empty"}
                if params.get("reply_markup") is None and "reply_markup" in params: return {"ok": False, "description": "Bad Request: object expected"}
                return {"ok": True, "result": {"message_id": mid, "chat": {"id": params.get("chat_id")}}}
            return {"ok": True, "result": True}

    def serve(self):
        t = threading.Thread(target=lambda: uvicorn.run(self.app, host="127.0.0.1", port=self.port, log_level="warning"), daemon=True)
        t.start()
        for _ in range(100):
            try:
                import httpx
                httpx.get(f"http://127.0.0.1:{self.port}/_log", timeout=1); return self
            except Exception: time.sleep(0.05)
        raise RuntimeError("fake telegram did not start")

    # ---- helpers for the tests
    def sent(self, token, chat=None, contains=None):
        with self.lock:
            out = [x for x in self.log if x["token"] == token and x["method"] == "sendMessage"
                   and (chat is None or str(x["params"].get("chat_id")) == str(chat)) and (contains is None or contains in (x["params"].get("text") or ""))]
            return out

    def last(self, token, chat):
        s = self.sent(token, chat)
        return s[-1]["params"] if s else None


class FakeLLM:
    def __init__(self, port):
        self.port = port
        self.calls = []
        self.lock = threading.Lock()
        self.fail = False
        a = self.app = FastAPI()

        @a.get("/_calls")
        def calls(kind: str = ""):
            with self.lock: return [c for c in self.calls if not kind or c["kind"] == kind]

        @a.post("/_clear")
        def clear():
            with self.lock: self.calls.clear()
            return {"ok": True}

        @a.post("/_fail")
        async def fail(req: Request):
            b = await req.json(); self.fail = bool(b.get("fail")); return {"ok": True}

        @a.post("/v1/chat/completions")
        async def chat(req: Request):
            b = await req.json(); msgs = b.get("messages") or []
            sysm = " ".join(m.get("content") or "" for m in msgs if m.get("role") == "system")
            user = " ".join(m.get("content") or "" for m in msgs if m.get("role") == "user")
            kind = self.kind(sysm)
            with self.lock:
                self.calls.append(dict(kind=kind, model=b.get("model"), sys=sysm[:200], sys_full=sysm[:4000], user=user[:400], ts=time.time()))
            if self.fail: return JSONResponse({"error": {"message": "boom"}}, status_code=500)
            content = self.answer(kind, user, sysm)
            return {"id": "x", "object": "chat.completion", "model": b.get("model"), "choices": [{"index": 0, "message": {"role": "assistant", "content": content}, "finish_reason": "stop"}],
                    "usage": {"prompt_tokens": 100, "completion_tokens": 50, "total_tokens": 150}}

    @staticmethod
    def kind(s):
        if "You are the analyst" in s: return "router"
        if "strict fact-checker" in s: return "verify"
        if "follow-up question" in s: return "follow"
        if "You curate the verified answer bank" in s: return "curator"
        if "You curate the FAQ" in s: return "faqcurator"
        if "Translate the user's text" in s: return "translate"
        if "Return ONLY JSON" in s and "ISO 639-1 code of the language" in s: return "langdetect"
        if "You are \"FEFU Guide\"" in s and "briefly and warmly" in s: return "chit"
        if "You are \"FEFU Guide\"" in s: return "answer"
        if "Return ONLY JSON" in s: return "other_json"
        return "other"

    @staticmethod
    def detect_lang(t):
        if re.search(r"[\u0600-\u06FF]", t): return "ar"
        if re.search(r"[\u4e00-\u9fff]", t): return "zh"
        if re.search(r"[\u0400-\u04ff]", t): return "ru"
        return "en"

    def answer(self, kind, user, sysm):
        last = user.strip().split("\n")[-1][:120] if kind != "answer" else user.strip().split("\n")[-1][:200]
        if kind == "router":
            txt = last
            lang = self.detect_lang(txt)
            intent = "question"
            if re.search(r"\b(hi|hello|hey|привет|здравствуй)\b", txt, re.I): intent = "chitchat"
            if re.search(r"\b(human|advisor|человек|консультант|مستشار)\b", txt, re.I): intent = "human"
            risk, reason = "normal", ""
            if "__danger__" in txt: risk, reason = "danger", "угроза"
            if "__hard__" in txt: risk, reason = "hard", "сложная ситуация"
            if re.search(r"fine|штраф|оштрафовал|غرامة", txt, re.I): reason = "legal / status risk"  # keyword already gives hard
            return json.dumps({"lang": lang, "intent": intent, "analysis": "Student asks a question about university rules.", "question_type": "simple", "parts": [],
                               "conditions": "", "risk": risk, "risk_reason": reason, "risk_confidence": "high",
                               "summary": f"Вопрос: {txt[:80]}" if intent == "question" else "", "search_query": txt[:100], "search_ru": "продление визы" if "visa" in txt.lower() or "виз" in txt.lower() else txt[:100],
                               "docs": [1], "sub_queries": [], "canonical": txt[:100], "clarify": ""})
        if kind == "verify": return json.dumps({"ok": True, "fixed": ""})
        if kind == "follow": return json.dumps({"questions": ["А сколько это стоит?", "Какие документы нужны?"]})
        if kind == "curator":
            new = re.search(r"NEW: (.*?)\n", user)
            q_ = (new.group(1) if new else last)[:200]
            return json.dumps({"valid": True, "match_id": None, "en": q_, "ru": q_, "zh": q_, "ar": q_})
        if kind == "faqcurator": return json.dumps({"valid": True, "match_id": None, "en": "Q?", "ru": "В?", "zh": "问?", "ar": "س؟"})
        if kind == "translate": return "[RU] " + last
        if kind == "langdetect": return json.dumps({"lang": self.detect_lang(last)})
        if kind == "chit": return "Hello! How can I help you today?"
        if kind == "answer": return "Это подробный тестовый ответ по официальным документам университета: сначала подготовьте действующий паспорт и комплект документов, затем обратитесь в офис виз и регистраций для оформления продления. Сроки подачи зависят от даты окончания визы и должны быть подтверждены специалистом [1].\n\n- Подготовьте паспорт и документы [1].\n- Обратитесь в офис заранее [1]."
        return "OK"

    def serve(self):
        t = threading.Thread(target=lambda: uvicorn.run(self.app, host="127.0.0.1", port=self.port, log_level="warning"), daemon=True)
        t.start()
        for _ in range(100):
            try:
                import httpx
                httpx.get(f"http://127.0.0.1:{self.port}/_calls", timeout=1); return self
            except Exception: time.sleep(0.05)
        raise RuntimeError("fake llm did not start")
