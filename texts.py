"""Languages and interface texts (student UI, Telegram bot, queue bot)."""
import re

T = {
 "en": dict(hi="Hi! I'm an assistant for international students 🎓 Ask me anything or pick a common question.",
            ok="Your request was sent to an advisor ✅ they will reply here in this chat.",
            off="No advisor is available right now. I'll help with the official information I have.",
            btn="👤 Talk to an advisor", back="The automated assistant is back 🤖",
            err="Temporary error. Your question is saved; tap Retry to try again.", slow="Too many requests. Your question is saved; please retry shortly.", ph="Type your question...",
            title="Assistant for International Students", faq="Common questions", quick="⚡ Quick answer from a verified answer bank"),
 "ru": dict(hi="Здравствуйте! Я помощник для иностранных студентов 🎓 Задайте вопрос или выберите частый.",
            ok="Ваш запрос отправлен консультанту ✅ он ответит прямо в этом чате.",
            off="Сейчас нет свободных консультантов. Я помогу по имеющейся официальной информации.",
            btn="👤 Связаться с консультантом", back="Автоматический помощник снова в чате 🤖",
            err="Не удалось подготовить ответ. Ваш вопрос сохранён — нажмите «Повторить» или отправьте его ещё раз.", slow="Слишком много запросов. Ваш вопрос сохранён — попробуйте повторить отправку чуть позже.", ph="Введите вопрос...",
            title="Помощник для иностранных студентов", faq="Частые вопросы", quick="⚡ Быстрый ответ из проверенной базы ответов"),
 "zh": dict(hi="你好！我是面向国际学生的智能助手 🎓 请直接提问，或选择常见问题。",
            ok="已将您的请求发送给顾问 ✅ 他会在此对话中回复您。",
            off="目前没有可用的顾问。我会根据现有官方资料帮助您。",
            btn="👤 联系顾问", back="自动助手已回到对话 🤖",
            err="暂时无法生成回答。您的问题已保存，请点击“重试”再次尝试。", slow="请求过多。您的问题已保存，请稍后重试。", ph="请输入问题...", title="国际学生助手", faq="常见问题",
            quick="⚡ 来自已验证答案库的快速回答"),
 "ar": dict(hi="مرحباً! أنا مساعد للطلاب الأجانب 🎓 اسألني أي شيء أو اختر سؤالاً شائعاً.",
            ok="تم إرسال طلبك إلى مستشار ✅ سيرد عليك هنا في هذه المحادثة.",
            off="لا يوجد مستشار متاح حالياً. سأساعدك بالمعلومات الرسمية المتوفرة لدي.",
            btn="👤 التواصل مع مستشار", back="عاد المساعد الآلي إلى المحادثة 🤖",
            err="تعذّر إعداد الإجابة مؤقتاً. تم حفظ سؤالك؛ اضغط «إعادة المحاولة» للمحاولة مجدداً.", slow="عدد الطلبات كبير. تم حفظ سؤالك؛ أعد المحاولة بعد قليل.", ph="اكتب سؤالك...", title="مساعد للطلاب الأجانب", faq="أسئلة شائعة",
            quick="⚡ إجابة سريعة من بنك الإجابات الموثّق"),
 "es": dict(hi="¡Hola! Soy el asistente para estudiantes internacionales 🎓 Pregúntame lo que quieras o elige una pregunta frecuente.",
            ok="Tu solicitud se envió a un asesor ✅ te responderá aquí, en este chat.",
            off="No hay ningún asesor disponible ahora. Te ayudaré con la información oficial que tengo.",
            btn="👤 Hablar con un asesor", back="El asistente automático está de nuevo en el chat 🤖",
            err="No se pudo preparar la respuesta. Tu pregunta se ha guardado; pulsa «Reintentar».", slow="Hay demasiadas solicitudes. Tu pregunta se ha guardado; inténtalo de nuevo en breve.", ph="Escribe tu pregunta...",
            title="Asistente para estudiantes internacionales", faq="Preguntas frecuentes", quick="⚡ Respuesta rápida de una base verificada"),
 "fr": dict(hi="Bonjour ! Je suis l'assistant pour les étudiants internationaux 🎓 Posez-moi une question ou choisissez une question fréquente.",
            ok="Votre demande a été envoyée à un conseiller ✅ il vous répondra ici, dans cette conversation.",
            off="Aucun conseiller n'est disponible pour le moment. Je vais vous aider avec les informations officielles dont je dispose.",
            btn="👤 Parler à un conseiller", back="L'assistant automatique est de retour dans la conversation 🤖",
            err="La réponse n’a pas pu être préparée. Votre question est enregistrée ; cliquez sur « Réessayer ».", slow="Trop de demandes. Votre question est enregistrée ; réessayez bientôt.", ph="Écrivez votre question...",
            title="Assistant pour les étudiants internationaux", faq="Questions fréquentes", quick="⚡ Réponse rapide issue d'une base vérifiée"),
 "ko": dict(hi="안녕하세요! 국제학생을 위한 도우미입니다 🎓 무엇이든 질문하거나 자주 묻는 질문을 선택하세요.",
            ok="상담원에게 요청을 보냈습니다 ✅ 이 채팅으로 답변해 드립니다.",
            off="현재 상담원이 없습니다. 보유한 공식 정보로 도와드리겠습니다.",
            btn="👤 상담원과 상담하기", back="자동 도우미가 대화에 다시 참여했습니다 🤖",
            err="일시적으로 답변을 만들 수 없습니다. 질문은 저장되었습니다. ‘다시 시도’를 눌러 주세요.", slow="요청이 너무 많습니다. 질문은 저장되었습니다. 잠시 후 다시 시도해 주세요.", ph="질문을 입력하세요...",
            title="국제학생 도우미", faq="자주 묻는 질문", quick="⚡ 검증된 답변 자료에서 찾은 빠른 답변"),
 "ja": dict(hi="こんにちは！留学生向けアシスタントです 🎓 質問を入力するか、よくある質問を選んでください。",
            ok="ご依頼を相談員に送信しました ✅ このチャットで返信します。",
            off="現在、対応できる相談員がいません。利用可能な公式情報をもとにお手伝いします。",
            btn="👤 相談員に問い合わせる", back="自動アシスタントがチャットに戻りました 🤖",
            err="一時的に回答を作成できませんでした。質問は保存されています。「再試行」を押してください。", slow="リクエストが多すぎます。質問は保存されています。少し待って再試行してください。", ph="質問を入力してください...",
            title="留学生向けアシスタント", faq="よくある質問", quick="⚡ 確認済み回答データからの簡易回答"),
}
LANGS = ["ru", "en", "zh", "ar", "es", "fr", "ko", "ja"]
LANG_REG = [
    ("ru", "Russian", "русский", "Русский"), ("en", "English", "английский", "English"), ("ar", "Arabic", "арабский", "العربية"),
    ("zh", "Chinese", "китайский", "中文"), ("fr", "French", "французский", "Français"), ("es", "Spanish", "испанский", "Español"),
    ("de", "German", "немецкий", "Deutsch"), ("it", "Italian", "итальянский", "Italiano"), ("pt", "Portuguese", "португальский", "Português"),
    ("tr", "Turkish", "турецкий", "Türkçe"), ("fa", "Persian", "персидский", "فارسی"), ("ur", "Urdu", "урду", "اردو"),
    ("hi", "Hindi", "хинди", "हिन्दी"), ("bn", "Bengali", "бенгальский", "বাংলা"), ("ne", "Nepali", "непальский", "नेपाली"),
    ("si", "Sinhala", "сингальский", "සිංහල"), ("id", "Indonesian", "индонезийский", "Bahasa Indonesia"), ("ms", "Malay", "малайский", "Bahasa Melayu"),
    ("vi", "Vietnamese", "вьетнамский", "Tiếng Việt"), ("th", "Thai", "тайский", "ไทย"), ("ko", "Korean", "корейский", "한국어"),
    ("ja", "Japanese", "японский", "日本語"), ("mn", "Mongolian", "монгольский", "Монгол"), ("kk", "Kazakh", "казахский", "Қазақша"),
    ("ky", "Kyrgyz", "киргизский", "Кыргызча"), ("uz", "Uzbek", "узбекский", "Oʻzbekcha"), ("tg", "Tajik", "таджикский", "Тоҷикӣ"),
    ("tk", "Turkmen", "туркменский", "Türkmençe"), ("az", "Azerbaijani", "азербайджанский", "Azərbaycanca"), ("hy", "Armenian", "армянский", "Հայերեն"),
    ("ka", "Georgian", "грузинский", "ქართული"), ("uk", "Ukrainian", "украинский", "Українська"), ("pl", "Polish", "польский", "Polski"),
    ("cs", "Czech", "чешский", "Čeština"), ("ro", "Romanian", "румынский", "Română"), ("bg", "Bulgarian", "българский", "Български"),
    ("sr", "Serbian", "сербский", "Српски"), ("el", "Greek", "греческий", "Ελληνικά"), ("he", "Hebrew", "иврит", "עברית"),
    ("sw", "Swahili", "суахили", "Kiswahili"), ("am", "Amharic", "амхарский", "አማርኛ"), ("ha", "Hausa", "хауса", "Hausa"),
    ("yo", "Yoruba", "йоруба", "Yorùbá"), ("so", "Somali", "сомалийский", "Soomaali"), ("tl", "Filipino", "филиппинский", "Filipino"),
    ("my", "Burmese", "бирманский", "မြန်မာ"), ("km", "Khmer", "кхмерский", "ខ្មែរ"), ("lo", "Lao", "лаосский", "ລາວ"),
    ("ps", "Pashto", "пушту", "پښتو"), ("ku", "Kurdish", "курдский", "Kurdî"), ("nl", "Dutch", "нидерландский", "Nederlands"),
]
LANG_NAMES = {c: en for c, en, _, _ in LANG_REG}

