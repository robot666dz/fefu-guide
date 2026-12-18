"""Telegram layer: student bot (questions + queue); staff work is handled in the admin panel."""
import asyncio, json, re, secrets, time
from collections import defaultdict

import httpx

import assistant as A
import config as C
import qsystem as Q
import severity
import texts as TX
from db import q, rows, one, kv, kv_set, kv_json, now
from textfmt import tg_html, tg_chunks, plain_text
from texts import tr, norm_lang


class Bot:
    def __init__(self, token, label):
        self.token, self.label = token, label
        self.base = C.TG_API_BASE
        self.me = None
        self.last_error = ""
        self.offset = 0
        self.updates = 0

    @property
    def ok(self):
        return bool(self.token)

    async def call(self, method, timeout=60, **p):
        if not self.token:
            return {"ok": False, "description": "TELEGRAM token is not set in .env"}
        try:
            async with httpx.AsyncClient(timeout=httpx.Timeout(timeout, connect=10), proxy=C.TG_PROXY or None) as c:
                r = await c.post(f"{self.base}/bot{self.token}/{method}", json=p)
            try: return r.json()
            except Exception: return {"ok": False, "description": r.text[:200]}
        except Exception as e:
            self.last_error = f"{type(e).__name__}: {e}"[:200]
            return {"ok": False, "description": self.last_error}

    async def get_me(self):
        d = await self.call("getMe", timeout=15)
        if d.get("ok"): self.me = d["result"]; return self.me
        self.last_error = str(d.get("description") or "")[:200]
        return None


STUDENT = Bot(C.TELEGRAM_BOT_TOKEN, "student")


async def tg(method, **p):
    return await STUDENT.call(method, **p)


async def tg_send(chat, text, kb_=None, bot=None):
    """Answers are cleaned (tables, <br>, **) and sent as Telegram HTML; if Telegram rejects the markup
    the same text is sent with every marker removed, so the student never sees raw ** or <br>."""
    bot = bot or STUDENT
    if not bot.ok or not chat: return False
    parts = tg_chunks(text)
    ok_any = False
    for i, part in enumerate(parts):
        h = tg_html(part)
        p = {"chat_id": chat, "text": h, "parse_mode": "HTML", "disable_web_page_preview": True}
        if kb_ and i == len(parts) - 1: p["reply_markup"] = {"inline_keyboard": kb_}
        r = await bot.call("sendMessage", **p) if len(h) <= 4096 else {}
        if not r.get("ok"):
            print("TG HTML REJECTED:", r.get("description") or "too long")
            p.pop("parse_mode", None); p["text"] = plain_text(part)[:4096]
            r = await bot.call("sendMessage", **p)
        ok_any = ok_any or bool(r.get("ok"))
    return ok_any


def ikb(rows_):
    """[[(text, data), ...], ...] -> Telegram inline keyboard."""
    return [[{"text": t[:60], "callback_data": d[:64]} for t, d in row] for row in rows_ if row]


def human_btn(lang): return [[{"text": tr(lang)["btn"], "callback_data": "human"}]]


def human_decision_btns(lang):
    labels = {"ru": ("✅ Да", "✖ Нет"), "en": ("✅ Yes", "✖ No"), "zh": ("✅ 是", "✖ 否"), "ar": ("✅ نعم", "✖ لا"),
              "es": ("✅ Sí", "✖ No"), "fr": ("✅ Oui", "✖ Non"), "ko": ("✅ 예", "✖ 아니요"), "ja": ("✅ はい", "✖ いいえ")}
    yes, no = labels.get(lang or "en", labels["en"])
    return ikb([[(yes, "yes"), (no, "no")]])


# Staff notifications are presented in the admin panel; there is no dedicated alerts bot.
async def staff_send(text, kb_=None):
    print("ADMIN PANEL NOTICE:", str(text)[:300])
    return ""


# ------------------------------------------------------------------ conversations / delivery
def get_student_conv(channel, ext, name=None, tg_name=None):
    return A.get_conv(channel, ext, name=name, tg_name=tg_name)


async def deliver(cid, text, kb_=None):
    """Send a message to the student: Telegram chat if the conversation came from Telegram, otherwise store it for the web chat."""
    c = A.conv_row(cid)
    if not c: return
    if c["channel"] == "telegram" and c["ext"]:
        await tg_send(c["ext"], text, kb_)
    else:
        A.add_msg(cid, "queue", text)
    q("update conv set unread=coalesce(unread,0)+1, rev=coalesce(rev,0)+1, updated=? where id=?", now(), cid)


async def deliver_student_only(cid, text, kb_=None):
    """Like deliver, but never writes into the conversation log that staff see.
    Used for frequent queue position pings (ahead / next) so the admin panel
    is not flooded while the student still receives the update.
    """
    c = A.conv_row(cid)
    if not c: return
    if c["channel"] == "telegram" and c["ext"]:
        await tg_send(c["ext"], text, kb_)
    else:
        # Web students still need the message in their own UI; use a role that
        # the admin chat renderer can hide or treat as non-staff noise.
        A.add_msg(cid, "queue_silent", text)
    # Do not bump unread for staff on silent position updates.
    q("update conv set rev=coalesce(rev,0)+1, updated=? where id=?", now(), cid)


async def staff_reply(cid, text):
    """Staff answer from the panel -> the student's Telegram chat (if any)."""
    c = A.conv_row(cid)
    if c and c["channel"] == "telegram" and c["ext"]:
        return await tg_send(c["ext"], text)
    return True


