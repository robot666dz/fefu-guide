"""Multilingual concept glossary: words in RU / EN / AR / ZH / other languages -> official RUSSIAN terms used by the
knowledge-base documents. Works without any model, so search stays good even when the LLM is unavailable."""
import re


def norm(s):
    s = re.sub(r"[\u0610-\u061a\u064b-\u065f\u0670\u06d6-\u06dc\u0640]", "", str(s).casefold())
    s = re.sub("[أإآٱ]", "ا", s).replace("ة", "ه").replace("ى", "ي").replace("ؤ", "و").replace("ئ", "ي").replace("ё", "е")
    return s


CONCEPTS = [
    (r"حساب|تفعيل|ايميل|بريد جامعي|كلمه المرور|كلمة السر|تسجيل الدخول|account|activat|log ?in|password|personal cabinet|student portal|university e-?mail|账号|账户|激活|登录|密码|邮箱|个人账|учетн|учётн|логин|пароль",
     "активация учётной записи ЕУЗ личный кабинет Мой Универ логин пароль университетская почта"),
    (r"تاشير|فيزا|visa|签证|виза|визу",
     "виза визовое оформление визы"),
    (r"تمديد|تجديد|اجدد|جدد|جددت|تجدد|مدد|امدد|extend|extension|extention|renew|renewal|延期|续签|продл",
     "продление визы продлить срок пребывания документы для продления когда подавать заявление"),
    (r"خروج|عبور|exit visa|transit|出境|过境|транзит|выездн",
     "выездная транзитная виза"),
    (r"تسجيل\s+(?:بعد|عند)\s+الوصول|التسجيل\s+بعد\s+الوصول|اشعار\s+الوصول|уведомление\s+о\s+прибытии|arrival\s+registration|register\s+after\s+arrival",
     "миграционный учёт регистрация после приезда уведомление о прибытии сроки подачи документов"),
    (r"اقامه|بطاقه الهجره|migration|registration|residence registration|登记|居留登记|迁移|миграц|регистрац",
     "миграционный учёт регистрация уведомление о прибытии отдел виз и регистраций"),
    (r"فحص طبي|كشف طبي|medical exam|medical check|体检|медосмотр|медосвидетел",
     "медосвидетельствование срок 30 дней справка медицинская"),
    (r"بصمه|بصمات|fingerprint|指纹|дактил|отпечат",
     "дактилоскопия дактилоскопическая регистрация фотографирование"),
    (r"سكن|غرفه|مبني|dorm|hostel|accommodation|\broom|宿舍|住宿|общежит|корпус",
     "общежитие заселение корпус проживание условия комнаты"),
    (r"تكلفه|سعر|اسعار|رسوم|دفع|cost|price|fee|pay|tuition|费用|价格|缴费|学费|стоимост|цена|оплат|плат",
     "стоимость оплата цены сроки обязательные расходы плата за обучение"),
    (r"my\s*uni|мой\s*универ|универ\s*не\s*работ|не\s*работает\s*(?:мой\s*)?(?:универ|кабинет)|not\s+working|doesn.?t\s+work|cannot\s+log\s*in|can.?t\s+log\s*in|cannot\s+access|no\s+access|لا\s*يعمل|لا\s*يفتح|لا\s*استطيع\s*الدخول|无法登录|打不开",
     "Мой Универ личный кабинет ЕУЗ ошибка входа доступ не работает техническая поддержка"),
    (r"كلمه\s*المرور|كلمة\s*المرور|نسيت\s*كلمه|نسيت\s*كلمة|forgot\s+password|reset\s+password|password\s+reset|парол[ьяю]\s+сбросить|сброс\s+парол|忘记密码",
     "сброс пароля восстановление доступа ЕУЗ личный кабинет"),
    (r"تامين|insurance|保险|страхов",
     "медицинская страховка ДМС"),
    (r"ضياع|ضاع|فقدان|فقدت|lost|stolen|\blose\b|丢失|丢了|遗失|护照丢了|我的护照丢了|потер",
     "потеря паспорта визы миграционной карты утеря документов"),
    (r"اقامه موقته|residence permit|temporary residence|临时居留|рвп",
     "РВПО временное проживание для обучения документы сроки"),
    (r"عمل|وظيفه|\bwork\b|\bjob\b|employment|兼职|工作|работ",
     "работа иностранные студенты трудоустройство"),
    (r"سفر|مغادره|travel|leave russia|trip|出国|旅行|поездк|выезд из росси",
     "выезд из России поездки по России"),
    (r"غياب|فصل|طرد|attendance|expel|expulsion|absence|旷课|开除|отчисл|пропуск",
     "посещаемость отчисление пропуски долги ответственность"),
    (r"admin(?:istrator)?|админ(?:истратор)?|дежурн|старший админ|dorm\s*admin|hostel\s*admin|building\s*admin|管理员|值班",
     "администратор общежития дежурный администратор старший администратор контакты корпуса телефон корпуса"),
    (r"корпус\s*\d|building\s*\d|корп\.?\s*\d|6\.1|6\.2|7\.1|7\.2|8\.1|8\.2|\b9\b|\b10\b|\b11\b|1\.8|1\.9|2\.1|мал(?:ый|ого)?\s*аякс",
     "администраторы корпусов и контакты корпус общежитие телефон"),
    (r"اتصال|تواصل|رقم|هاتف|عنوان|contact|phone|address|office|联系|电话|地址|办公室|контакт|телефон",
     "контакты куда обратиться отдел телефон адрес часы работы"),
    (r"مطار|airport|机场|аэропорт",
     "как добраться из аэропорта Владивостока до кампуса"),
    (r"وصول|وصلت|اول ايام|arrival|arrive|first days|到达|抵达|прибыт|приезд",
     "приезд первые 3 дня после приезда что подготовить"),
    (r"دبلوم|ترجمه|اعتراف|diploma|translation|recognition|文凭|翻译|认证|диплом|перевод",
     "признание иностранного диплома переводы эквивалентности"),
    (r"اثبات طالب|شهاده قيد|status certificate|proof of enrol|在读证明|справк",
     "справка о статусе студента справка об обучении"),
    (r"студенческ(?:ий|ого)?\s*офис|E\s*639|Е\s*639|шайба|student\s*office|مكتب\s*شؤون\s*الطلاب|学生事务|学生办公室",
     "студенческий офис E639 справки документы зачётная книжка отчисление восстановление"),
    (r"справк[аиуеой]*\s*(?:о\s*)?(?:статусе|обучении|месте\s*учёбы)|certificate\s*of\s*enrol|status\s*certificate|在读证明|اثبات\s*طالب",
     "справка о статусе студента справка об обучении Единое окно Мой Универ УЭП"),

    (r"نفسي|psycholog|mental|心理|психолог",
     "психологическая помощь"),
    (r"امن|قواعد|safety|rules|安全|规则|безопасн",
     "личная безопасность правила проживания какие документы носить с собой"),
    (r"تنظيف|ملاءات|بياضات|cleaning|linen|bedding|清洁|床单|уборк|бель",
     "уборка бельё общежитие"),
    (r"قبول|دعوه|admission|enrol|invitation|录取|邀请|зачислен|приглашен|поступ",
     "зачисление приглашение как стать студентом поступление абитуриент"),
    (r"عياده|مستشفي|clinic|hospital|doctor|医院|医生|клиник|врач",
     "медицинский центр ДВФУ клиника здоровье"),
    (r"حراسه|بطاقه دخول|security|\bpass\b|\baccess\b|门禁|охрана|пропуск",
     "охрана пропускной режим"),
    (r"طوارئ|emergency|紧急|экстрен|112",
     "аварийно-диспетчерская служба экстренная помощь 112"),
    (r"دعم تقني|it support|wifi|واي فاي|技术支持|вай-?фай|интернет",
     "ИТ поддержка wi-fi интернет"),
    (r"منحه|منح|scholarship|grant|stipend|奖学金|补助|стипенд|бюджет",
     "стипендия государственная квота бюджетные места льготы"),
    (r"رسوم الدراسه|الدراسه|tuition|学费|стоимость обучения|обучени",
     "плата за обучение стоимость обучения контракт"),
    (r"تقويم|جدول دراسي|semester|calendar|academic year|学期|校历|семестр|расписан|экзамен",
     "учебный календарь семестр сессия расписание экзамены"),
    (r"مواصلات|باص|باصات|حافله|bus|transport|campus|حرم جامعي|транспорт|автобус|кампус",
     "кампус транспорт автобус как добраться университет"),
    (r"بنك|بطاقه بنكيه|بطاقة بنكية|bank card|银行卡|банк|карт",
     "банковская карта банк"),
    (r"شريحه|sim|اتصال هاتفي|موبايل|شحن|手机卡|сим-?карт|оператор",
     "сим-карта мобильный оператор связь"),
    (r"مكتبه|library|图书馆|библиотек",
     "библиотека"),
    (r"رياضه|رياضة|\bsport\b|gym|体育|健身|спорт|бассейн",
     "спорт спортивный комплекс бассейн"),
    (r"نادي|نوادي|club|event|活动|社团|клуб|мероприят",
     "студенческие клубы мероприятия"),
    (r"تاهيل|تهيئة|orientation|adaptation|انتقال|新生|адаптац|ориентац",
     "адаптация иностранных студентов мероприятия"),
    (r"حجاب|حقيبه|набор|packing",
     "что взять с собой в общежитие"),
    (r"تحويل|money transfer|remittance|汇款|перевод денег",
     "перевод денег из-за рубежа"),
    (r"معاقبه|عقاب|penalty|punish|惩罚|наказан",
     "ответственность нарушение штраф депортация"),
    (r"ترحيل|deport|deportation|遣返|депорт|просроч|overstay",
     "депортация просрочка визы нарушения"),
    (r"تامين صحي|التامين الطبي|health insurance|医疗|дмс",
     "дмс медицинская страховка"),
    (r"عقد|contract|agreement|合同|договор|контракт",
     "договор об оказании образовательных услуг контракт"),
    (r"غياب عن الدراسه|تاخر|miss class|旷课|прогул",
     "посещаемость пропуски занятия"),
    (r"رسوم|خدمه|help desk|support|دعم|поддержк",
     "поддержка помощь"),
    (r"طابور|دور|انتظار|queue|ticket|排队|очередь|талон",
     "очередь талон кабинет E744"),
    (r"زياره|visit|визит",
     "визит приём"),
]