# explicit "answer in <language>" requests, in the languages students actually write in
LANG_REQ = [
    ("en", r"english|انجليز|إنجليز|انكليز|إنكليز|по[- ]?английски|на английском|英语|英文"),
    ("ru", r"russian|روси|по[- ]?русски|на русском|俄语|俄文"),
    ("zh", r"chinese|صيني|по[- ]?китайски|на китайском|中文|汉语|漢語|普通话"),
    ("ar", r"arabic|عربي|بالعربية|по[- ]?арабски|на арабском|阿拉伯语"),
    ("es", r"spanish|español|espanol|по[- ]?испански|на испанском|испанский"),
    ("fr", r"french|français|francais|по[- ]?французски|на французском|французский"),
    ("ko", r"korean|한국어|한국말|по[- ]?корейски|на корейском|корейский"),
    ("ja", r"japanese|日本語|по[- ]?японски|на японском|японский"),
]


def requested_lang(text):
    """Return a language code only if the user is explicitly asking for replies in that language."""
    t = text.lower()
    if len(t) > 80: return None
    for code, pat in LANG_REQ:
        if re.search(pat, t): return code
    return None


def detect_script_lang(text):
    """Cheap language guess from the script and common Spanish/French function words."""
    if re.search(r"[\u0600-\u06FF]", text): return "ar"
    if re.search(r"[\uAC00-\uD7AF]", text): return "ko"
    if re.search(r"[\u3040-\u30FF]", text): return "ja"
    if re.search(r"[\u4e00-\u9fff]", text): return "zh"
    if re.search(r"[\u0400-\u04FF]", text): return "ru"
    words = set(re.findall(r"[a-záéíóúüñàâçéèêëîïôùûüÿœæ]+", text.lower()))
    es = {"el", "la", "los", "las", "de", "del", "que", "y", "en", "un", "una", "por", "para", "con", "hola", "gracias", "está", "estás", "cómo", "dónde", "qué", "mi", "me", "tengo", "quiero"}
    fr = {"le", "la", "les", "des", "du", "de", "que", "et", "est", "une", "un", "dans", "pour", "avec", "bonjour", "merci", "je", "vous", "nous", "être", "suis", "comment", "où", "quoi", "mon", "ma", "mes"}
    es_score = len(words & es) + (2 if words & {"hola", "gracias", "está", "estás", "cómo", "dónde", "qué", "tengo", "quiero"} else 0)
    fr_score = len(words & fr) + (2 if words & {"bonjour", "merci", "je", "vous", "nous", "être", "suis", "comment", "où", "quoi"} else 0)
    if es_score >= 2 and es_score > fr_score: return "es"
    if fr_score >= 2 and fr_score > es_score: return "fr"
    if re.search(r"[A-Za-z]", text): return "en"
    return None