# ------------------------------------------------------------------ queue events
STAFF_KIND = {"created": "🔵 Новая запись в очередь", "noshow_urgent": "🟠 Срочный студент не подошёл", "noshow_prompt": "🟠 Студент не подошёл",
              "reissued": "🔁 Номер изменён", "cancelled": "❌ Запись отменена"}


async def handle_event(e):
    kind, t = e.get("kind"), e.get("ticket")
    if not t: return
    d = e.get("data") or {}
    # Position updates (ahead/next) go only to the student. They must not appear
    # in the admin chat log — otherwise every step of a long queue floods the panel.
    silent_for_admin = kind in ("ahead", "next")
    if kind in ("pending", "rejected", "created", "future", "reissued", "called", "recall", "next", "ahead", "noshow_prompt", "noshow_urgent", "remind_noshow", "cancelled", "done"):
        txt, btns = Q.notice(kind, t, ahead=d.get("ahead"), why=d.get("why"))
        if not txt: return
        if silent_for_admin:
            await deliver_student_only(t["conv"], txt, ikb(btns))
        else:
            await deliver(t["conv"], txt, ikb(btns))
    if kind == "pending":
        await staff_send(f"🆕 Заявка из QR ждёт проверки: {t['name']}. Откройте «Очередь» в панели.")
    elif kind == "created" and t["priority"] == "urgent":
        await staff_send(f"🔴 Новая СРОЧНАЯ запись {Q.display_no(t['no'], t['priority'])} · {t['name']} · {Q.today().isoformat()}")
    elif kind in ("noshow_urgent", "noshow_prompt"):
        lab = STAFF_KIND[kind]
        await staff_send(f"{lab} · {Q.display_no(t['no'], t['priority'])} · {t['name']} · сегодня")
    elif kind == "reissued":
        old = Q.get_ticket(d.get("old")) or {}
        await staff_send(f"🔁 Студент {t['name']} перенёс запись (был {old.get('display_no', '?')}) → {Q.display_no(t['no'], t['priority'])} на {Q.fmt_date(t['qdate'], 'ru')}")


async def queue_loop(interval=4):
    while True:
        try:
            Q.tick()
            for e in Q.drain(): await handle_event(e)
        except Exception as ex:
            print("QUEUE LOOP FAIL:", repr(ex))
        await asyncio.sleep(interval)


# ------------------------------------------------------------------ student bot: queue flow
ST_KEY = lambda cid: f"st{cid}"


def get_state(cid):
    try: return json.loads(kv(ST_KEY(cid), "{}")) or {}
    except Exception: return {}


def set_state(cid, st):
    if st: kv_set(ST_KEY(cid), json.dumps(st, ensure_ascii=False))
    else: q("delete from kv where k=?", ST_KEY(cid))


LANG_BTNS = [[("Русский", "lang:ru"), ("English", "lang:en")], [("中文", "lang:zh"), ("العربية", "lang:ar")],
             [("Español", "lang:es"), ("Français", "lang:fr")], [("한국어", "lang:ko"), ("日本語", "lang:ja")]]

