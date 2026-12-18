"""Message severity classification for FEFU Guide staff alerts."""
import re

LEVELS = ("normal", "hard", "danger", "unknown")
ORDER = {"normal": 0, "hard": 1, "unknown": 1, "danger": 2}

DANGER = {
    "угроза жизни", "суицид", "насилие", "экстренная помощь",
    "life threat", "suicide", "violence", "emergency",
}

REASON_RU = {
    "legal / status risk": "правовой / статусный риск",
    "legal/status risk": "правовой / статусный риск",
    "migration risk": "миграционный риск",
    "health emergency": "угроза здоровью",
    "suicide risk": "риск суицида",
    "violence": "насилие",
    "threat": "угроза",
    "self-harm": "самоповреждение",
    "fine": "штраф / нарушение",
    "deportation": "депортация",
    "urgent medical": "срочная медицинская помощь",
    "угроза": "угроза",
    "сложная ситуация": "сложная ситуация",
}

SAFETY = {
    "ru": "Если вам нужна срочная помощь, обратитесь в экстренные службы (112) или в Единый контактный центр ДВФУ: 8 800 550-38-38.",
    "en": "If you need urgent help, contact emergency services (112) or the FEFU contact centre: 8 800 550-38-38.",
    "zh": "如需紧急帮助，请拨打紧急服务电话（112）或联系远东联邦大学统一联系中心：8 800 550-38-38。",
    "ar": "إذا كنت بحاجة إلى مساعدة عاجلة، اتصل بخدمات الطوارئ (112) أو بالمركز الموحد لجامعة الشرق الأقصى الفيدرالية: 8 800 550-38-38.",
    "es": "Si necesita ayuda urgente, contacte los servicios de emergencia (112) o el centro de contacto de FEFU: 8 800 550-38-38.",
    "fr": "Si vous avez besoin d’aide urgente, contactez les services d’urgence (112) ou le centre de contact de FEFU : 8 800 550-38-38.",
    "ko": "긴급 도움이 필요하면 긴급 서비스(112) 또는 FEFU 통합 연락 센터(8 800 550-38-38)에 연락하세요.",
    "ja": "緊急の支援が必要な場合は、緊急サービス（112）またはFEFU連絡センター（8 800 550-38-38）にご連絡ください。",
}

# Keyword patterns → (level, reason_key, urgent)
_RULES = [
    # "I don't want to live" before punctuation / end of text; "не хочу жить в общежитии" must not match.
    (r"(?i)\bне хочу (?:больше )?жить(?=\s*(?:$|[.,!?…;:)\n])| больше\b| в этом\b)", "danger", "suicide risk", True),
    (r"(?i)\b(суицид|самоубий|убить себя|покончить(?:\s+с\s+(?:собой|всем))?|не могу больше жить|لا أريد أن أعيش(?!\s+في)|suicide|kill myself|end my life|want to die|cannot go on anymore|can.?t go on anymore|i have a gun)\b", "danger", "suicide risk", True),
    (r"(?i)\b(убивают|избивают|насилие|violence|assault|rape|угрожают убить)\b", "danger", "violence", True),
    (r"(?i)\b(112|скорая|не дышу|потерял сознание|emergency|ambulance|not breathing)\b", "danger", "health emergency", True),
    (r"(?i)\b(депортац|выдворен|запрет на въезд|deportation|banned from entry)\b", "hard", "deportation", False),
    # Escalate an actual personal penalty / violation, not a general question such as
    # "what is the fine for an expired visa?". First-person wording is intentional.
    (r"(?i)\b(меня\s+оштрафова(?:ли|л|ла)|мне\s+(?:выписали|назначили|выставили)\s+штраф|я\s+(?:получил|получила|оплатил|оплатила)\s+штраф|мне\s+пришёл\s+штраф|мне\s+пришел\s+штраф|i\s+(?:(?:was|got)\s+)?fined|i\s+(?:got|received)\s+(?:a\s+)?fine|i\s+have\s+been\s+fined|my\s+fine|got\s+a\s+fine|received\s+a\s+fine)\b", "hard", "legal / status risk", False),
    (r"(?i)\b(рвпо|рвп|внж|миграционн|виз[аыуе]|регистрац)\b", "normal", "", False),
]


def worst(a, b):
    return a if ORDER.get(a, 0) >= ORDER.get(b, 0) else b


def classify(text: str) -> dict:
    text = (text or "")[:2000]
    level, reason, urgent = "normal", "", False
    for pat, lv, rs, urg in _RULES:
        if re.search(pat, text):
            level = worst(level, lv)
            if rs:
                reason = rs
            if urg:
                urgent = True
    return {"level": level, "reason": reason, "urgent": urgent, "reason_ru": REASON_RU.get(reason, reason)}


def reason_ru(reason: str) -> str:
    return REASON_RU.get(reason, reason) if reason else ""