def lang_directive(lang):
    n = LANG_NAMES.get(lang, lang)
    return {"role": "system", "content": (
        f"FINAL LANGUAGE REQUIREMENT: write the entire next reply ONLY in {n} (ISO code {lang}), "
        "regardless of the language used in conversation history or source documents. "
        "The knowledge base is Russian: translate all Russian prose, headings, labels and descriptions; "
        "do not quote Russian source sentences verbatim. For Russian personal names, use a phonetic "
        "transliteration in the requested language/script and do not leave the name in Cyrillic. "
        "Keep email addresses, URLs, phone numbers, dates, building numbers and official IDs exactly unchanged. "
        "For every non-Russian reply, do not output any Cyrillic characters. "
        f"If the user's last message only asks to change language, answer their previous question in {n}."
    )}


tr = lambda lang: T.get(lang or "en", T["en"])


def norm_lang(x, default=None):
    x = str(x or "").strip().lower().replace("_", "-")[:2]
    return x if x in LANG_NAMES else default


ASK = {"ru": "Хотите связаться с консультантом? (да / нет)", "en": "Would you like to contact an advisor? (yes / no)",
       "ar": "هل تريد التواصل مع مستشار؟ (نعم / لا)", "zh": "需要联系顾问吗？（是 / 否）",
       "es": "¿Quieres contactar con un asesor? (sí / no)", "fr": "Souhaitez-vous contacter un conseiller ? (oui / non)",
       "ko": "상담원과 연결해 드릴까요? (예 / 아니요)", "ja": "相談員に連絡しますか？（はい／いいえ）"}