Q_TXT = {
 "ru": dict(ask_lang="Выберите язык общения.", ask_name="Введите своё **полное имя по-русски**, как в паспорте: фамилия, имя, отчество (если есть).\nНапример: Иванов Иван Иванович.",
            bad_name="Не получилось прочитать имя. Нужно только по-русски (кириллицей), фамилия и имя, без цифр. Попробуйте ещё раз.",
            bad_latin="Имя должно быть на русском. Напишите, пожалуйста, буквами кириллицы (например: Иванов Иван).",
            confirm="Проверьте имя: **{name}**\nВсё верно?", ok="✅ Всё верно", fix="✏️ Изменить имя", ask_date="Напишите дату визита в формате ДД.ММ.ГГГГ (например 17.12.2026):", bad_date="Не понял дату. Напишите, например: 17.12.2026",
            bad_code="Код QR устарел или неверный. Отсканируйте QR-код на экране у офиса E745 ещё раз.", closed="Сейчас приём новых записей в очередь закрыт.", full="На сегодня мест больше нет.",
            exists="У вас уже есть запись на сегодня: номер **{no}**. {ahead_txt}", past="Эта дата уже прошла.",
            not_found="Записи не найдено.", pending="Пришлите, пожалуйста, только имя текстом.", no_ticket="У вас пока нет записи в очередь на сегодня. Отсканируйте QR-код у офиса E745.",
            state_status="Ваш номер: **{no}**\nСтатус: {status}\nПеред вами: {ahead} чел. (около {minutes} мин.)\nКабинет: {office}"),
 "en": dict(ask_lang="Choose the language.", ask_name="Enter your **full name in Russian**, as written in your passport: surname, name, patronymic (if any).\nExample: Иванов Иван Иванович.",
            bad_name="I could not read the name. It must be in Russian (Cyrillic), surname and name, no digits. Try again.",
            bad_latin="The name must be in Russian. Please write it in Cyrillic letters (for example: Иванов Иван).",
            confirm="Check the name: **{name}**\nIs it correct?", ok="✅ Correct", fix="✏️ Change the name", ask_date="Send the visit date as DD.MM.YYYY (for example 17.12.2026):", bad_date="I did not understand the date. Write for example: 17.12.2026",
            bad_code="The QR code is outdated or wrong. Please scan the QR code on the screen at office E745 again.", closed="New queue registrations are closed now.", full="No more places for today.",
            exists="You already have a booking for today: number **{no}**. {ahead_txt}", past="That date has already passed.",
            not_found="Booking not found.", pending="Please send the name as text.", no_ticket="You do not have a booking for today yet. Scan the QR code at office E745.",
            state_status="Your number: **{no}**\nStatus: {status}\nPeople ahead of you: {ahead} (about {minutes} min)\nOffice: {office}"),
 "zh": dict(ask_lang="请选择语言。", ask_name="请输入您的**俄语全名**（与护照一致）：姓、名、父称（如有）。\n例如：Иванов Иван Иванович。",
            bad_name="无法识别姓名。请只用俄语（西里尔字母）输入姓和名，不要数字。请重试。", bad_latin="姓名必须是俄语。请用西里尔字母书写（例如：Иванов Иван）。",
            confirm="请确认姓名：**{name}**\n正确吗？", ok="✅ 正确", fix="✏️ 修改姓名", ask_date="请按 日.月.年 格式发送日期（例如 17.12.2026）：", bad_date="无法识别日期，请例如：17.12.2026",
            bad_code="二维码已过期或无效。请再次扫描 E745 办公室屏幕上的二维码。", closed="目前暂停新的排队登记。", full="今天的名额已满。",
            exists="您今天已有登记：号码 **{no}**。{ahead_txt}", past="该日期已过。", not_found="未找到登记。", pending="请用文字发送姓名。",
            no_ticket="您今天还没有排队登记。请扫描 E745 办公室的二维码。", state_status="您的号码：**{no}**\n状态：{status}\n前面还有：{ahead} 人（约 {minutes} 分钟）\n办公室：{office}"),
 "ar": dict(ask_lang="اختر لغة التواصل.", ask_name="أدخل **اسمك الكامل باللغة الروسية** كما في جواز السفر: اللقب والاسم واسم الأب (إن وجد).\nمثال: Иванов Иван Иванович.",
            bad_name="لم أتمكن من قراءة الاسم. يجب أن يكون بالروسية (أحرف سيريلية)، اللقب والاسم، بدون أرقام. حاول مرة أخرى.",
            bad_latin="يجب أن يكون الاسم بالروسية. اكتبه من فضلك بأحرف سيريلية (مثال: Иванов Иван).",
            confirm="تحقق من الاسم: **{name}**\nهل هو صحيح؟", ok="✅ صحيح", fix="✏️ تعديل الاسم", ask_date="أرسل تاريخ الزيارة بالصيغة يوم.شهر.سنة (مثال 17.12.2026):", bad_date="لم أفهم التاريخ. اكتب مثلاً: 17.12.2026",
            bad_code="رمز QR قديم أو غير صحيح. امسح رمز QR من جديد على الشاشة عند مكتب E745.", closed="التسجيل في الطابور مغلق حالياً.", full="لا توجد أماكن متاحة لليوم.",
            exists="لديك حجز لليوم بالفعل: رقم **{no}**. {ahead_txt}", past="هذا التاريخ قد مضى.", not_found="الحجز غير موجود.", pending="أرسل الاسم كتابةً من فضلك.",
            no_ticket="لا يوجد لديك حجز في الطابور لليوم. امسح رمز QR عند مكتب E745.", state_status="رقمك: **{no}**\nالحالة: {status}\nأمامك: {ahead} (حوالي {minutes} دقيقة)\nالمكتب: {office}"),
 "es": dict(ask_lang="Elige el idioma de comunicación.", ask_name="Introduce tu **nombre completo en ruso**, tal como aparece en el pasaporte: apellido, nombre y patronímico (si lo tienes).\nEjemplo: Иванов Иван Иванович.",
            bad_name="No pude leer el nombre. Debe estar escrito en ruso (cirílico), con apellido y nombre y sin números. Inténtalo de nuevo.",
            bad_latin="El nombre debe estar en ruso. Escríbelo, por favor, con letras cirílicas (por ejemplo: Иванов Иван).",
            confirm="Comprueba el nombre: **{name}**\n¿Es correcto?", ok="✅ Correcto", fix="✏️ Cambiar el nombre", ask_date="Envía la fecha de la visita en formato DD.MM.AAAA (por ejemplo, 17.12.2026):", bad_date="No entendí la fecha. Escríbela, por ejemplo: 17.12.2026",
            bad_code="El código QR ha caducado o no es válido. Vuelve a escanear el código de la pantalla de la oficina E745.", closed="Ahora no se aceptan nuevas inscripciones en la cola.", full="Ya no quedan plazas para hoy.",
            exists="Ya tienes una reserva para hoy: número **{no}**. {ahead_txt}", past="Esa fecha ya ha pasado.", not_found="No se encontró la reserva.", pending="Envía solo el nombre como texto, por favor.",
            no_ticket="Todavía no tienes una reserva para hoy. Escanea el código QR junto a la oficina E745.", state_status="Tu número: **{no}**\nEstado: {status}\nPersonas delante: {ahead} (unos {minutes} min)\nOficina: {office}"),
 "fr": dict(ask_lang="Choisissez la langue de communication.", ask_name="Saisissez votre **nom complet en russe**, tel qu'il figure sur votre passeport : nom, prénom et patronyme (le cas échéant).\nExemple : Иванов Иван Иванович.",
            bad_name="Je n'ai pas pu lire le nom. Il doit être en russe (alphabet cyrillique), avec le nom et le prénom, sans chiffres. Réessayez.",
            bad_latin="Le nom doit être en russe. Veuillez l'écrire en alphabet cyrillique (par exemple : Иванов Иван).",
            confirm="Vérifiez le nom : **{name}**\nEst-ce correct ?", ok="✅ Correct", fix="✏️ Modifier le nom", ask_date="Envoyez la date de visite au format JJ.MM.AAAA (par exemple : 17.12.2026) :", bad_date="Je n'ai pas compris la date. Écrivez-la par exemple ainsi : 17.12.2026",
            bad_code="Le code QR a expiré ou est incorrect. Scannez à nouveau le code affiché à l'écran du bureau E745.", closed="Les nouvelles inscriptions dans la file sont actuellement fermées.", full="Il n'y a plus de places pour aujourd'hui.",
            exists="Vous avez déjà une réservation aujourd'hui : numéro **{no}**. {ahead_txt}", past="Cette date est déjà passée.", not_found="Réservation introuvable.", pending="Veuillez envoyer uniquement le nom sous forme de texte.",
            no_ticket="Vous n'avez pas encore de réservation pour aujourd'hui. Scannez le code QR près du bureau E745.", state_status="Votre numéro : **{no}**\nStatut : {status}\nPersonnes devant vous : {ahead} (environ {minutes} min)\nBureau : {office}"),
 "ko": dict(ask_lang="사용할 언어를 선택하세요.", ask_name="여권에 기재된 대로 **러시아어 전체 이름**을 입력하세요: 성, 이름, 부칭(있는 경우).\n예: Иванов Иван Иванович.",
            bad_name="이름을 읽을 수 없습니다. 러시아어(키릴 문자)로 성과 이름만 입력하고 숫자는 쓰지 마세요. 다시 시도해 주세요.",
            bad_latin="이름은 러시아어로 입력해야 합니다. 키릴 문자로 작성해 주세요(예: Иванов Иван).",
            confirm="이름을 확인해 주세요: **{name}**\n맞나요?", ok="✅ 맞습니다", fix="✏️ 이름 수정", ask_date="방문 날짜를 일.월.년 형식으로 보내세요(예: 17.12.2026):", bad_date="날짜를 이해하지 못했습니다. 예를 들어 17.12.2026처럼 입력하세요.",
            bad_code="QR 코드가 만료되었거나 올바르지 않습니다. E745 사무실 화면의 QR 코드를 다시 스캔하세요.", closed="현재 새 대기열 등록이 마감되었습니다.", full="오늘은 더 이상 자리가 없습니다.",
            exists="오늘 이미 등록되어 있습니다. 번호: **{no}**. {ahead_txt}", past="이미 지난 날짜입니다.", not_found="등록을 찾을 수 없습니다.", pending="이름만 텍스트로 보내 주세요.",
            no_ticket="오늘 대기열에 등록되어 있지 않습니다. E745 사무실의 QR 코드를 스캔하세요.", state_status="내 번호: **{no}**\n상태: {status}\n앞에 대기 중인 사람: {ahead}명 (약 {minutes}분)\n사무실: {office}"),
 "ja": dict(ask_lang="使用する言語を選択してください。", ask_name="パスポートに記載されたとおりに、**ロシア語でフルネーム**を入力してください：姓、名、父称（ある場合）。\n例：Иванов Иван Иванович。",
            bad_name="名前を読み取れませんでした。ロシア語（キリル文字）で姓と名のみを入力してください。数字は使わず、もう一度お試しください。",
            bad_latin="名前はロシア語で入力してください。キリル文字で記入してください（例：Иванов Иван）。",
            confirm="名前をご確認ください：**{name}**\nよろしいですか？", ok="✅ はい", fix="✏️ 名前を変更", ask_date="訪問日を日.月.年の形式で送信してください（例：17.12.2026）：", bad_date="日付を認識できませんでした。例のように入力してください：17.12.2026",
            bad_code="QRコードの有効期限が切れているか、正しくありません。E745オフィスの画面にあるQRコードをもう一度読み取ってください。", closed="現在、新規の順番登録は受け付けていません。", full="本日の受付枠は満員です。",
            exists="本日はすでに登録されています。番号：**{no}**。{ahead_txt}", past="その日はすでに過ぎています。", not_found="登録が見つかりません。", pending="名前だけをテキストで送信してください。",
            no_ticket="本日の順番登録はありません。E745オフィスのQRコードを読み取ってください。", state_status="あなたの番号：**{no}**\n状態：{status}\n前にいる人：{ahead}人（約{minutes}分）\nオフィス：{office}"),
}
Q_TXT["es"]["status_names"] = {"waiting": "en espera", "called": "llamado", "serving": "en atención", "done": "atendido", "no_show": "no presentado", "reissued": "reprogramado", "cancelled": "cancelado"}
Q_TXT["fr"]["status_names"] = {"waiting": "en attente", "called": "appelé", "serving": "en cours", "done": "terminé", "no_show": "absent", "reissued": "reporté", "cancelled": "annulé"}
Q_TXT["ko"]["status_names"] = {"waiting": "대기 중", "called": "호출됨", "serving": "진행 중", "done": "완료", "no_show": "불참", "reissued": "일정 변경", "cancelled": "취소됨"}
Q_TXT["ja"]["status_names"] = {"waiting": "待機中", "called": "呼び出し済み", "serving": "対応中", "done": "完了", "no_show": "不在", "reissued": "再予約", "cancelled": "キャンセル済み"}
QT = lambda lang: Q_TXT.get(lang, Q_TXT["en"])