# Search parity for all eight product languages (ru/en/ar/zh/es/fr/ko/ja).
# These are query-side aliases only: source facts remain in the Russian KB.
# Keep expressions concept-specific to avoid broad substring collisions.
CONCEPTS.extend([
    # Visa, migration and arrival
    (r"perd[ií]\s+(?:mi\s+)?pasaporte|he\s+perdido\s+mi\s+pasaporte|visado|visa|visas|prorroga(?:r|cion)?|renova(?:r|cion)|extensi[oó]n de visa|ampliar la visa|permiso de residencia|registro migratorio|registro de llegada|notificaci[oó]n de llegada|examen m[eé]dico|reconocimiento m[eé]dico|huellas dactilares|biometr[ií]a|pasaporte perdido|perd[ií] el pasaporte|tarjeta migratoria",
     "виза продление визы продлить срок пребывания миграционный учёт регистрация после приезда уведомление о прибытии медосмотр дактилоскопия потеря паспорта миграционной карты"),
    (r"j.ai\s+perdu\s+mon\s+passeport|perdu\s+(?:mon\s+)?passeport|visa|visas|prolongation de visa|renouvellement de visa|prolonger le visa|titre de s[eé]jour|enregistrement migratoire|enregistrement [àa] l.arriv[eé]e|notification d.arriv[eé]e|examen m[eé]dical|empreintes digitales|passeport perdu|perdu mon passeport|carte de migration",
     "виза продление визы продлить срок пребывания миграционный учёт регистрация после приезда уведомление о прибытии медосмотр дактилоскопия потеря паспорта миграционной карты"),
    (r"여권.{0,8}잃어버렸|여권을\s*분실|비자|비자를|비자 연장|비자 갱신|체류 기간|체류 허가|이민 등록|입국 신고|도착 신고|건강 검진|건강검진|지문|생체 인식|여권 분실|여권을 잃어버|이민 카드",
     "виза продление визы продлить срок пребывания миграционный учёт регистрация после приезда уведомление о прибытии медосмотр дактилоскопия потеря паспорта миграционной карты"),
    (r"パスポートを紛失|パスポートをなく|旅券を紛失|ビザ|査証|ビザ延長|ビザ更新|滞在期間|在留許可|移民登録|到着届|入国後の登録|健康診断|指紋|生体認証|パスポート紛失|旅券紛失|移民カード",
     "виза продление визы продлить срок пребывания миграционный учёт регистрация после приезда уведомление о прибытии медосмотр дактилоскопия потеря паспорта миграционной карты"),
    # Dormitory and room
    (r"residencia|dormitorio|alojamiento|hostal|habitaci[oó]n|cambiar de habitaci[oó]n|administrador(?:a)? de residencia|precio del alojamiento|coste del dormitorio",
     "общежитие заселение корпус проживание условия комнаты смена комнаты администратор общежития стоимость общежития"),
    (r"r[eé]sidence universitaire|foyer|logement|dortoir|chambre|changer de chambre|responsable de r[eé]sidence|prix du logement|co[uû]t du dortoir",
     "общежитие заселение корпус проживание условия комнаты смена комнаты администратор общежития стоимость общежития"),
    (r"기숙사|기숙사 방|방 변경|방을 바꾸|기숙사 관리자|기숙사 비용|숙소|생활관",
     "общежитие заселение корпус проживание условия комнаты смена комнаты администратор общежития стоимость общежития"),
    (r"寮|学生寮|寮の部屋|部屋変更|部屋を変え|寮の管理人|寮費|宿舎",
     "общежитие заселение корпус проживание условия комнаты смена комнаты администратор общежития стоимость общежития"),
    # Student account and IT
    (r"cuenta de estudiante|cuenta universitaria|activar la cuenta|correo universitario|contrase[nñ]a|restablecer la contrase[nñ]a|portal del estudiante|no puedo iniciar sesi[oó]n|soporte t[eé]cnico|wifi|internet",
     "активация учётной записи ЕУЗ личный кабинет Мой Универ логин пароль университетская почта сброс пароля ИТ поддержка интернет"),
    (r"compte [eé]tudiant|compte universitaire|activer le compte|courriel universitaire|mot de passe|r[eé]initialiser le mot de passe|portail [eé]tudiant|impossible de se connecter|assistance informatique|wifi|internet",
     "активация учётной записи ЕУЗ личный кабинет Мой Универ логин пароль университетская почта сброс пароля ИТ поддержка интернет"),
    (r"학생 계정|대학교 계정|계정 활성화|학교 이메일|비밀번호|비밀번호 재설정|학생 포털|로그인할 수 없|로그인 안|기술 지원|와이파이|인터넷",
     "активация учётной записи ЕУЗ личный кабинет Мой Универ логин пароль университетская почта сброс пароля ИТ поддержка интернет"),
    (r"学生アカウント|大学アカウント|アカウント有効化|大学メール|パスワード|パスワード再設定|学生ポータル|ログインできない|ログインできません|ITサポート|技術サポート|wifi|インターネット",
     "активация учётной записи ЕУЗ личный кабинет Мой Универ логин пароль университетская почта сброс пароля ИТ поддержка интернет"),
    # Fees, study and scholarships
    (r"matr[ií]cula|colegiatura|pago de estudios|tasas universitarias|beca|becas|calendario acad[eé]mico|horario de clases|ex[aá]menes|repetir examen|deuda acad[eé]mica|expulsi[oó]n|ausencias",
     "оплата обучения стоимость обучения стипендия государственная квота учебный календарь расписание экзамены пересдачи задолженности отчисление пропуски"),
    (r"frais de scolarit[eé]|frais universitaires|paiement des [eé]tudes|bourse|bourses|calendrier universitaire|emploi du temps|examens|rattrapage|dette acad[eé]mique|exclusion|absences",
     "оплата обучения стоимость обучения стипендия государственная квота учебный календарь расписание экзамены пересдачи задолженности отчисление пропуски"),
    (r"등록금|학비|수업료|학비 납부|장학금|학사 일정|수업 시간표|시험|재시험|학사 경고|제적|결석",
     "оплата обучения стоимость обучения стипендия государственная квота учебный календарь расписание экзамены пересдачи задолженности отчисление пропуски"),
    (r"授業料|学費|学費の支払い|奨学金|学年暦|時間割|試験|再試験|学業未払い|退学|欠席",
     "оплата обучения стоимость обучения стипендия государственная квота учебный календарь расписание экзамены пересдачи задолженности отчисление пропуски"),
    # Contacts, transport, health, documents
    (r"contacto|tel[eé]fono|direcci[oó]n|oficina|a qui[eé]n contactar|centro m[eé]dico|seguro m[eé]dico|cl[ií]nica|hospital|transporte|autob[uú]s|aeropuerto|tarjeta bancaria|banco|trabajo|empleo|documentos|certificado de estudiante|diploma",
     "контакты куда обратиться телефон адрес медицинский центр медицинская страховка клиника транспорт автобус аэропорт банковская карта работа документы справка о статусе студента диплом"),
    (r"contact|t[eé]l[eé]phone|adresse|bureau|qui contacter|centre m[eé]dical|assurance maladie|clinique|h[oô]pital|transport|bus|a[eé]roport|carte bancaire|banque|travail|emploi|documents|certificat de scolarit[eé]|dipl[oô]me",
     "контакты куда обратиться телефон адрес медицинский центр медицинская страховка клиника транспорт автобус аэропорт банковская карта работа документы справка о статусе студента диплом"),
    (r"연락처|전화번호|주소|사무실|어디에 문의|의료 센터|건강 보험|병원|교통|버스|공항|은행 카드|은행|일자리|취업|서류|재학 증명서|졸업장",
     "контакты куда обратиться телефон адрес медицинский центр медицинская страховка клиника транспорт автобус аэропорт банковская карта работа документы справка о статусе студента диплом"),
    (r"連絡先|電話番号|住所|窓口|どこに問い合わせ|医療センター|健康保険|病院|交通|バス|空港|銀行カード|銀行|仕事|アルバイト|書類|在学証明書|卒業証書",
     "контакты куда обратиться телефон адрес медицинский центр медицинская страховка клиника транспорт автобус аэропорт банковская карта работа документы справка о статусе студента диплом"),
])