DECLINED = {"ru": "Хорошо. Если понадобится консультант, напишите.", "en": "Okay. Just tell me if you need an advisor.",
            "ar": "حسناً. أخبرني إذا احتجت إلى مستشار.", "zh": "好的。需要顾问时请告诉我。",
            "es": "De acuerdo. Dime si necesitas un asesor.", "fr": "D'accord. Dites-moi si vous avez besoin d'un conseiller.",
            "ko": "알겠습니다. 상담원이 필요하면 말씀해 주세요.", "ja": "わかりました。相談員が必要なときはお知らせください。"}
NO_ADVISOR = {"ru": "Сейчас консультант недоступен. Ваш запрос сохранён, сотрудник увидит его позже. Пока можете задать вопрос мне. Если дело срочное и опасное, звоните 112.",
              "en": "No advisor is available right now. Your request is saved and staff will see it later. Meanwhile you can ask me. If it is urgent and dangerous, call 112.",
              "ar": "لا يتوفر مستشار حالياً. حُفظ طلبك وسيراه الموظف لاحقاً، ويمكنك أن تسألني في الأثناء. إذا كان الأمر عاجلاً وخطيراً فاتصل بالرقم 112.",
              "zh": "目前没有顾问在线。您的请求已保存，工作人员稍后会看到。期间可以继续问我。如情况紧急危险，请拨打 112。",
              "es": "Ahora no hay ningún asesor disponible. Tu solicitud se ha guardado y el personal la verá más tarde. Mientras tanto, puedes preguntarme. Si es una emergencia peligrosa, llama al 112.",
              "fr": "Aucun conseiller n'est disponible pour le moment. Votre demande est enregistrée et le personnel la verra plus tard. En attendant, vous pouvez me poser vos questions. En cas de danger urgent, appelez le 112.",
              "ko": "현재 상담원이 없습니다. 요청은 저장되었으며 직원이 나중에 확인합니다. 그동안 저에게 질문하셔도 됩니다. 긴급하고 위험한 상황이면 112에 전화하세요.",
              "ja": "現在、相談員が対応できません。ご依頼は保存され、後ほどスタッフが確認します。その間、私に質問できます。緊急かつ危険な場合は112に電話してください。"}