def ahead_text(lang, ahead):
    return {"ru": f"Перед вами: {ahead}.", "en": f"Ahead: {ahead}.", "es": f"Delante de ti: {ahead}.",
            "fr": f"Devant vous : {ahead}.", "ko": f"앞에 대기 중인 사람: {ahead}명.", "ja": f"前にいる人：{ahead}人。"}.get(lang, "")


def status_btn(lang):
    return [{"text": Q.B(lang, "status"), "callback_data": "q:my"}]


async def queue_welcome(chat, cid, code=None, why=None):
    c = A.conv_row(cid)
    lang = c["lang"] if c else None
    if code:
        set_state(cid, dict(s="q_lang", code=code))
        await tg_send(chat, "🌍 " + QT(lang or "ru")["ask_lang"], LANG_BTNS)
        return
    t = active_ticket_today(cid)
    if t:
        return await send_status(chat, cid, t)
    if why == "noshow":
        ns = one("select * from q_ticket where conv=? and status='no_show' order by id desc limit 1", cid)
        if ns:
            txt, btns = Q.notice("noshow_prompt", ns); return await tg_send(chat, txt, ikb(btns))
    await tg_send(chat, QT(lang)["no_ticket"], [[status_btn(lang)]])


def active_ticket_today(cid):
    return Q.active_ticket(cid, Q.today())