COMPILED = [(re.compile(norm(p)), ru) for p, ru in CONCEPTS]


def expand(text):
    t = norm(text)
    seen, out = set(), []
    for rx, ru in COMPILED:
        if rx.search(t):
            for w in ru.split():
                if w not in seen:
                    seen.add(w)
                    out.append(w)
    return " ".join(out)



def intent_hints(text):
    """Return narrow intent labels used only to improve ranking of high-value procedures."""
    t = norm(text)
    rules = {
        "visa_extension": r"renew|renewal|extend.{0,12}visa|visa.{0,12}extension|renovar|renovacion|prorroga|extension de visa|prolong\w*.{0,12}visa|renouvel\w*.{0,12}visa|renouvellement.{0,12}visa|prolongation de visa|비자.{0,8}(연장|갱신)|(ビザ|査証).{0,8}(延長|更新)|续签|延期|تجديد|تمديد|продл",
        "dorm_price": r"cost.{0,12}(dorm|hostel|accommodation)|price.{0,12}(dorm|hostel|room)|cu[aá]nto cuesta.{0,12}(dorm|residencia|alojamiento)|precio.{0,12}(dorm|residencia)|combien.{0,12}(logement|dortoir)|prix.{0,12}(logement|r[eé]sidence)|기숙사.{0,8}(비용|가격)|(寮|宿舎).{0,8}(費|料金|いくら)|宿舍.{0,8}(费用|价格)|سعر.{0,8}(السكن|الغرفه)|تكلفه.{0,8}السكن|стоимост.{0,12}общежит|сколько.{0,12}общежит",
        "lost_passport": r"lost.{0,12}passport|passport.{0,12}lost|perd[ií].{0,12}pasaporte|pasaporte.{0,12}perdid|perdu.{0,12}passeport|passeport.{0,12}perdu|여권.{0,10}(분실|잃어버)|(パスポート|旅券).{0,10}(紛失|なく)|丢失.{0,8}护照|护照.{0,8}(丢失|丢了)|我的护照丢了|فقد.{0,8}جواز|ضياع.{0,8}جواز|потер.{0,8}паспорт",
        "account_activation": r"activat.{0,12}account|account.{0,12}activat|activar.{0,12}cuenta|activer.{0,12}compte|계정.{0,8}활성화|アカウント.{0,8}有効化|激活.{0,8}账号|تفعيل.{0,8}حساب|активац.{0,12}(учет|учёт|аккаунт)",
    }
    return {name for name, pattern in rules.items() if re.search(pattern, t, re.I)}

def expand_parts(text):
    t = norm(text)
    return [ru for rx, ru in COMPILED if rx.search(t)]