YES = re.compile(r"^\s*(да|yes|نعم|اي|أجل|是|好|sí|si|oui|예|네|はい)[\s.!。！؟?]*$", re.I)
NO = re.compile(r"^\s*(нет|no|لا|否|不|no|non|아니요|아니오|いいえ)[\s.!。！؟?]*$", re.I)

EMERGENCY = {
    "ru": "🚨 Если ваша жизнь или здоровье под угрозой, **прямо сейчас звоните 112** (или 103, скорая помощь). Если рядом есть люди, позовите на помощь.\n\nНапишите коротко: **что случилось и где вы находитесь** (корпус, комната или адрес)?",
    "en": "🚨 If your life or health is in danger, **call 112 right now** (or 103 for an ambulance). If anyone is nearby, ask them for help.\n\nTell me briefly: **what happened and where are you** (building, room or address)?",
    "ar": "🚨 إذا كانت حياتك أو صحتك في خطر، **اتصل الآن بالرقم 112** (أو 103 للإسعاف). وإن كان بقربك أحد فاطلب منه المساعدة.\n\nاكتب لي باختصار: **ماذا حدث وأين أنت** (المبنى أو الغرفة أو العنوان)؟",
    "zh": "🚨 如果您的生命或健康有危险，**请立即拨打 112**（急救车 103）。身边有人的话，请向他们求助。\n\n请简单告诉我：**发生了什么，您在哪里**（楼号、房间或地址）？",
    "es": "🚨 Si tu vida o tu salud están en peligro, **llama al 112 ahora mismo** (o al 103 para una ambulancia). Si hay alguien cerca, pídele ayuda.\n\nCuéntame brevemente: **¿qué ha pasado y dónde estás** (edificio, habitación o dirección)?",
    "fr": "🚨 Si votre vie ou votre santé est en danger, **appelez immédiatement le 112** (ou le 103 pour une ambulance). Si quelqu'un est près de vous, demandez-lui de l'aide.\n\nDites-moi brièvement : **que s'est-il passé et où êtes-vous** (bâtiment, chambre ou adresse) ?",
    "ko": "🚨 생명이나 건강이 위험하다면 **지금 바로 112**(구급차는 103)에 전화하세요. 주변에 사람이 있다면 도움을 요청하세요.\n\n간단히 알려 주세요: **무슨 일이 있었고 어디에 있나요**(건물, 방 또는 주소)?",
    "ja": "🚨 命や健康に危険がある場合は、**今すぐ112**（救急車は103）に電話してください。近くに人がいれば助けを求めてください。\n\n簡潔に教えてください：**何が起き、どこにいますか**（建物、部屋、住所）？"
}

NO_TEXT = {"en": "I can only read text for now. Please type your question.", "ru": "Пока я понимаю только текст. Пожалуйста, напишите вопрос.",
           "ar": "أستطيع حالياً قراءة النص فقط. من فضلك اكتب سؤالك.", "zh": "目前我只能读取文字，请把问题打出来。",
           "es": "Por ahora solo puedo leer texto. Escribe tu pregunta, por favor.",
           "fr": "Pour le moment, je ne peux lire que le texte. Veuillez saisir votre question.",
           "ko": "현재는 텍스트만 읽을 수 있습니다. 질문을 입력해 주세요.",
           "ja": "現在はテキストのみ読み取れます。質問を入力してください。"}

CLARIFY_FALLBACK = {"ru": "Уточните, пожалуйста, ваш вопрос.", "en": "Could you clarify your question, please?",
                    "ar": "هل يمكنك توضيح سؤالك من فضلك؟", "zh": "请具体说明一下您的问题。", "es": "¿Puede precisar su pregunta?",
                    "fr": "Pouvez-vous préciser votre question ?", "ko": "질문을 조금 더 자세히 말씀해 주시겠어요?", "ja": "ご質問をもう少し詳しく教えてください。"}