async def send_status(chat, cid, t):
    if t["status"] == "pending":
        return await tg_send(chat, Q.notice("pending", t)[0])
    lang = t["lang"] or "ru"; st = Q.public_ticket(t["token"]) or {}
    ahead = st.get("ahead"); a = Q.ahead_of(t)
    status = QT(lang).get("status_names", {}).get(t["status"], Q.STATUS_RU.get(t["status"], t["status"]) if lang == "ru" else Q.STATUS_EN.get(t["status"], t["status"]))
    txt = QT(lang)["state_status"].format(no=st.get("display_no", Q.display_no(t["no"], t["priority"])), status=status,
                                          ahead=a if a is not None else 0, minutes=Q.est_minutes(a or 0), office=st.get("office", "E744"))
    await tg_send(chat, txt)


async def begin_queue(chat, cid, code, identity=None):
    set_state(cid, dict(s="q_name", code=code, **(identity or {})))
    await tg_send(chat, QT(A.conv_row(cid)["lang"] or "en")["ask_name"])


async def q_create(chat, cid, name, code, identity=None, qdate=None):
    lang = A.conv_row(cid)["lang"] or "ru"
    identity = identity or {}
    fields = {k: identity.get(k, "") for k in ("telegram_user_id", "telegram_username", "telegram_name", "telegram_chat_id")}
    r = Q.create_ticket(cid, name, lang=lang, code=code, channel="telegram", ext=A.conv_row(cid)["ext"], fields=fields, qdate=qdate)
    if r.get("ok"):
        set_state(cid, {})
        for e in Q.drain(): await handle_event(e)
        return
    why = r.get("reason")
    if why == "full":
        state = dict(identity, s="q_book_date", name=name, code=code, qdate=(qdate.isoformat() if hasattr(qdate, "isoformat") else qdate or ""))
        set_state(cid, state)
        other = {"ru":"Выбрать другую дату", "en":"Choose another date", "zh":"选择其他日期", "ar":"اختر تاريخاً آخر", "es":"Elegir otra fecha", "fr":"Choisir une autre date", "ko":"다른 날짜 선택", "ja":"別の日を選択"}.get(lang, "Choose another date")
        tomorrow = {"ru":"Завтра", "en":"Tomorrow", "zh":"明天", "ar":"غداً", "es":"Mañana", "fr":"Demain", "ko":"내일", "ja":"明日"}.get(lang, "Tomorrow")
        buttons = [[(other, "q:book:other")]] if qdate and str(qdate) == (Q.today() + __import__("datetime").timedelta(days=1)).isoformat() else [[(tomorrow, "q:book:tomorrow"), (other, "q:book:other")]]
        return await tg_send(chat, QT(lang)["full"] + " " + QT(lang)["ask_date"], ikb(buttons))
    if why == "exists":
        set_state(cid, {}); t = r["ticket"]
        if t["status"] == "pending": return await send_status(chat, cid, t)
        a = Q.ahead_of(t)
        await tg_send(chat, QT(lang)["exists"].format(no=t["display_no"], ahead_txt=ahead_text(lang, a)))
    elif why == "name": await tg_send(chat, QT(lang)["bad_name"])
    else: await tg_send(chat, QT(lang).get(why, QT(lang)["bad_code"]))


async def queue_text(chat, cid, text, st):
    """Queue state machine for text messages. -> True if the message was consumed by the queue flow."""
    s = st.get("s"); lang = A.conv_row(cid)["lang"] or "ru"
    if s == "q_name":
        A.add_msg(cid, "user", text)
        q("update conv set unread=coalesce(unread,0)+1, updated=? where id=?", now(), cid)
        ok, nm, why = Q.validate_name(text)
        if not ok and why == "latin":
            tr_ = Q.transliterate(text)
            ok2, nm2, why2 = Q.validate_name(tr_)
            if ok2:
                await q_create(chat, cid, nm2, st.get("code"), st); return True
            await tg_send(chat, QT(lang)["bad_latin"]); return True
        if not ok:
            await tg_send(chat, QT(lang)["bad_name"]); return True
        await q_create(chat, cid, nm, st.get("code"), st); return True
    if s == "q_book_date":
        d = parse_date(text)
        import datetime
        if not d or d < Q.today() or d > Q.today() + datetime.timedelta(days=30):
            await tg_send(chat, QT(lang)["bad_date"]); return True
        await q_create(chat, cid, st.get("name", ""), st.get("code"), st, qdate=d); return True
    if s == "q_date":
        d = parse_date(text)
        if not d: await tg_send(chat, QT(lang)["bad_date"]); return True
        tid = st.get("tid"); set_state(cid, {})
        r = Q.reissue(tid, d, by="student") if tid else dict(ok=False)
        if not r.get("ok"): await tg_send(chat, QT(lang)["bad_code"] if r.get("reason") == "past" else QT(lang)["full"]); return True
        for e in Q.drain(): await handle_event(e)
        return True
    if s == "q_lang":
        await tg_send(chat, QT(lang)["ask_lang"], LANG_BTNS); return True
    return False


def parse_date(text):
    import datetime
    t = (text or "").strip()
    for fmt in ("%d.%m.%Y", "%d.%m.%y", "%Y-%m-%d", "%d/%m/%Y", "%d-%m-%Y"):
        try: return datetime.datetime.strptime(t, fmt).date()
        except ValueError: pass
    return None


# ------------------------------------------------------------------ student bot: callbacks
_seen_cb = set()
async def tg_callback(chat, cid, cb):
    d = cb.get("data") or ""; lang = (A.conv_row(cid) or {}).get("lang") or "ru"
    cbid = str(cb.get("id") or "")
    if cbid:
        if cbid in _seen_cb: return
        _seen_cb.add(cbid)
        if len(_seen_cb) > 5000:
            # keep set bounded
            for _ in range(1000):
                try: _seen_cb.pop()
                except KeyError: break
    await tg("answerCallbackQuery", callback_query_id=cb["id"])
    st = get_state(cid)
    if d.startswith("lang:"):
        nl = norm_lang(d[5:], "en"); q("update conv set lang=?, pref=? where id=?", nl, nl, cid)
        if st.get("s") == "q_lang":
            set_state(cid, dict(st, s="q_name")); await tg_send(chat, QT(nl)["ask_name"]); return
        await tg_welcome(chat, cid); return
    if d == "human":
        res = await A.request_human(cid)
        if res.get("ask"): return await tg_send(chat, res["reply"], human_decision_btns(lang))
        return await tg_reply(chat, cid, res)
    if d == "yes": return await tg_reply(chat, cid, await A.transfer(cid))
    if d == "no": return await tg_reply(chat, cid, A.decline(cid))
    if d.startswith("rate:"):
        _, mid, val = d.split(":")
        saved = A.save_feedback(cid, int(mid), int(val), kind="rating")
        await tg("editMessageReplyMarkup", chat_id=chat, message_id=(cb.get("message") or {}).get("message_id"), reply_markup={"inline_keyboard": []})
        if not saved:
            return await tg_send(chat, {"ru":"Не удалось сохранить оценку. Можете продолжать диалог.","en":"The rating could not be saved. You can continue the conversation.","ar":"تعذر حفظ التقييم. يمكنك متابعة المحادثة.","zh":"未能保存评分。您可以继续对话。"}.get(lang,"The rating could not be saved. You can continue the conversation."))
        return await tg_send(chat, {"ru":"Спасибо за оценку! Вы можете продолжать задавать вопросы в этом чате.","en":"Thank you for your rating! You can keep asking questions in this chat.","ar":"شكراً لتقييمك! يمكنك متابعة طرح الأسئلة في هذه المحادثة.","zh":"感谢您的评价！您可以继续在此聊天中提问。"}.get(lang,"Thank you for your rating! You can keep asking questions in this chat."))
    if d.startswith("fb:"):
        _, mid, val = d.split(":"); A.save_feedback(cid, int(mid), int(val), kind="vote"); return
    if d.startswith("fu:"):
        _, mid, i = d.split(":"); fl = json.loads(kv(f"fu{mid}", "[]"))
        if int(i) >= len(fl): return
        return await tg_reply(chat, cid, await A.handle(cid, fl[int(i)]))
    if d.startswith("faq:"):
        f = rows("select texts,canon from faq where id=?", int(d[4:]))
        if not f: return
        tx = json.loads(f[0]["texts"]); l = A.conv_row(cid)["lang"] or "en"
        return await tg_reply(chat, cid, await A.handle(cid, tx.get(l) or tx.get("en") or f[0]["canon"]))
    # ---------- queue ----------
    if d == "q:my":
        t = active_ticket_today(cid) or one("select * from q_ticket where conv=? order by id desc limit 1", cid)
        if not t: return await tg_send(chat, QT(lang)["no_ticket"])
        return await send_status(chat, cid, t)
    if d.startswith("q:open:"):
        t = Q.get_ticket(d.split(":")[2])
        if not t: return await tg_send(chat, QT(lang)["not_found"])
        return await send_status(chat, cid, t)
    if d == "q:ok":
        if st.get("s") != "q_confirm": return
        await q_create(chat, cid, st["name"], st.get("code")); return
    if d.startswith("q:book:"):
        if st.get("s") != "q_book_date": return
        if d == "q:book:other":
            set_state(cid, st); return await tg_send(chat, QT(lang)["ask_date"])
        if d == "q:book:tomorrow":
            import datetime
            await q_create(chat, cid, st.get("name", ""), st.get("code"), st, Q.today() + datetime.timedelta(days=1)); return
    if d == "q:fix":
        set_state(cid, dict(st, s="q_name")); return await tg_send(chat, QT(lang)["ask_name"])
    if d.startswith("q:ns:"):
        _, _, tid, when = d.split(":", 3); t = Q.get_ticket(tid)
        if not t or t["status"] != "no_show": return await tg_send(chat, QT(lang)["not_found"])
        if when == "other":
            set_state(cid, dict(s="q_date", tid=int(tid))); return await tg_send(chat, QT(lang)["ask_date"])
        import datetime
        d0 = Q.today() + datetime.timedelta(days=1 if when == "tomorrow" else 0)
        r = Q.reissue(int(tid), d0, by="student")
        if not r.get("ok"):
            return await tg_send(chat, QT(lang)["full"] if r.get("reason") == "full" else QT(lang)["bad_code"])
        for e in Q.drain(): await handle_event(e)
        return


# ------------------------------------------------------------------ student bot: updates
async def tg_welcome(chat, cid):
    lang = A.conv_row(cid)["lang"] or "en"
    kb_ = [[{"text": f["text"][:60], "callback_data": f"faq:{f['id'][1:]}"}] for f in A.faq_list(lang) if f["id"].startswith("f")]
    if A.available(): kb_ += human_btn(lang)
    await tg_send(chat, tr(lang)["hi"], kb_ or None)


def src_line(s):
    name = re.sub(r"[\[\]]", "", s["name"])
    return f"[{s['n']}] [{name}]({s['url'].replace(')', '%29')})" if s.get("url") else f"[{s['n']}] {name}"


async def tg_reply(chat, cid, res):
    if not res or not res.get("reply"): return
    lang = (A.conv_row(cid) or {}).get("lang")
    txt = res["reply"]
    if res.get("sources"):
        txt += "\n\n📚 " + "\n".join(src_line(s) for s in res["sources"])
    btns = [[{"text": f, "callback_data": f"fu:{res['mid']}:{i}"}] for i, f in enumerate(res.get("followups") or [])]
    if res.get("mid"): btns.append([{"text": "\U0001F44D", "callback_data": f"fb:{res['mid']}:1"}, {"text": "\U0001F44E", "callback_data": f"fb:{res['mid']}:-1"}])
    if res.get("offer_human"): btns += human_btn(lang)
    if res.get("cached"): pass
    await tg_send(chat, txt, btns or None)


hits = defaultdict(list)


def limited(key, n=15):
    t = time.time(); hits[key] = [x for x in hits[key] if t - x < 60]; hits[key].append(t)
    return len(hits[key]) > n


async def tg_update(u):
    cb = u.get("callback_query"); m = u.get("message") or (cb or {}).get("message")
    if not m: return
    chat = m["chat"]["id"]; frm = (cb or m).get("from", {})
    text = (m.get("text") or m.get("caption")) if not cb else None
    if not cb and text and text.startswith("/id"): return await tg_send(chat, str(chat))
    cid = get_student_conv("telegram", str(chat), frm.get("first_name"), tg_name=(frm.get("first_name") or "") + (" " + frm["last_name"] if frm.get("last_name") else "") or frm.get("username"))
    if limited(f"tg{chat}"):
        if text and severity.classify(text)["urgent"]: await tg_reply(chat, cid, A.urgent_only(cid, text))
        return
    if not cb and not text and any(k in m for k in ("photo", "voice", "video", "video_note", "audio", "document", "sticker")):
        c = A.conv_row(cid); A.add_msg(cid, "user", "[вложение без текста]"); q("update conv set unread=unread+1, updated=? where id=?", now(), cid)
        if c["status"] == "bot": await tg_send(chat, TX.NO_TEXT.get(c["lang"] or "ru", TX.NO_TEXT["en"]), human_btn(c["lang"]))
        return
    if cb: return await tg_callback(chat, cid, cb)
    if not text: return
    if text.startswith("/start"):
        parts = text.split()
        if len(parts) > 1 and parts[1].startswith("q"):
            code = parts[1][1:]
            if not Q.check_code(code): return await tg_send(chat, QT(A.conv_row(cid)["lang"])["bad_code"])
            if not Q.settings().get("accept_new", True): return await tg_send(chat, QT(A.conv_row(cid)["lang"])["closed"])
            if active_ticket_today(cid): return await send_status(chat, cid, active_ticket_today(cid))
            conv = A.conv_row(cid)
            if not conv.get("lang"):
                lang = norm_lang(frm.get("language_code"), "en")
                q("update conv set lang=?, pref=? where id=?", lang, lang, cid)
            identity = {
                "telegram_user_id": str(frm.get("id") or ""),
                "telegram_username": str(frm.get("username") or ""),
                "telegram_name": " ".join(x for x in (frm.get("first_name"), frm.get("last_name")) if x),
                "telegram_chat_id": str(chat),
            }
            return await begin_queue(chat, cid, code, identity)
        set_state(cid, {})
        ns = one("select * from q_ticket where conv=? and status='no_show' order by id desc limit 1", cid)
        if ns:
            txt, btns = Q.notice("noshow_prompt", ns); return await tg_send(chat, txt, ikb(btns))
        return await tg_welcome(chat, cid)
    if text.startswith("/lang"):
        return await tg_send(chat, "🌍 Выберите язык / Choose language / 选择语言 / اختر اللغة / Elige idioma / Choisissez une langue / 언어 선택 / 言語を選択", LANG_BTNS)
    cl = A.conv_row(cid)["lang"] or "en"
    if text.startswith("/help"): return await tg_send(chat, A.HELP.get(cl, A.HELP["en"]))
    if text.startswith("/deadline"): return await tg_send(chat, A.deadline_text(cl, text[9:]))
    if text.startswith("/contacts"): return await tg_send(chat, A.contacts_text(cl))
    if text.startswith("/queue") or text.strip() in ("Мой номер", "My number", "رقمي", "我的号码"):
        t = active_ticket_today(cid) or one("select * from q_ticket where conv=? order by id desc limit 1", cid)
        if not t: return await tg_send(chat, QT(cl)["no_ticket"])
        return await send_status(chat, cid, t)
    st = get_state(cid)
    if st.get("s") and await queue_text(chat, cid, text, st): return
    c = A.conv_row(cid)
    if c["status"] == "closed":
        q("update conv set status='bot', updated=? where id=?", now(), cid)
        await tg_send(chat, {"ru":"Диалог снова открыт. Продолжайте писать.","en":"The conversation is open again. Please continue with your message.","ar":"أُعيد فتح المحادثة. أرسل رسالتك للمتابعة.","zh":"对话已重新开启，请继续发送消息。","es":"La conversación se ha reabierto. Continúa escribiendo.","fr":"La conversation est rouverte. Vous pouvez continuer.","ko":"대화가 다시 열렸습니다. 계속 메시지를 보내 주세요.","ja":"会話が再開されました。続けてメッセージを送ってください。"}.get(c.get("lang") or "en", "The conversation is open again. Please continue with your message."))
        c = A.conv_row(cid)
    if c["status"] != "bot":  # a human is handling: forward to staff
        await staff_send(f"💬 Новое сообщение от студента · чат #{cid}: {(text or '')[:300]}")
    await tg("sendChatAction", chat_id=chat, action="typing")
    # Guard against double delivery of the same update text in a short window
    last_key = f"last_tg_txt_{cid}"
    last = kv(last_key, "")
    sig = f"{text[:200]}|{int(now()) // 3}"
    if last == sig:
        print("skip duplicate telegram text", cid); return
    kv_set(last_key, sig)
    await tg_reply(chat, cid, await A.handle(cid, text))


RATING_TEXT = {
    "ru": "Оцените, пожалуйста, этот диалог от 1 до 5:", "en": "Please rate this conversation from 1 to 5:",
    "ar": "قيّم هذه المحادثة من 1 إلى 5 من فضلك:", "zh": "请为本次对话评分（1 到 5）：",
    "es": "Por favor, califica esta conversación del 1 al 5:", "fr": "Veuillez noter cette conversation de 1 à 5 :",
    "ko": "이 대화를 1부터 5까지 평가해 주세요:", "ja": "この会話を1から5で評価してください："
}

async def process_due_ratings():
    """Ask for a rating after 3 idle minutes without closing or locking the conversation."""
    cutoff = now() - 180
    due = rows("""select c.id,c.ext,c.lang,c.channel,m.id mid from conv c
        join msg m on m.id=(select max(x.id) from msg x where x.conv=c.id)
        where c.channel in ('telegram','web') and c.status in ('bot','human')
          and m.role in ('bot','staff') and m.ts<=?
          and coalesce(m.sources,'') not like '%rating_request%'""", cutoff)
    sent = 0
    for c in due:
        prompt = RATING_TEXT.get(c.get("lang") or "en", RATING_TEXT["en"])
        # The marker lets the web client render the 1–5 controls and prevents
        # another prompt from being generated by the 15-second background loop.
        mid = A.add_msg(c["id"], "bot", prompt, sources=[{"type": "rating_request"}])
        A.bump(c["id"])
        if c.get("channel") == "telegram":
            buttons = [[{"text": str(n), "callback_data": f"rate:{mid}:{n}"} for n in range(1, 6)]]
            try:
                await tg_send(c["ext"], prompt, buttons)
            except Exception as e:
                print("RATING DELIVERY FAIL:", repr(e))
        sent += 1
    return sent


async def rating_loop(interval=15):
    """Recover idle Telegram conversations from durable message timestamps after any restart."""
    while True:
        try: await process_due_ratings()
        except Exception as e: print("RATING LOOP FAIL:", repr(e))
        await asyncio.sleep(interval)


chat_locks = {}


def chat_key(u):
    cb = u.get("callback_query"); m = u.get("message") or u.get("edited_message") or (cb or {}).get("message")
    return str(m["chat"]["id"]) if m and m.get("chat") else str(u.get("update_id"))


async def serial(handler, u):
    """Updates of ONE chat are handled strictly in order (a student can tap buttons faster than the bot replies)."""
    k = chat_key(u)
    lock = chat_locks.setdefault(k, asyncio.Lock())
    async with lock:
        try: await handler(u)
        except Exception as e: print("UPDATE FAIL:", repr(e))


async def poll_loop(bot, handler, interval=1.0):
    fails = 0
    while True:
        if not bot.ok:
            await asyncio.sleep(10); continue
        try:
            d = await bot.call("getUpdates", offset=bot.offset or None, timeout=30)
            if not d.get("ok"):
                fails += 1
                if fails == 1 or fails % 30 == 0:   # one clear message, not a line on every retry
                    print(f"{bot.label} getUpdates failed:", str(d.get("description"))[:200],
                          "| Telegram is unreachable from this computer? Set TG_PROXY in .env, then restart.")
                await asyncio.sleep(min(60, 5 * 2 ** min(fails, 4))); continue
            if fails:
                print(f"{bot.label} bot: connection to Telegram restored"); fails = 0
            if not bot.me: await bot.get_me()   # start-up may have happened while offline
            for u in d.get("result", []):
                bot.offset = u["update_id"] + 1; bot.updates += 1
                A.spawn(serial(handler, u))
        except Exception as e:
            print(f"{bot.label} bot error:", repr(e)); await asyncio.sleep(5)


# ------------------------------------------------------------------ start-up
async def start():
    if STUDENT.ok: await STUDENT.get_me()
    tasks = [A.spawn(queue_loop()), A.spawn(A.handoff_loop()), A.spawn(A.cleanup_loop())]
    if STUDENT.ok: tasks.append(A.spawn(poll_loop(STUDENT, tg_update)))
    tasks.append(A.spawn(rating_loop()))
    print("BOTS:", "student", bool(STUDENT.ok and STUDENT.me))
    return tasks


def diag():
    return dict(student=dict(configured=STUDENT.ok, username=(STUDENT.me or {}).get("username"), error=STUDENT.last_error, updates=STUDENT.updates))
