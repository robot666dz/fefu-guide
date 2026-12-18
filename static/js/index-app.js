const I = {
ru: {
  skip:"К содержимому", brand:"ДВФУ Гид", brandsub:"Помощник для иностранных студентов",
  tabs:["Помощник","Инструменты","Контакты и адреса"],
  h1:"Жизнь и учёба в ДВФУ: ответы по официальным документам",
  lead:"Спросите о визе, регистрации, медосвидетельствовании, общежитии или расходах. Ответ основан на официальных документах университета и содержит практические шаги.",
  chatTitle:"Помощник для иностранных студентов", chatSub:"Отвечает только по документам университета",
  advOn:"Консультант на связи", advOff:"Бот отвечает", human:"Связаться с консультантом", queue:"Взять талон в очередь", myt:"Мой талон",
  ph:"Задайте вопрос на любом языке", secShort:"сек", note:"Помощник может ошибаться. Важные сроки подтвердите в офисе.",
  greet:"Здравствуйте! Я помощник для иностранных студентов ДВФУ. Отвечаю на основе официальных документов университета: подробно и по шагам. С чего начнём?",
  topicsT:"Частые темы", profT:"Ваша ситуация", profHint:"Помогает давать более точные ответы.",
  stageL:"Где вы сейчас?", stageO:["Ещё не приехал(а)","Только приехал(а)","Уже учусь"],
  basisL:"Форма обучения", basisO:["Контракт (платно)","Бюджет / квота"], none:"Не выбрано",
  copy:"Копировать", copied:"Скопировано", good:"Ответ помог", bad:"Ответ не помог", thanks:"Спасибо за оценку! Вы можете продолжать задавать вопросы в этом чате.",
  newc:"Новый чат", newq:"Начать новый чат? Текущая переписка будет очищена.", exp:"Сохранить переписку", mic:"Голосовой ввод", send:"Отправить", theme:"Сменить тему",
  srcT:"Источники", open_deadline:"Открыть калькулятор сроков", open_costs:"Открыть расчёт расходов",
  s1:"Разбираю вопрос…", s2:"Ищу в официальных документах…", s3:"Готовлю ответ…", s4:"Это занимает чуть дольше обычного, подождите немного…", busyph:"Бот работает над ответом…",
  wait:"Запрос отправлен. Ожидаем ответа консультанта…", closed:"Диалог завершён. Чтобы продолжить, начните новый чат.", hum:"Вы общаетесь с консультантом", staff:"Консультант",
  err:"Не удалось получить ответ. Проверьте соединение и повторите попытку.", retry:"Повторить", slow:"Слишком много запросов. Подождите минуту.",
  toolsT:"Инструменты", toolsLead:"Расчёты по правилам из официальных документов ДВФУ. Введённые данные хранятся только в вашем браузере.",
  dl:{T:"Калькулятор сроков", lead:"Укажите дату приезда, чтобы увидеть, что и когда нужно сделать.", arr:"Дата въезда в Россию", visa:"Виза действует до (необязательно)", med:"Дата медосвидетельствования (необязательно)",
    reg:"Регистрация в Отделе виз и регистраций (E744)", regN:"в течение 3 дней после въезда (брошюра ДВФУ); лучше прийти в день приезда или на следующий день", notify:"Уведомить Отдел по работе с иностранными студентами (E745)", notifyN:"в течение 3 дней после приезда",
    med30:"Медосвидетельствование", med30N:"30 календарных дней со дня въезда (закон № 162-ФЗ, с 1 сентября 2026). Справка действует 1 год", fp30:"Дактилоскопия и фотографирование", fp30N:"90 календарных дней со дня въезда (новый закон). Только после справки о медосвидетельствовании, поэтому сначала пройдите медосвидетельствование",
    visa2:"Подать документы на продление визы", visa2N:"за 2 месяца до окончания визы", medv:"Справка о медосвидетельствовании действует до", medvN:"12 месяцев; следующее освидетельствование нужно пройти в течение 30 дней после окончания срока справки",
    day:"День {n} из 30", late:"просрочено на {n} дн.", done:"Уже сделано", doneTag:"✓ сделано", today:"сегодня", left:"осталось {n} дн.", empty:"Выберите дату въезда, и здесь появится ваш график.", ask:"Спросить помощника о сроках", note:"Это ориентир по правилам из документов. Точные сроки подтвердите в офисе.", expires:"виза до"},
  co:{T:"Расчёт расходов", lead:"Обязательные платежи по данным университета. Отметьте то, что относится к вам.", appl:"Заявочный взнос (один раз, после зачисления на контракт)", equiv:"Свидетельство об эквивалентности иностранного документа об образовании",
    dorm:"Общежитие, в месяц (тариф «Студенческий» с 01.09.2026)", roomL:"Корпус и тип номера", discL:"Льгота", discNone:"Без льготы", disc50:"Скидка 50%", discFree:"Бесплатно (освобождение от оплаты)", perBed:"за место", perRoom:"за номер", discNA:"Льготы не действуют для этого номера (только корпуса 6–11 и «Малый Аякс», без кондиционера).", dormNA:"Цены на общежитие временно недоступны. Спросите помощника.", months:"мес.", ins:"Медицинская страховка (ДМС), в год (наличными, офис E745)", years:"лет", dact:"Дактилоскопия (один раз, после первого приезда)", med:"Медосвидетельствование (только наличными)",
    visaI:"Виза в университете: оформление или продление", times:"раз", exitV:"Транзитная (выездная) виза, если срок пребывания сокращён", tuition:"Плата за обучение за год (по вашему договору)", total:"Итого", note:"Суммы предварительные и могут измениться. Транспорт и личные расходы не включены.", ask:"Спросить помощника о расходах"},
  ck:{T:"Чек-лист студента", lead:"Шаги из официальных правил. Отметки сохраняются в браузере.", g:["До приезда","Первые три дня","В течение 30 дней","Во время учёбы"], progress:"Выполнено {a} из {b}", reset:"Сбросить",
    a1:"Отправить билет с ФИО, датой и временем прилёта на interadvising@dvfu.ru не позднее чем за 7 дней до приезда", a2:"Подготовить паспорт и его нотариальный перевод, документы об образовании с нотариальным переводом", a3:"Взять 10 000–15 000 рублей наличными или на карте: на дорогу, первый месяц и страховку",
    b1:"Сообщить о прибытии в Отдел по работе с иностранными студентами (E745)", b2:"Встать на миграционный учёт в Отделе виз и регистраций (E744) в течение 3 дней после въезда", b3:"Подписать все документы в личном кабинете (раздел «Заселение»), чтобы увидеть номер корпуса общежития", b4:"Активировать единую учётную запись и университетскую почту, проверять её каждый день",
    c1:"Пройти медосвидетельствование в течение 30 дней со дня въезда (новый закон, с 1 сентября 2026)", c2:"Сдать отпечатки пальцев и сфотографироваться (государственная дактилоскопическая регистрация) после получения справки (в течение 90 дней)", c3:"Оформить добровольное медицинское страхование (ДМС)",
    d1:"Ходить на занятия: пропуск более 30 % ведёт к отчислению без возврата оплаты", d2:"Всегда носить с собой паспорт, визу, миграционную карту и уведомление о регистрации", d3:"Подавать письменное заявление за 3 рабочих дня до любой поездки и вставать на учёт после возвращения", d4:"Подать документы на продление визы за 2 месяца до её окончания"},
  dir:{T:"Контакты и адреса", lead:"Офисы на кампусе и места в городе, куда вам понадобится приехать.", offices:"Офисы университета", places:"Места во Владивостоке", room:"Кабинет", phone:"Телефон", mail:"Почта", hours:"Часы работы", lunch:"обед", days:"Пн–Пт", ext:"доб.", copy:"Копировать", copyAddr:"Копировать адрес (для такси)", ymap:"Яндекс Карты", gmap:"Google Maps", official:"Официальные страницы", site:"Сайт"},
  foot:"Помощник построен на документах ДВФУ и не заменяет консультацию офиса.",
  topics:[["id","Виза и продление","Документы, сроки, оплата","Как продлить визу? Какие документы нужны и когда их подавать?"],["plane","Первые дни после приезда","Уведомление и регистрация","Что нужно сделать в первые дни после приезда?"],["pulse","Медосвидетельствование и дактилоскопия","Где, сколько и в какой срок","Где пройти медосвидетельствование и сдать отпечатки пальцев (обязательная государственная дактилоскопическая регистрация), сколько это стоит и в какой срок?"],["shield","Разрешение на проживание для учёбы","РВПО: документы и сроки","Как получить временное разрешение на проживание для учёбы (РВПО)?"],["wallet","Расходы и оплата","Обязательные платежи","Какие обязательные расходы есть во время учёбы и как оплатить обучение?"],["home","Общежитие","Условия и заселение","Как устроено общежитие и как узнать номер своего корпуса?"],["alert","Потеря документов","Паспорт, виза, миграционная карта","Что делать, если я потерял(а) паспорт или миграционную карту?"],["phone","Контакты офисов","Кабинеты, телефоны, часы работы","Как связаться с Отделом по работе с иностранными студентами и Отделом виз и регистраций и когда они работают?"]]
},
en: {
  skip:"Skip to content", brand:"FEFU Guide", brandsub:"Assistant for international students",
  tabs:["Assistant","Tools","Contacts and addresses"],
  h1:"Studying and living at FEFU: answers from official documents",
  lead:"Ask about your visa, registration, medical exam, dormitory or costs. Answers are based on official university documents and explain the practical steps.",
  chatTitle:"Assistant for International Students", chatSub:"Answers only from university documents",
  advOn:"Advisor online", advOff:"Bot is answering", human:"Talk to an advisor", queue:"Take a queue ticket", myt:"My ticket",
  ph:"Ask your question in any language", secShort:"s", note:"The assistant can make mistakes. Confirm important deadlines with the office.",
  greet:"Hello! I'm the FEFU assistant for international students. I answer based on official university documents, with clear practical steps. What would you like to know?",
  topicsT:"Common topics", profT:"Your situation", profHint:"Helps the assistant give more precise answers.",
  stageL:"Where are you now?", stageO:["Not arrived yet","Just arrived","Already studying"],
  basisL:"Study basis", basisO:["Fee-paying (contract)","State-funded / quota"], none:"Not selected",
  copy:"Copy", copied:"Copied", good:"Helpful answer", bad:"Not helpful", thanks:"Thank you for your rating! You can keep asking questions in this chat.",
  newc:"New chat", newq:"Start a new chat? The current conversation will be cleared.", exp:"Save conversation", mic:"Voice input", send:"Send", theme:"Switch theme",
  srcT:"Sources", open_deadline:"Open the deadline calculator", open_costs:"Open the cost estimate",
  s1:"Understanding your question…", s2:"Searching official documents…", s3:"Writing the answer…", s4:"This is taking a bit longer than usual, please wait…", busyph:"Working on your answer…",
  wait:"Request sent. Waiting for an advisor…", closed:"This conversation has ended. Start a new chat to continue.", hum:"You are chatting with an advisor", staff:"Advisor",
  err:"Could not get an answer. Check your connection and try again.", retry:"Retry", slow:"Too many requests. Please wait a minute.",
  toolsT:"Tools", toolsLead:"Calculations based on the rules in official FEFU documents. What you enter stays in your browser.",
  dl:{T:"Deadline calculator", lead:"Enter your arrival date to see what to do and by when.", arr:"Date you entered Russia", visa:"Visa valid until (optional)", med:"Medical exam date (optional)",
    reg:"Register at the Visa and Registration Office (E744)", regN:"within 3 days of entry (FEFU brochure); best on the day of arrival or the next day", notify:"Notify the International Student Office (E745)", notifyN:"within 3 days of arrival",
    med30:"Medical examination", med30N:"30 calendar days from entry (Federal Law 162-FZ, since 1 September 2026). The certificate is valid for 1 year", fp30:"Fingerprinting and photo", fp30N:"90 calendar days from entry (new law). Only after the medical certificate, so do the medical exam first",
    visa2:"Submit documents for the visa extension", visa2N:"2 months before the visa expires", medv:"Medical certificate valid until", medvN:"12 months; repeat the exam within 30 days after the certificate expires",
    day:"Day {n} of 30", late:"overdue by {n} d", done:"Already done", doneTag:"✓ done", today:"today", left:"{n} d left", empty:"Pick your entry date and your schedule appears here.", ask:"Ask the assistant about deadlines", note:"A guide based on the rules in the documents. Confirm exact dates with the office.", expires:"visa until"},
  co:{T:"Cost estimate", lead:"Mandatory payments from university information. Tick what applies to you.", appl:"Application fee (once, after enrollment on a contract basis)", equiv:"Certificate of equivalence of a foreign education document",
    dorm:"Dormitory, per month (Student tariff from 1 Sep 2026)", roomL:"Building and room type", discL:"Discount", discNone:"No discount", disc50:"50% discount", discFree:"Free (exempt from payment)", perBed:"per bed", perRoom:"per room", discNA:"Discounts do not apply to this room (only buildings 6–11 and Maly Ayax, without air conditioning).", dormNA:"Dormitory prices are temporarily unavailable. Ask the assistant.", months:"months", ins:"Medical insurance (ДМС), per year (cash, office E745)", years:"years", dact:"Fingerprinting (once, after first arrival)", med:"Medical exam (cash only)",
    visaI:"Visa through the university: issuance or extension", times:"times", exitV:"Transit (exit) visa, if your stay is shortened", tuition:"Annual tuition (from your contract)", total:"Total", note:"Amounts are preliminary and may change. Transport and personal expenses are not included.", ask:"Ask the assistant about costs"},
  ck:{T:"Student checklist", lead:"Steps from the official rules. Your ticks are saved in the browser.", g:["Before arrival","First three days","Within 30 days","During your studies"], progress:"{a} of {b} done", reset:"Reset",
    a1:"Send your ticket with full name, arrival date and time to interadvising@dvfu.ru at least 7 days before arrival", a2:"Prepare your passport and its notarized translation, and education documents with notarized translation", a3:"Bring 10,000–15,000 rubles in cash or on a card for the trip, the first month and insurance",
    b1:"Notify the International Student Office (E745) of your arrival", b2:"Register at the Visa and Registration Office (E744) within 3 days of entry", b3:"Sign all documents in the personal cabinet (Check-in section) to see your dormitory building", b4:"Activate the unified student account and the university e-mail, and check it daily",
    c1:"Complete the medical examination within 30 days of entry (new law, since 1 September 2026)", c2:"Get fingerprinted and photographed (mandatory state fingerprint registration) after receiving the medical certificate (within 90 days)", c3:"Take out voluntary health insurance (ДМС)",
    d1:"Attend classes: missing more than 30% leads to expulsion without a refund", d2:"Always carry your passport, visa, migration card and registration notice", d3:"Apply in writing 3 working days before any trip and register again after you return", d4:"Submit visa extension documents 2 months before the visa expires"},
  dir:{T:"Contacts and addresses", lead:"Campus offices and the places in the city you will need to visit.", offices:"University offices", places:"Places in Vladivostok", room:"Room", phone:"Phone", mail:"E-mail", hours:"Hours", lunch:"lunch", days:"Mon–Fri", ext:"ext.", copy:"Copy", copyAddr:"Copy address (for a taxi driver)", ymap:"Yandex Maps", gmap:"Google Maps", official:"Official pages", site:"Website"},
  foot:"The assistant is built on FEFU documents and does not replace advice from the office.",
  topics:[["id","Visa and extension","Documents, deadlines, payment","How do I extend my visa? Which documents do I need and when do I submit them?"],["plane","First days after arrival","Notification and registration","What do I need to do in the first days after I arrive?"],["pulse","Medical exam and fingerprinting","Where, how much, how soon","Where do I do the medical exam and fingerprinting (mandatory state fingerprint registration), how much does it cost and what is the deadline?"],["shield","Residence permit for study","РВПО: documents and timing","How do I get a temporary residence permit for study (РВПО)?"],["wallet","Costs and payment","Mandatory payments","What mandatory expenses are there during my studies and how do I pay tuition?"],["home","Dormitory","Conditions and check-in","How does the dormitory work and how do I find out my building number?"],["alert","Lost documents","Passport, visa, migration card","What should I do if I lose my passport or migration card?"],["phone","Office contacts","Rooms, phones, opening hours","How can I contact the International Student Office and the Visa and Registration Office, and when are they open?"]]
},
zh: {
  skip:"跳到内容", brand:"ДВФУ 指南", brandsub:"国际学生智能助手",
  tabs:["助手","工具","联系与地址"],
  h1:"在 ДВФУ 学习与生活：依据官方文件的解答",
  lead:"可询问签证、登记、体检、宿舍或费用。每条回答都包含步骤、材料清单和来源链接。",
  chatTitle:"国际学生助手", chatSub:"仅依据学校文件作答",
  advOn:"顾问在线", advOff:"机器人正在回答", human:"联系顾问", queue:"取号排队", myt:"我的号码",
  ph:"请用任意语言提问", secShort:"秒", note:"助手可能出错，重要期限请向办公室确认。",
  greet:"你好！我是 ДВФУ 面向国际学生的助手。我依据官方文件分步骤详细作答，并附上来源。想了解什么？",
  topicsT:"常见主题", profT:"您的情况", profHint:"有助于给出更准确的回答。",
  stageL:"您现在在哪？", stageO:["尚未抵达","刚抵达","已在读"],
  basisL:"学习方式", basisO:["自费（合同）","公费／配额"], none:"未选择",
  copy:"复制", copied:"已复制", good:"回答有帮助", bad:"回答没帮助", thanks:"感谢您的评价！您可以继续在此聊天中提问。",
  newc:"新对话", newq:"开始新对话？当前对话将被清除。", exp:"保存对话", mic:"语音输入", send:"发送", theme:"切换主题",
  srcT:"来源", open_deadline:"打开期限计算器", open_costs:"打开费用估算",
  s1:"正在理解问题…", s2:"正在查找官方文件…", s3:"正在撰写回答…", s4:"比平时稍慢，请稍候…", busyph:"正在准备回答…",
  wait:"请求已发送，等待顾问回复…", closed:"本次对话已结束。如需继续，请开始新对话。", hum:"您正在与顾问交流", staff:"顾问",
  err:"未能获得回答，请检查网络后重试。", retry:"重试", slow:"请求过多，请稍等一分钟。",
  toolsT:"工具", toolsLead:"依据 ДВФУ 官方文件规定计算。您输入的数据只保存在浏览器中。",
  dl:{T:"期限计算器", lead:"输入抵达日期，查看需要做什么、何时完成。", arr:"入境俄罗斯日期", visa:"签证有效期至（可选）", med:"体检日期（可选）",
    reg:"到签证与登记办公室 (E744) 登记", regN:"入境后 3 天内（ДВФУ 手册）；最好抵达当天或次日办理", notify:"通知国际学生办公室 (E745)", notifyN:"抵达后 3 天内",
    med30:"体检", med30N:"自入境之日起 30 个日历日（第 162-ФЗ 号法律，自 2026 年 9 月 1 日起）。证明有效期 1 年", fp30:"指纹登记与拍照", fp30N:"自入境之日起 90 个日历日（新法律）。须取得体检证明之后才能办理，请先做体检",
    visa2:"提交签证延期材料", visa2N:"签证到期前 2 个月", medv:"体检证明有效至", medvN:"12 个月；证明到期后 30 天内须再次体检",
    day:"第 {n} 天 / 30", late:"已逾期 {n} 天", done:"已完成", doneTag:"✓ 已完成", today:"今天", left:"还剩 {n} 天", empty:"选择入境日期后，这里会显示您的时间表。", ask:"向助手询问期限", note:"依据文件规定的参考值，准确日期请向办公室确认。", expires:"签证至"},
  co:{T:"费用估算", lead:"根据学校资料列出的必要费用，请勾选适用项。", appl:"申请费（合同制录取后一次性）", equiv:"外国学历文件等效证明",
    dorm:"宿舍，每月（“学生”价格，自 2026 年 9 月 1 日起）", roomL:"楼栋与房型", discL:"优惠", discNone:"无优惠", disc50:"减免 50%", discFree:"免费（免交住宿费）", perBed:"每床位", perRoom:"每间", discNA:"该房型不适用优惠（仅限 6–11 号楼和 Maly Ayax，且不含空调房）。", dormNA:"宿舍价格暂时无法获取，请询问助手。", months:"个月", ins:"医疗保险 (ДМС)，每年（现金，E745 办公室）", years:"年", dact:"指纹登记（首次抵达后一次）", med:"体检（仅限现金）",
    visaI:"通过学校办理签证：办理或延期", times:"次", exitV:"过境（离境）签证（居留期被缩短时）", tuition:"年学费（以您的合同为准）", total:"合计", note:"金额为初步数据，可能变动，不含交通和个人开支。", ask:"向助手询问费用"},
  ck:{T:"学生清单", lead:"来自官方规定的步骤，勾选状态保存在浏览器中。", g:["抵达前","最初三天","30 天内","学习期间"], progress:"已完成 {a} / {b}", reset:"重置",
    a1:"最迟在抵达前 7 天，把含姓名、抵达日期和时间的机票发送到 interadvising@dvfu.ru", a2:"准备护照及其公证翻译，以及带公证翻译的学历文件", a3:"携带 10,000–15,000 卢布现金或银行卡，用于路费、第一个月和保险",
    b1:"向国际学生办公室 (E745) 报告抵达", b2:"入境后 3 天内到签证与登记办公室 (E744) 办理登记", b3:"签署个人账户“入住”栏目中的全部文件，才能看到宿舍楼号", b4:"激活统一学生账号和学校邮箱，并每天查看",
    c1:"自入境之日起 30 天内完成体检（新法律，2026 年 9 月 1 日起）", c2:"取得体检证明后录指纹并拍照（国家指纹登记，90 天内）", c3:"办理自愿医疗保险 (ДМС)",
    d1:"按时上课：缺课超过 30% 将被开除且不退学费", d2:"随身携带护照、签证、移民卡和登记通知", d3:"任何出行前 3 个工作日提交书面申请，返回后重新登记", d4:"签证到期前 2 个月提交延期材料"},
  dir:{T:"联系与地址", lead:"校内办公室，以及您需要前往的市内地点。", offices:"学校办公室", places:"符拉迪沃斯托克的地点", room:"房间", phone:"电话", mail:"邮箱", hours:"办公时间", lunch:"午休", days:"周一至周五", ext:"分机", copy:"复制", copyAddr:"复制地址（给出租车司机）", ymap:"Yandex 地图", gmap:"Google 地图", official:"官方页面", site:"网站"},
  foot:"助手基于 ДВФУ 文件，不能替代办公室的咨询。",
  topics:[["id","签证与延期","材料、期限、缴费","如何办理签证延期？需要哪些材料，什么时候提交？"],["plane","抵达后的头几天","通知与登记","抵达后的头几天需要做什么？"],["pulse","体检与指纹登记","地点、费用、期限","在哪里体检和录指纹（国家指纹登记），费用是多少，期限是多久？"],["shield","学习居留许可","РВПО：材料与时间","如何办理学习目的的临时居留许可 (РВПО)？"],["wallet","费用与缴费","必要支出","学习期间有哪些必要费用，学费怎么缴？"],["home","宿舍","条件与入住","宿舍是怎样的？如何查询我的宿舍楼号？"],["alert","证件丢失","护照、签证、移民卡","如果丢了护照或移民卡怎么办？"],["phone","办公室联系方式","房间、电话、时间","如何联系国际学生办公室和签证与登记办公室？他们什么时候办公？"]]
},
ar: {
  skip:"انتقل إلى المحتوى", brand:"دليل ДВФУ", brandsub:"مساعد الطلاب الدوليين",
  tabs:["المساعد","الأدوات","الدليل والعناوين"],
  h1:"الدراسة والحياة في جامعة ДВФУ: إجابات من الوثائق الرسمية",
  lead:"اسأل عن التأشيرة أو التسجيل أو الفحص الطبي أو السكن أو التكاليف. تستند الإجابات إلى وثائق الجامعة الرسمية وتوضح الخطوات العملية.",
  chatTitle:"مساعد للطلاب الأجانب", chatSub:"يجيب من وثائق الجامعة فقط",
  advOn:"مستشار متصل", advOff:"البوت يجيب الآن", human:"التواصل مع مستشار", queue:"خذ رقم الدور", myt:"رقمي",
  ph:"اكتب سؤالك بأي لغة", secShort:"ث", note:"قد يخطئ المساعد. تأكد من المواعيد المهمة لدى المكتب.",
  greet:"مرحباً! أنا مساعد للطلاب الأجانب في ДВФУ. أجيب استناداً إلى وثائق الجامعة الرسمية وبخطوات واضحة. بماذا أساعدك؟",
  topicsT:"مواضيع شائعة", profT:"وضعك", profHint:"يساعد المساعد على إعطاء إجابات أدق.",
  stageL:"أين أنت الآن؟", stageO:["لم أصل بعد","وصلت حديثاً","أدرس حالياً"],
  basisL:"نوع الدراسة", basisO:["على نفقتي (عقد)","منحة / حصة حكومية"], none:"غير محدد",
  copy:"نسخ", copied:"تم النسخ", good:"الإجابة مفيدة", bad:"الإجابة غير مفيدة", thanks:"شكراً لتقييمك! يمكنك متابعة طرح الأسئلة في هذه المحادثة.",
  newc:"محادثة جديدة", newq:"بدء محادثة جديدة؟ سيتم مسح المحادثة الحالية.", exp:"حفظ المحادثة", mic:"إدخال صوتي", send:"إرسال", theme:"تبديل المظهر",
  srcT:"المصادر", open_deadline:"افتح حاسبة المواعيد", open_costs:"افتح حاسبة التكاليف",
  s1:"أفهم سؤالك…", s2:"أبحث في الوثائق الرسمية…", s3:"أكتب الإجابة…", s4:"يستغرق الأمر وقتاً أطول قليلاً من المعتاد، يرجى الانتظار…", busyph:"البوت يعمل على الإجابة…",
  wait:"تم إرسال الطلب. بانتظار رد المستشار…", closed:"انتهت هذه المحادثة. ابدأ محادثة جديدة للمتابعة.", hum:"أنت تتحدث مع مستشار", staff:"مستشار",
  err:"تعذّر الحصول على إجابة. تحقق من الاتصال وحاول مرة أخرى.", retry:"إعادة المحاولة", slow:"طلبات كثيرة. انتظر دقيقة من فضلك.",
  toolsT:"الأدوات", toolsLead:"حسابات مبنية على قواعد وثائق ДВФУ الرسمية. ما تدخله يبقى في متصفحك فقط.",
  dl:{T:"حاسبة المواعيد", lead:"أدخل تاريخ وصولك لتعرف ما المطلوب ومتى.", arr:"تاريخ دخول روسيا", visa:"التأشيرة سارية حتى (اختياري)", med:"تاريخ الفحص الطبي (اختياري)",
    reg:"التسجيل في مكتب التأشيرات والتسجيل (E744)", regN:"خلال 3 أيام من الدخول (كتيّب الجامعة)؛ والأفضل يوم الوصول أو اليوم التالي", notify:"إبلاغ مكتب الطلاب الدوليين (E745)", notifyN:"خلال 3 أيام من الوصول",
    med30:"الفحص الطبي", med30N:"30 يوماً تقويمياً من تاريخ الدخول (القانون الاتحادي 162-ФЗ، منذ 1 سبتمبر 2026). الشهادة صالحة سنة واحدة", fp30:"أخذ البصمات والصورة", fp30N:"90 يوماً تقويمياً من تاريخ الدخول (القانون الجديد). بعد الحصول على شهادة الفحص الطبي فقط، لذا ابدأ بالفحص الطبي",
    visa2:"تقديم أوراق تمديد التأشيرة", visa2N:"قبل انتهاء التأشيرة بشهرين", medv:"شهادة الفحص الطبي سارية حتى", medvN:"12 شهراً؛ أعد الفحص خلال 30 يوماً بعد انتهاء الشهادة",
    day:"اليوم {n} من 30", late:"متأخر {n} يوماً", done:"تم بالفعل", doneTag:"✓ تم", today:"اليوم", left:"متبقٍ {n} يوماً", empty:"اختر تاريخ الدخول لتظهر جدولتك هنا.", ask:"اسأل المساعد عن المواعيد", note:"تقدير مبني على قواعد الوثائق. تأكد من التواريخ الدقيقة لدى المكتب.", expires:"التأشيرة حتى"},
  co:{T:"حاسبة التكاليف", lead:"الرسوم الإلزامية حسب معلومات الجامعة. حدّد ما ينطبق عليك.", appl:"رسوم التقديم (مرة واحدة بعد القبول على العقد)", equiv:"شهادة معادلة الوثيقة التعليمية الأجنبية",
    dorm:"السكن الجامعي، شهرياً (تعرفة «الطالب» منذ 1 سبتمبر 2026)", roomL:"المبنى ونوع الغرفة", discL:"التخفيض", discNone:"بدون تخفيض", disc50:"تخفيض 50%", discFree:"مجاني (إعفاء من الدفع)", perBed:"للسرير", perRoom:"للغرفة", discNA:"لا تسري التخفيضات على هذه الغرفة (فقط المباني 6–11 ومجمع «مالي أياكس» وبدون مكيّف).", dormNA:"أسعار السكن غير متاحة مؤقتاً. اسأل المساعد.", months:"شهر", ins:"التأمين الصحي (ДМС)، سنوياً (نقداً، مكتب E745)", years:"سنة", dact:"أخذ البصمات (مرة واحدة بعد أول وصول)", med:"الفحص الطبي (نقداً فقط)",
    visaI:"التأشيرة عبر الجامعة: إصدار أو تمديد", times:"مرة", exitV:"تأشيرة العبور (الخروج) عند تقصير مدة الإقامة", tuition:"الرسوم الدراسية السنوية (من عقدك)", total:"المجموع", note:"المبالغ أولية وقابلة للتغيير. لا تشمل المواصلات والنفقات الشخصية.", ask:"اسأل المساعد عن التكاليف"},
  ck:{T:"قائمة مهام الطالب", lead:"خطوات من القواعد الرسمية. تُحفظ علاماتك في المتصفح.", g:["قبل الوصول","الأيام الثلاثة الأولى","خلال 30 يوماً","أثناء الدراسة"], progress:"أُنجز {a} من {b}", reset:"إعادة ضبط",
    a1:"أرسل التذكرة (الاسم الكامل وتاريخ ووقت الوصول) إلى interadvising@dvfu.ru قبل الوصول بـ 7 أيام على الأقل", a2:"جهّز جواز السفر وترجمته الموثقة، ووثائق الدراسة مع ترجمة موثقة", a3:"خذ 10,000 إلى 15,000 روبل نقداً أو على بطاقة للسفر والشهر الأول والتأمين",
    b1:"أبلغ مكتب الطلاب الدوليين (E745) بوصولك", b2:"سجّل في مكتب التأشيرات والتسجيل (E744) خلال 3 أيام من الدخول", b3:"وقّع جميع الوثائق في الحساب الشخصي (قسم «التسكين») ليظهر لك رقم مبنى السكن", b4:"فعّل الحساب الطلابي الموحد والبريد الجامعي وراجعه يومياً",
    c1:"أجرِ الفحص الطبي خلال 30 يوماً من الدخول (القانون الجديد، منذ 1 سبتمبر 2026)", c2:"خذ البصمات والصورة (التسجيل البصمي الحكومي الإلزامي) بعد الحصول على شهادة الفحص (خلال 90 يوماً)", c3:"اشترك في التأمين الصحي الاختياري (ДМС)",
    d1:"احضر المحاضرات: الغياب أكثر من 30% يؤدي إلى الفصل دون استرداد الرسوم", d2:"احمل دائماً جواز السفر والتأشيرة وبطاقة الهجرة وإشعار التسجيل", d3:"قدّم طلباً كتابياً قبل أي سفر بـ 3 أيام عمل وسجّل من جديد بعد العودة", d4:"قدّم أوراق تمديد التأشيرة قبل انتهائها بشهرين"},
  dir:{T:"الدليل والعناوين", lead:"مكاتب الحرم الجامعي وأماكن في المدينة ستحتاج إلى زيارتها.", offices:"مكاتب الجامعة", places:"أماكن في فلاديفوستوك", room:"المكتب", phone:"الهاتف", mail:"البريد", hours:"الدوام", lunch:"استراحة", days:"الاثنين–الجمعة", ext:"داخلي", copy:"نسخ", copyAddr:"نسخ العنوان (لسائق التاكسي)", ymap:"خرائط ياندكس", gmap:"خرائط Google", official:"صفحات رسمية", site:"الموقع"},
  foot:"المساعد مبني على وثائق ДВФУ ولا يغني عن استشارة المكتب.",
  topics:[["id","التأشيرة وتمديدها","الوثائق والمواعيد والرسوم","كيف أمدّد التأشيرة؟ ما الوثائق المطلوبة ومتى أقدّمها؟"],["plane","الأيام الأولى بعد الوصول","الإبلاغ والتسجيل","ماذا يجب أن أفعل في الأيام الأولى بعد وصولي؟"],["pulse","الفحص الطبي والتسجيل البصمي","أين وكم ومتى","أين أُجري الفحص الطبي وأخذ البصمات (التسجيل البصمي الحكومي الإلزامي)، وكم تكلفته، وما المهلة؟"],["shield","الإقامة المؤقتة للدراسة","РВПО: الوثائق والمدة","كيف أحصل على تصريح الإقامة المؤقتة للدراسة (РВПО)؟"],["wallet","التكاليف والدفع","المدفوعات الإلزامية","ما النفقات الإلزامية أثناء الدراسة وكيف أدفع الرسوم الدراسية؟"],["home","السكن الجامعي","الشروط والتسكين","كيف يعمل السكن الجامعي وكيف أعرف رقم مبنائي؟"],["alert","فقدان الوثائق","الجواز والتأشيرة وبطاقة الهجرة","ماذا أفعل إذا فقدت جواز سفري أو بطاقة الهجرة؟"],["phone","بيانات الاتصال بالمكاتب","المكاتب والهواتف والدوام","كيف أتواصل مع مكتب الطلاب الدوليين ومكتب التأشيرات والتسجيل ومتى يعملان؟"]]
}};

Object.assign(I, {
es: {
  languageLabel:"Idioma", sectionsLabel:"Secciones", availabilityHours:"Horario", skip:"Saltar al contenido", brand:"Guía FEFU", brandsub:"Asistente para estudiantes internacionales",
  tabs:["Asistente","Herramientas","Contactos y direcciones"],
  h1:"Estudiar y vivir en la FEFU: respuestas basadas en documentos oficiales",
  lead:"Pregunta sobre visados, registro, reconocimiento médico, residencia o gastos. Las respuestas se basan en documentos oficiales de la universidad e incluyen pasos prácticos.",
  chatTitle:"Asistente para estudiantes internacionales", chatSub:"Responde únicamente según documentos de la universidad",
  advOn:"Asesor disponible", advOff:"El bot está respondiendo", human:"Contactar con un asesor", queue:"Tomar número de turno", myt:"Mi turno",
  ph:"Escribe tu pregunta en cualquier idioma", secShort:"s", note:"El asistente puede equivocarse. Confirma los plazos importantes con la oficina.",
  greet:"¡Hola! Soy el asistente de la FEFU para estudiantes internacionales. Respondo basándome en documentos oficiales de la universidad y con pasos claros. ¿Qué te gustaría saber?",
  topicsT:"Temas frecuentes", profT:"Tu situación", profHint:"Ayuda a ofrecer respuestas más precisas.",
  stageL:"¿En qué etapa estás?", stageO:["Aún no he llegado","Acabo de llegar","Ya estoy estudiando"],
  basisL:"Tipo de financiación", basisO:["De pago (por contrato)","Financiación pública / cupo"], none:"Sin seleccionar",
  copy:"Copiar", copied:"Copiado", good:"Respuesta útil", bad:"Respuesta no útil", thanks:"¡Gracias por tu valoración! Puedes seguir haciendo preguntas en este chat.",
  newc:"Nuevo chat", newq:"¿Iniciar un chat nuevo? Se borrará la conversación actual.", exp:"Guardar conversación", mic:"Entrada de voz", send:"Enviar", theme:"Cambiar tema",
  srcT:"Fuentes", open_deadline:"Abrir calculadora de plazos", open_costs:"Abrir estimación de gastos",
  s1:"Analizando tu pregunta…", s2:"Buscando en documentos oficiales…", s3:"Preparando la respuesta…", s4:"Está tardando un poco más de lo normal, espera un momento…", busyph:"Preparando tu respuesta…",
  wait:"Solicitud enviada. Esperando la respuesta de un asesor…", closed:"Esta conversación ha terminado. Inicia un chat nuevo para continuar.", hum:"Estás hablando con un asesor", staff:"Asesor",
  err:"No se pudo obtener una respuesta. Comprueba la conexión e inténtalo de nuevo.", retry:"Reintentar", slow:"Hay demasiadas solicitudes. Espera un minuto.",
  toolsT:"Herramientas", toolsLead:"Cálculos basados en las normas de los documentos oficiales de la FEFU. Los datos que introduzcas se guardan solo en tu navegador.",
  dl:{T:"Calculadora de plazos", lead:"Indica tu fecha de llegada para ver qué tienes que hacer y cuándo.", arr:"Fecha de entrada en Rusia", visa:"Visado válido hasta (opcional)", med:"Fecha del reconocimiento médico (opcional)",
    reg:"Registrarse en la Oficina de Visados y Registro (E744)", regN:"En los 3 días siguientes a la entrada (folleto de la FEFU); se recomienda hacerlo el día de llegada o al día siguiente", notify:"Avisar a la Oficina de Estudiantes Internacionales (E745)", notifyN:"En los 3 días siguientes a la llegada",
    med30:"Reconocimiento médico", med30N:"Dentro de los 30 días naturales desde la entrada (Ley federal n.º 162-FZ, vigente desde el 1 de septiembre de 2026). El certificado tiene una validez de 1 año", fp30:"Toma de huellas y fotografía", fp30N:"Dentro de los 90 días naturales desde la entrada (nueva ley). Solo después de obtener el certificado médico; haz primero el reconocimiento médico",
    visa2:"Presentar la documentación para prorrogar el visado", visa2N:"2 meses antes de que venza el visado", medv:"Certificado médico válido hasta", medvN:"12 meses; hay que repetir el reconocimiento dentro de los 30 días posteriores al vencimiento del certificado",
    day:"Día {n} de 30", late:"retrasado {n} días", done:"Ya realizado", doneTag:"✓ realizado", today:"hoy", left:"quedan {n} días", empty:"Selecciona la fecha de entrada para ver aquí tu calendario.", ask:"Preguntar al asistente sobre plazos", note:"Orientación basada en las normas de los documentos. Confirma las fechas exactas con la oficina.", expires:"visado hasta"},
  co:{T:"Estimación de gastos", lead:"Pagos obligatorios según la información de la universidad. Marca los que correspondan a tu caso.", appl:"Tasa de solicitud (una vez, tras la admisión por contrato)", equiv:"Certificado de equivalencia de un título extranjero",
    dorm:"Residencia universitaria, al mes (tarifa «Estudiante» desde el 1/9/2026)", roomL:"Edificio y tipo de habitación", discL:"Descuento", discNone:"Sin descuento", disc50:"Descuento del 50 %", discFree:"Gratis (exención del pago)", perBed:"por cama", perRoom:"por habitación", discNA:"El descuento no se aplica a esta habitación (solo edificios 6–11 y Maly Ayax, sin aire acondicionado).", dormNA:"Los precios de la residencia no están disponibles temporalmente. Pregunta al asistente.", months:"meses", ins:"Seguro médico voluntario (ДМС), al año (en efectivo, oficina E745)", years:"años", dact:"Toma de huellas (una vez, tras la primera llegada)", med:"Reconocimiento médico (solo en efectivo)",
    visaI:"Visado tramitado por la universidad: expedición o prórroga", times:"veces", exitV:"Visado de tránsito (salida), si se acorta el periodo de estancia", tuition:"Matrícula anual (según tu contrato)", total:"Total", note:"Importes orientativos sujetos a cambios. No incluyen transporte ni gastos personales.", ask:"Preguntar al asistente sobre gastos"},
  ck:{T:"Lista de verificación del estudiante", lead:"Pasos establecidos en las normas oficiales. Las casillas se guardan en el navegador.", g:["Antes de llegar","Los tres primeros días","En un plazo de 30 días","Durante los estudios"], progress:"Completados {a} de {b}", reset:"Restablecer",
    a1:"Envía el billete con tu nombre completo y la fecha y hora de llegada a interadvising@dvfu.ru al menos 7 días antes de llegar", a2:"Prepara el pasaporte y su traducción notarial, y los documentos académicos con traducción notarial", a3:"Lleva entre 10.000 y 15.000 rublos en efectivo o en una tarjeta para el viaje, el primer mes y el seguro",
    b1:"Comunica tu llegada a la Oficina de Estudiantes Internacionales (E745)", b2:"Regístrate en la Oficina de Visados y Registro (E744) dentro de los 3 días siguientes a la entrada", b3:"Firma todos los documentos en tu cuenta personal (sección «Alojamiento») para consultar el número de edificio de la residencia", b4:"Activa la cuenta unificada de estudiante y el correo de la universidad, y revísalo a diario",
    c1:"Hazte el reconocimiento médico dentro de los 30 días siguientes a la entrada (nueva ley, desde el 1 de septiembre de 2026)", c2:"Registra tus huellas y hazte una foto (registro dactiloscópico estatal obligatorio) después de recibir el certificado médico (en un plazo de 90 días)", c3:"Contrata un seguro médico voluntario (ДМС)",
    d1:"Asiste a clase: faltar a más del 30 % puede causar la expulsión sin reembolso de la matrícula", d2:"Lleva siempre contigo el pasaporte, el visado, la tarjeta de inmigración y el justificante de registro", d3:"Presenta una solicitud por escrito 3 días laborables antes de cualquier viaje y vuelve a registrarte al regresar", d4:"Presenta la documentación para prorrogar el visado 2 meses antes de su vencimiento"},
  dir:{T:"Contactos y direcciones", lead:"Oficinas del campus y lugares de la ciudad que tendrás que visitar.", offices:"Oficinas de la universidad", places:"Lugares de Vladivostok", room:"Despacho", phone:"Teléfono", mail:"Correo electrónico", hours:"Horario", lunch:"pausa para comer", days:"Lun–Vie", ext:"ext.", copy:"Copiar", copyAddr:"Copiar dirección (para el taxi)", ymap:"Yandex Maps", gmap:"Google Maps", official:"Páginas oficiales", site:"Sitio web"},
  foot:"El asistente se basa en documentos de la FEFU y no sustituye la consulta con la oficina.",
  topics:[["id","Visado y prórroga","Documentos, plazos y pagos","¿Cómo puedo prorrogar el visado? ¿Qué documentos necesito y cuándo debo presentarlos?"],["plane","Primeros días tras la llegada","Aviso y registro","¿Qué tengo que hacer durante los primeros días después de llegar?"],["pulse","Reconocimiento médico y huellas","Dónde, cuánto y en qué plazo","¿Dónde puedo hacerme el reconocimiento médico y registrar las huellas (registro dactiloscópico estatal obligatorio), cuánto cuesta y cuál es el plazo?"],["shield","Permiso de residencia para estudiar","РВПО: documentos y plazos","¿Cómo puedo obtener un permiso de residencia temporal para estudiar (РВПО)?"],["wallet","Gastos y pagos","Pagos obligatorios","¿Qué gastos obligatorios hay durante los estudios y cómo se paga la matrícula?"],["home","Residencia universitaria","Condiciones y alojamiento","¿Cómo funciona la residencia y cómo puedo saber el número de mi edificio?"],["alert","Pérdida de documentos","Pasaporte, visado y tarjeta de inmigración","¿Qué hago si pierdo el pasaporte o la tarjeta de inmigración?"],["phone","Contactos de las oficinas","Despachos, teléfonos y horarios","¿Cómo puedo contactar con la Oficina de Estudiantes Internacionales y la Oficina de Visados y Registro, y cuál es su horario?"]]
},
fr: {
  languageLabel:"Langue", sectionsLabel:"Sections", availabilityHours:"Horaires", skip:"Aller au contenu", brand:"Guide FEFU", brandsub:"Assistant pour les étudiants internationaux",
  tabs:["Assistant","Outils","Contacts et adresses"],
  h1:"Étudier et vivre à la FEFU : réponses fondées sur les documents officiels",
  lead:"Posez vos questions sur le visa, l’enregistrement, l’examen médical, le logement ou les dépenses. Les réponses s’appuient sur les documents officiels de l’université et présentent les démarches à suivre.",
  chatTitle:"Assistant pour les étudiants internationaux", chatSub:"Réponses fondées uniquement sur les documents de l’université",
  advOn:"Conseiller disponible", advOff:"Le bot répond", human:"Contacter un conseiller", queue:"Prendre un ticket de file d’attente", myt:"Mon ticket",
  ph:"Posez votre question dans la langue de votre choix", secShort:"s", note:"L’assistant peut se tromper. Confirmez les échéances importantes auprès du bureau.",
  greet:"Bonjour ! Je suis l’assistant de la FEFU pour les étudiants internationaux. Je réponds à partir des documents officiels de l’université et présente les démarches étape par étape. Que souhaitez-vous savoir ?",
  topicsT:"Questions fréquentes", profT:"Votre situation", profHint:"Permet à l’assistant de fournir des réponses plus précises.",
  stageL:"Où en êtes-vous ?", stageO:["Je ne suis pas encore arrivé(e)","Je viens d’arriver","Je suis déjà étudiant(e)"],
  basisL:"Type de financement", basisO:["Payant (contrat)","Financement public / quota"], none:"Non sélectionné",
  copy:"Copier", copied:"Copié", good:"Réponse utile", bad:"Réponse inutile", thanks:"Merci pour votre avis ! Vous pouvez continuer à poser des questions dans ce chat.",
  newc:"Nouvelle conversation", newq:"Commencer une nouvelle conversation ? La conversation actuelle sera effacée.", exp:"Enregistrer la conversation", mic:"Saisie vocale", send:"Envoyer", theme:"Changer de thème",
  srcT:"Sources", open_deadline:"Ouvrir le calculateur d’échéances", open_costs:"Ouvrir l’estimation des frais",
  s1:"Analyse de votre question…", s2:"Recherche dans les documents officiels…", s3:"Préparation de la réponse…", s4:"Cela prend un peu plus de temps que d’habitude, merci de patienter…", busyph:"Préparation de la réponse…",
  wait:"Demande envoyée. En attente de la réponse d’un conseiller…", closed:"Cette conversation est terminée. Commencez une nouvelle discussion pour continuer.", hum:"Vous échangez avec un conseiller", staff:"Conseiller",
  err:"Impossible d’obtenir une réponse. Vérifiez votre connexion et réessayez.", retry:"Réessayer", slow:"Trop de demandes. Veuillez patienter une minute.",
  toolsT:"Outils", toolsLead:"Calculs fondés sur les règles des documents officiels de la FEFU. Les données saisies restent dans votre navigateur.",
  dl:{T:"Calculateur d’échéances", lead:"Indiquez votre date d’arrivée pour savoir quoi faire et à quelle date.", arr:"Date d’entrée en Russie", visa:"Visa valable jusqu’au (facultatif)", med:"Date de l’examen médical (facultatif)",
    reg:"Enregistrement au Bureau des visas et de l’enregistrement (E744)", regN:"Dans les 3 jours suivant l’entrée (brochure de la FEFU) ; il est préférable de venir le jour de l’arrivée ou le lendemain", notify:"Signaler votre arrivée au Bureau des étudiants internationaux (E745)", notifyN:"Dans les 3 jours suivant l’arrivée",
    med30:"Examen médical", med30N:"Dans les 30 jours calendaires suivant l’entrée (loi fédérale n° 162-FZ, depuis le 1er septembre 2026). Le certificat est valable 1 an", fp30:"Prise d’empreintes et photographie", fp30N:"Dans les 90 jours calendaires suivant l’entrée (nouvelle loi). Uniquement après obtention du certificat médical : faites donc d’abord l’examen médical",
    visa2:"Déposer les documents pour le renouvellement du visa", visa2N:"2 mois avant l’expiration du visa", medv:"Certificat médical valable jusqu’au", medvN:"12 mois ; le prochain examen doit être effectué dans les 30 jours suivant l’expiration du certificat",
    day:"Jour {n} sur 30", late:"retard de {n} jours", done:"Déjà effectué", doneTag:"✓ effectué", today:"aujourd’hui", left:"{n} jours restants", empty:"Choisissez votre date d’entrée pour afficher votre calendrier ici.", ask:"Demander à l’assistant les échéances", note:"Repères fondés sur les règles des documents. Confirmez les dates exactes auprès du bureau.", expires:"visa jusqu’au"},
  co:{T:"Estimation des frais", lead:"Paiements obligatoires selon les informations de l’université. Cochez les éléments qui vous concernent.", appl:"Frais de dossier (une seule fois, après admission sous contrat)", equiv:"Attestation d’équivalence d’un diplôme étranger",
    dorm:"Résidence universitaire, par mois (tarif « Étudiant » à partir du 01/09/2026)", roomL:"Bâtiment et type de chambre", discL:"Réduction", discNone:"Aucune réduction", disc50:"Réduction de 50 %", discFree:"Gratuit (exonération de paiement)", perBed:"par lit", perRoom:"par chambre", discNA:"La réduction ne s’applique pas à cette chambre (bâtiments 6 à 11 et Maly Ayax uniquement, sans climatisation).", dormNA:"Les tarifs de la résidence sont temporairement indisponibles. Demandez à l’assistant.", months:"mois", ins:"Assurance médicale volontaire (ДМС), par an (espèces, bureau E745)", years:"ans", dact:"Prise d’empreintes (une fois, après la première arrivée)", med:"Examen médical (espèces uniquement)",
    visaI:"Visa par l’intermédiaire de l’université : délivrance ou renouvellement", times:"fois", exitV:"Visa de transit (de sortie), si la durée du séjour est réduite", tuition:"Frais de scolarité annuels (selon votre contrat)", total:"Total", note:"Montants indicatifs susceptibles d’être modifiés. Transport et dépenses personnelles non compris.", ask:"Demander à l’assistant les frais"},
  ck:{T:"Liste de contrôle de l’étudiant", lead:"Étapes prévues par les règles officielles. Vos coches sont enregistrées dans le navigateur.", g:["Avant l’arrivée","Les trois premiers jours","Dans les 30 jours","Pendant les études"], progress:"{a} sur {b} effectués", reset:"Réinitialiser",
    a1:"Envoyez votre billet avec nom complet, date et heure d’arrivée à interadvising@dvfu.ru au moins 7 jours avant votre arrivée", a2:"Préparez votre passeport et sa traduction certifiée, ainsi que vos diplômes avec traduction certifiée", a3:"Prévoyez 10 000 à 15 000 roubles en espèces ou sur une carte pour le trajet, le premier mois et l’assurance",
    b1:"Signalez votre arrivée au Bureau des étudiants internationaux (E745)", b2:"Faites-vous enregistrer au Bureau des visas et de l’enregistrement (E744) dans les 3 jours suivant l’entrée", b3:"Signez tous les documents dans votre espace personnel (rubrique « Installation ») pour connaître le numéro de votre bâtiment de résidence", b4:"Activez votre compte étudiant unifié et votre adresse e-mail universitaire, et consultez-la chaque jour",
    c1:"Passez l’examen médical dans les 30 jours suivant l’entrée (nouvelle loi, depuis le 1er septembre 2026)", c2:"Faites enregistrer vos empreintes et prenez une photo (enregistrement biométrique obligatoire) après réception du certificat médical (dans les 90 jours)", c3:"Souscrivez une assurance médicale volontaire (ДМС)",
    d1:"Assistez aux cours : plus de 30 % d’absences peut entraîner une exclusion sans remboursement des frais", d2:"Gardez toujours sur vous votre passeport, visa, carte de migration et avis d’enregistrement", d3:"Déposez une demande écrite 3 jours ouvrables avant tout déplacement et faites-vous enregistrer à nouveau à votre retour", d4:"Déposez les documents de renouvellement du visa 2 mois avant son expiration"},
  dir:{T:"Contacts et adresses", lead:"Bureaux du campus et lieux de la ville où vous devrez vous rendre.", offices:"Bureaux de l’université", places:"Adresses à Vladivostok", room:"Bureau", phone:"Téléphone", mail:"E-mail", hours:"Horaires", lunch:"pause déjeuner", days:"Lun–Ven", ext:"poste", copy:"Copier", copyAddr:"Copier l’adresse (pour le taxi)", ymap:"Yandex Maps", gmap:"Google Maps", official:"Pages officielles", site:"Site web"},
  foot:"L’assistant s’appuie sur les documents de la FEFU et ne remplace pas les conseils du bureau.",
  topics:[["id","Visa et renouvellement","Documents, délais, paiement","Comment renouveler mon visa ? Quels documents faut-il fournir et quand ?"],["plane","Premiers jours après l’arrivée","Déclaration et enregistrement","Que dois-je faire dans les premiers jours après mon arrivée ?"],["pulse","Examen médical et empreintes","Où, combien et dans quels délais","Où passer l’examen médical et faire enregistrer mes empreintes (enregistrement biométrique obligatoire), combien cela coûte-t-il et dans quel délai ?"],["shield","Titre de séjour pour études","РВПО : documents et délais","Comment obtenir un permis de séjour temporaire pour études (РВПО) ?"],["wallet","Frais et paiements","Paiements obligatoires","Quels sont les frais obligatoires pendant mes études et comment payer les frais de scolarité ?"],["home","Résidence universitaire","Conditions et installation","Comment fonctionne la résidence et comment connaître le numéro de mon bâtiment ?"],["alert","Perte de documents","Passeport, visa, carte de migration","Que faire si je perds mon passeport ou ma carte de migration ?"],["phone","Contacts des bureaux","Bureaux, téléphones, horaires","Comment contacter le Bureau des étudiants internationaux et le Bureau des visas et de l’enregistrement, et quels sont leurs horaires ?"]]
},
ko: {
  languageLabel:"언어", sectionsLabel:"섹션", availabilityHours:"운영 시간", skip:"본문으로 건너뛰기", brand:"FEFU 안내", brandsub:"유학생 도우미",
  tabs:["도우미","도구","연락처 및 주소"],
  h1:"FEFU 생활과 학업: 공식 문서에 근거한 안내",
  lead:"비자, 등록, 건강검진, 기숙사 또는 비용에 대해 질문하세요. 답변에는 절차, 서류 목록, 출처 링크가 포함됩니다.",
  chatTitle:"국제학생 도우미", chatSub:"대학 공식 문서만을 근거로 답변합니다",
  advOn:"상담원 연결 가능", advOff:"봇이 답변 중", human:"상담원에게 문의", queue:"대기 번호 받기", myt:"내 대기 번호",
  ph:"원하는 언어로 질문하세요", secShort:"초", note:"도우미의 답변이 틀릴 수 있습니다. 중요한 기한은 담당 사무실에 확인하세요.",
  greet:"안녕하세요! 저는 FEFU 국제학생을 위한 도우미입니다. 공식 문서를 바탕으로 출처 링크와 함께 절차를 단계별로 자세히 안내합니다. 무엇을 도와드릴까요?",
  topicsT:"자주 묻는 주제", profT:"현재 상황", profHint:"더 정확한 답변을 제공하는 데 도움이 됩니다.",
  stageL:"현재 어떤 상황인가요?", stageO:["아직 도착 전입니다","막 도착했습니다","이미 재학 중입니다"],
  basisL:"학비 유형", basisO:["유료 계약 과정","국비 / 쿼터 과정"], none:"선택 안 함",
  copy:"복사", copied:"복사했습니다", good:"도움이 된 답변", bad:"도움이 되지 않은 답변", thanks:"평가해 주셔서 감사합니다! 이 채팅에서 계속 질문하실 수 있습니다.",
  newc:"새 대화", newq:"새 대화를 시작할까요? 현재 대화 내용이 삭제됩니다.", exp:"대화 저장", mic:"음성 입력", send:"보내기", theme:"테마 변경",
  srcT:"출처", open_deadline:"기한 계산기 열기", open_costs:"비용 계산 열기",
  s1:"질문을 파악하고 있습니다…", s2:"공식 문서를 검색하고 있습니다…", s3:"답변을 준비하고 있습니다…", s4:"평소보다 조금 오래 걸리고 있습니다. 잠시만 기다려 주세요…", busyph:"답변을 준비하는 중…",
  wait:"요청을 보냈습니다. 상담원 답변을 기다리는 중입니다…", closed:"이 대화는 종료되었습니다. 계속하려면 새 대화를 시작하세요.", hum:"상담원과 대화 중입니다", staff:"상담원",
  err:"답변을 가져오지 못했습니다. 연결을 확인한 후 다시 시도하세요.", retry:"다시 시도", slow:"요청이 너무 많습니다. 1분 후 다시 시도하세요.",
  toolsT:"도구", toolsLead:"FEFU 공식 문서의 규정에 따른 계산입니다. 입력한 정보는 브라우저에만 저장됩니다.",
  dl:{T:"기한 계산기", lead:"도착일을 입력하면 해야 할 일과 기한을 확인할 수 있습니다.", arr:"러시아 입국일", visa:"비자 만료일(선택 사항)", med:"건강검진일(선택 사항)",
    reg:"비자·등록 사무실(E744)에서 등록", regN:"입국 후 3일 이내(FEFU 안내 책자 기준). 도착 당일 또는 다음 날 방문하는 것이 좋습니다", notify:"유학생 지원실(E745)에 도착 사실 알리기", notifyN:"도착 후 3일 이내",
    med30:"건강검진", med30N:"입국일부터 30일 이내(연방법 제162-FZ호, 2026년 9월 1일부터 시행). 증명서 유효기간은 1년입니다", fp30:"지문 등록 및 사진 촬영", fp30N:"입국일부터 90일 이내(신법). 건강검진 증명서를 받은 후에만 가능하므로 먼저 건강검진을 받으세요",
    visa2:"비자 연장 서류 제출", visa2N:"비자 만료 2개월 전", medv:"건강검진 증명서 유효기간", medvN:"12개월입니다. 증명서 만료 후 30일 이내에 다음 검진을 받아야 합니다",
    day:"30일 중 {n}일째", late:"{n}일 지연", done:"완료", doneTag:"✓ 완료", today:"오늘", left:"{n}일 남음", empty:"입국일을 선택하면 여기에 일정이 표시됩니다.", ask:"기한에 대해 도우미에게 질문", note:"공식 문서의 규정에 따른 참고 일정입니다. 정확한 기한은 담당 사무실에 확인하세요.", expires:"비자 만료일"},
  co:{T:"비용 계산", lead:"대학 안내 기준 필수 납부 항목입니다. 해당되는 항목을 선택하세요.", appl:"지원 수수료(계약 과정 입학 후 1회)", equiv:"외국 학력 서류 동등성 증명서",
    dorm:"기숙사 월 요금(‘학생’ 요금, 2026년 9월 1일부터)", roomL:"건물 및 객실 유형", discL:"감면", discNone:"감면 없음", disc50:"50% 할인", discFree:"무료(납부 면제)", perBed:"침대당", perRoom:"객실당", discNA:"이 객실에는 감면이 적용되지 않습니다(에어컨이 없는 6~11동 및 말리 악사 건물만 해당).", dormNA:"기숙사 요금을 일시적으로 확인할 수 없습니다. 도우미에게 문의하세요.", months:"개월", ins:"의료보험(ДМС), 연간(현금 납부, E745 사무실)", years:"년", dact:"지문 등록(첫 입국 후 1회)", med:"건강검진(현금만 가능)",
    visaI:"대학을 통한 비자 발급 또는 연장", times:"회", exitV:"체류 기간 단축 시 통과(출국) 비자", tuition:"연간 등록금(계약서 기준)", total:"합계", note:"예상 금액이며 변경될 수 있습니다. 교통비와 개인 비용은 포함되지 않습니다.", ask:"비용에 대해 도우미에게 질문"},
  ck:{T:"유학생 체크리스트", lead:"공식 규정에 따른 절차입니다. 체크 상태는 브라우저에 저장됩니다.", g:["도착 전","도착 후 첫 3일","30일 이내","재학 중"], progress:"{b}개 중 {a}개 완료", reset:"초기화",
    a1:"도착 최소 7일 전까지 성명, 도착 날짜와 시간이 포함된 항공권을 interadvising@dvfu.ru로 보내세요", a2:"여권과 공증 번역본, 학력 서류와 공증 번역본을 준비하세요", a3:"교통비, 첫 달 생활비, 보험료로 10,000~15,000루블을 현금이나 카드로 준비하세요",
    b1:"유학생 지원실(E745)에 도착 사실을 알리세요", b2:"입국 후 3일 이내에 비자·등록 사무실(E744)에서 등록하세요", b3:"개인 계정의 ‘입주’ 메뉴에서 모든 서류에 서명해 기숙사 건물 번호를 확인하세요", b4:"통합 학생 계정과 대학 이메일을 활성화하고 매일 확인하세요",
    c1:"입국 후 30일 이내에 건강검진을 받으세요(신법, 2026년 9월 1일부터 시행)", c2:"건강검진 증명서를 받은 후 90일 이내에 지문 등록과 사진 촬영을 완료하세요(의무 국가 지문 등록)", c3:"임의 의료보험(ДМС)에 가입하세요",
    d1:"수업에 출석하세요. 결석률이 30%를 넘으면 등록금 환불 없이 제적될 수 있습니다", d2:"여권, 비자, 이민 카드, 등록 확인서를 항상 소지하세요", d3:"여행 3영업일 전에 서면 신청서를 제출하고 귀국 후 다시 등록하세요", d4:"비자 만료 2개월 전까지 연장 서류를 제출하세요"},
  dir:{T:"연락처 및 주소", lead:"캠퍼스 내 사무실과 방문이 필요한 블라디보스토크 시내 장소입니다.", offices:"대학 사무실", places:"블라디보스토크 주요 장소", room:"사무실", phone:"전화", mail:"이메일", hours:"운영 시간", lunch:"점심시간", days:"월–금", ext:"내선", copy:"복사", copyAddr:"주소 복사(택시 기사에게 보여주기)", ymap:"Yandex 지도", gmap:"Google 지도", official:"공식 페이지", site:"웹사이트"},
  foot:"이 도우미는 FEFU 문서를 바탕으로 하며 담당 사무실의 상담을 대체하지 않습니다.",
  topics:[["id","비자 및 연장","서류, 기한, 비용","비자를 연장하려면 어떻게 해야 하나요? 어떤 서류를 언제 제출해야 하나요?"],["plane","도착 후 첫 며칠","도착 신고 및 등록","도착 후 첫 며칠 동안 무엇을 해야 하나요?"],["pulse","건강검진 및 지문 등록","장소, 비용, 기한","건강검진과 지문 등록(의무 국가 지문 등록)은 어디서 하나요? 비용과 기한은 어떻게 되나요?"],["shield","유학 목적 거주 허가","РВПО: 서류 및 기한","유학 목적 임시 거주 허가(РВПО)를 받으려면 어떻게 해야 하나요?"],["wallet","비용 및 납부","필수 납부 항목","재학 중 필수로 드는 비용은 무엇이며 등록금은 어떻게 납부하나요?"],["home","기숙사","이용 조건 및 입주","기숙사는 어떻게 운영되며 건물 번호는 어떻게 확인하나요?"],["alert","서류 분실","여권, 비자, 이민 카드","여권이나 이민 카드를 분실하면 어떻게 해야 하나요?"],["phone","사무실 연락처","사무실, 전화, 운영 시간","유학생 지원실과 비자·등록 사무실에 어떻게 연락하며 운영 시간은 언제인가요?"]]
},
ja: {
  languageLabel:"言語", sectionsLabel:"セクション", availabilityHours:"受付時間", skip:"本文へスキップ", brand:"FEFUガイド", brandsub:"留学生向けアシスタント",
  tabs:["アシスタント","ツール","連絡先・住所"],
  h1:"FEFUでの生活と学業：公式文書に基づく案内",
  lead:"ビザ、登録、健康診断、寮、費用について質問できます。回答には手順、必要書類、情報源へのリンクが含まれます。",
  chatTitle:"留学生向けアシスタント", chatSub:"大学の公式文書のみに基づいて回答します",
  advOn:"相談員に接続できます", advOff:"ボットが回答中", human:"相談員に問い合わせる", queue:"順番待ちの番号を取る", myt:"自分の番号",
  ph:"お好きな言語で質問してください", secShort:"秒", note:"回答に誤りが含まれる場合があります。重要な期限は担当窓口に確認してください。",
  greet:"こんにちは。FEFUの留学生向けアシスタントです。公式文書をもとに、情報源へのリンクを添えて手順を詳しくご案内します。何をお知りになりたいですか？",
  topicsT:"よくある質問", profT:"現在の状況", profHint:"より正確な回答に役立ちます。",
  stageL:"現在の状況を選択してください", stageO:["まだ到着していない","到着したばかり","すでに在学中"],
  basisL:"学費区分", basisO:["有料（契約）","国費／割当枠"], none:"未選択",
  copy:"コピー", copied:"コピーしました", good:"役に立った", bad:"役に立たなかった", thanks:"評価ありがとうございます！このチャットで引き続き質問できます。",
  newc:"新しいチャット", newq:"新しいチャットを開始しますか？現在の会話は消去されます。", exp:"会話を保存", mic:"音声入力", send:"送信", theme:"テーマを切り替え",
  srcT:"情報源", open_deadline:"期限計算ツールを開く", open_costs:"費用見積もりを開く",
  s1:"質問を確認しています…", s2:"公式文書を検索しています…", s3:"回答を作成しています…", s4:"通常より少し時間がかかっています。しばらくお待ちください…", busyph:"回答を作成中…",
  wait:"リクエストを送信しました。相談員からの回答をお待ちください…", closed:"この会話は終了しました。続けるには新しいチャットを開始してください。", hum:"相談員とチャット中です", staff:"相談員",
  err:"回答を取得できませんでした。接続を確認して、もう一度お試しください。", retry:"再試行", slow:"リクエストが多すぎます。1分ほどお待ちください。",
  toolsT:"ツール", toolsLead:"FEFUの公式文書に記載された規則に基づく計算です。入力内容はブラウザー内にのみ保存されます。",
  dl:{T:"期限計算ツール", lead:"到着日を入力すると、必要な手続きと期限を確認できます。", arr:"ロシア入国日", visa:"ビザの有効期限（任意）", med:"健康診断日（任意）",
    reg:"ビザ・登録事務所（E744）で登録", regN:"入国後3日以内（FEFUの案内冊子）。到着当日または翌日の手続きがおすすめです", notify:"留学生オフィス（E745）に到着を届け出る", notifyN:"到着後3日以内",
    med30:"健康診断", med30N:"入国日から30暦日以内（連邦法第162-FZ号、2026年9月1日施行）。証明書の有効期間は1年です", fp30:"指紋登録と写真撮影", fp30N:"入国日から90暦日以内（新法）。健康診断証明書の取得後に限られるため、先に健康診断を受けてください",
    visa2:"ビザ延長書類を提出", visa2N:"ビザの有効期限が切れる2か月前", medv:"健康診断証明書の有効期限", medvN:"12か月です。証明書の期限切れ後30日以内に次の健康診断を受けてください",
    day:"30日中 {n} 日目", late:"{n} 日超過", done:"完了済み", doneTag:"✓ 完了", today:"今日", left:"残り {n} 日", empty:"入国日を選択すると、ここに予定が表示されます。", ask:"期限についてアシスタントに質問する", note:"公式文書の規則に基づく目安です。正確な日付は担当窓口に確認してください。", expires:"ビザ期限"},
  co:{T:"費用の見積もり", lead:"大学の案内に基づく必須費用です。該当する項目を選択してください。", appl:"出願料（契約による入学後に1回）", equiv:"外国の教育資格の同等性証明書",
    dorm:"学生寮（月額、2026年9月1日からの「学生」料金）", roomL:"建物・部屋タイプ", discL:"割引", discNone:"割引なし", disc50:"50％割引", discFree:"無料（支払い免除）", perBed:"ベッドあたり", perRoom:"部屋あたり", discNA:"この部屋には割引が適用されません（エアコンなしの6～11号棟と「マリー・アヤクス」のみ対象）。", dormNA:"寮の料金は一時的に利用できません。アシスタントにお尋ねください。", months:"か月", ins:"医療保険（ДМС、任意保険）、年額（現金、E745窓口）", years:"年", dact:"指紋登録（初回来訪後に1回）", med:"健康診断（現金のみ）",
    visaI:"大学でのビザ手続き：発給または延長", times:"回", exitV:"滞在期間短縮時の通過（出国）ビザ", tuition:"年間授業料（契約内容による）", total:"合計", note:"金額は概算で、変更される場合があります。交通費と個人的な支出は含まれません。", ask:"費用についてアシスタントに質問する"},
  ck:{T:"留学生チェックリスト", lead:"公式規則に基づく手順です。チェック内容はブラウザーに保存されます。", g:["到着前","到着後最初の3日間","30日以内","在学中"], progress:"{b}項目中{a}項目完了", reset:"リセット",
    a1:"到着の少なくとも7日前までに、氏名・到着日時を記載した航空券を interadvising@dvfu.ru に送ってください", a2:"パスポートと公証翻訳、学歴書類とその公証翻訳を準備してください", a3:"交通費、最初の1か月分、保険料として10,000～15,000ルーブルを現金またはカードで用意してください",
    b1:"留学生オフィス（E745）に到着を届け出てください", b2:"入国後3日以内にビザ・登録事務所（E744）で登録してください", b3:"個人アカウントの「入居」セクションですべての書類に署名し、寮の棟番号を確認してください", b4:"統合学生アカウントと大学メールを有効にし、毎日確認してください",
    c1:"入国後30日以内に健康診断を受けてください（新法、2026年9月1日施行）", c2:"健康診断証明書を受け取った後、90日以内に指紋登録と写真撮影を行ってください（国の義務的な指紋登録）", c3:"任意の医療保険（ДМС）に加入してください",
    d1:"授業に出席してください。欠席が30％を超えると、授業料の返金なしで除籍となる場合があります", d2:"パスポート、ビザ、移民カード、登録通知を常に携帯してください", d3:"旅行の3営業日前までに書面で申請し、帰国後に再登録してください", d4:"ビザの有効期限が切れる2か月前までに延長書類を提出してください"},
  dir:{T:"連絡先・住所", lead:"キャンパス内の窓口と、市内で訪問が必要な場所です。", offices:"大学の窓口", places:"ウラジオストク市内の施設", room:"部屋番号", phone:"電話", mail:"メール", hours:"受付時間", lunch:"昼休み", days:"月～金", ext:"内線", copy:"コピー", copyAddr:"住所をコピー（タクシー用）", ymap:"Yandexマップ", gmap:"Googleマップ", official:"公式ページ", site:"ウェブサイト"},
  foot:"このアシスタントはFEFUの文書に基づいており、担当窓口への相談に代わるものではありません。",
  topics:[["id","ビザと延長","書類・期限・費用","ビザを延長するにはどうすればよいですか？必要な書類と提出時期を教えてください。"],["plane","到着後最初の数日","到着届と登録","到着後、最初の数日間に何をすればよいですか？"],["pulse","健康診断と指紋登録","場所・費用・期限","健康診断と指紋登録（国の義務的な指紋登録）はどこで行えますか？費用と期限も教えてください。"],["shield","就学目的の居住許可","РВПО：書類と期限","就学目的の一時居住許可（РВПО）を取得するにはどうすればよいですか？"],["wallet","費用と支払い","必須の支払い","在学中に必要な費用は何ですか？授業料はどのように支払いますか？"],["home","学生寮","条件と入居","学生寮の仕組みと、自分の棟番号の確認方法を教えてください。"],["alert","書類の紛失","パスポート・ビザ・移民カード","パスポートや移民カードを紛失した場合はどうすればよいですか？"],["phone","窓口の連絡先","部屋・電話・受付時間","留学生オフィスとビザ・登録事務所への連絡方法と受付時間を教えてください。"]]
}
});

const OFFICES = [
 {id:"stud", room:"E745", ext:"2205", mail:"interadvising@dvfu.ru", hours:"09:00–18:00", lunch:"13:00–14:00",
  n:{ru:"Отдел по работе с иностранными студентами", en:"International Student Office", zh:"国际学生办公室", ar:"مكتب الطلاب الدوليين"},
  d:{ru:"Прибытие, общежитие, медосвидетельствование, дактилоскопия, текущие вопросы пребывания.", en:"Arrival, dormitory, medical exam, fingerprinting and day-to-day questions about your stay.", zh:"抵达、宿舍、体检、指纹登记及日常居留问题。", ar:"الوصول والسكن والفحص الطبي وأخذ البصمات وأمور الإقامة اليومية."}},
 {id:"visa", room:"E744", ext:"2208", mail:"intervisa@dvfu.ru", hours:"09:00–18:00", lunch:"13:00–14:00",
  n:{ru:"Отдел виз и регистраций", en:"Visa and Registration Office", zh:"签证与登记办公室", ar:"مكتب التأشيرات والتسجيل"},
  d:{ru:"Регистрация по приезде, продление визы, утрата паспорта или миграционной карты.", en:"Registration on arrival, visa extension, lost passport or migration card.", zh:"抵达登记、签证延期、护照或移民卡丢失。", ar:"التسجيل عند الوصول وتمديد التأشيرة وفقدان الجواز أو بطاقة الهجرة."}},
 {id:"adm", room:"A724", ext:"2209", mail:"interadmission@dvfu.ru",
  n:{ru:"Международная приёмная комиссия", en:"International Admission Office", zh:"国际招生办公室", ar:"مكتب القبول الدولي"},
  d:{ru:"Поступление, договор, зачисление, приглашение на въезд для первокурсников.", en:"Admission, contract, enrollment and the entry invitation for first-year students.", zh:"入学申请、合同、录取以及一年级新生的入境邀请函。", ar:"القبول والعقد والتسجيل ودعوة الدخول لطلاب السنة الأولى."}},
 {id:"cc", phone:"8 800 550 38 38", mail:"callcenter@dvfu.ru",
  n:{ru:"Единый контактный центр ДВФУ", en:"FEFU Unified Contact Center", zh:"ДВФУ 统一联络中心", ar:"مركز الاتصال الموحّد في الجامعة"},
  d:{ru:"Заселение, ремонт и клининг, пропускной режим, вопросы по кампусу. Пн–Пт 08:00–22:00, выходные и праздничные дни 09:00–21:00. Звонок по России бесплатный.", en:"Check-in, repairs and cleaning, security passes and other campus questions. Mon–Fri 08:00–22:00, weekends and holidays 09:00–21:00. Free calls within Russia.", zh:"入住、维修与清洁、门禁及校园相关问题。周一至周五 08:00–22:00，周末及节假日 09:00–21:00。俄罗斯境内免费通话。", ar:"السكن والإصلاحات والنظافة والدخول والأسئلة العامة عن الحرم الجامعي. الاثنين–الجمعة 08:00–22:00 والعطل 09:00–21:00. الاتصال مجاني داخل روسيا."}},
 {id:"soffice", room:"E639", phone:"+7 (423) 265-24-24", ext:"5270", mail:"documents@dvfu.ru",
  n:{ru:"Студенческий офис", en:"Student Office", zh:"学生事务办公室", ar:"مكتب شؤون الطلاب"},
  d:{ru:"Справки о статусе студента, документы об обучении, зачётные книжки, отчисление, восстановление, академический отпуск. Кабинет E639 («шайба»), вход со стороны корпуса F.", en:"Student status certificates, study documents, record books, withdrawal, reinstatement, academic leave. Office E639 (“washer”), entrance from building F side.", zh:"学生在读证明、学习文件、成绩册、退学、复学、休学。办公室 E639（“шайба”），从 F 楼一侧入口。", ar:"شهادات حالة الطالب، وثائق الدراسة، دفتر الدرجات، الفصل، الإعادة، الإجازة الأكاديمية. المكتب E639، المدخل من جهة المبنى F."}},
 {id:"med", phone:"8 (423) 223-00-00", site:"https://med.dvfu.ru",
  n:{ru:"Медицинский центр ДВФУ", en:"FEFU Medical Center", zh:"ДВФУ 医疗中心", ar:"المركز الطبي في الجامعة"},
  d:{ru:"Университетская клиника: около 200 коек, диагностика и консультации.", en:"The university hospital: about 200 beds, diagnostics and consultations.", zh:"学校附属医院：约 200 张床位，提供检查与诊疗。", ar:"مستشفى الجامعة: نحو 200 سرير مع التشخيص والاستشارات."}}
];
const MAIN_PHONE = "+7 (423) 265-24-24";
const PLACES = [
 {id:"moy", q:"проспект 100-летия Владивостока 40, Владивосток", a:"пр-т 100-летия Владивостока, 40, 4 этаж (ТЦ «Сотка»)", ph:["+7 (991) 070-37-54","+7 (423) 246-99-46"],
  n:{ru:"Клиника «Мой доктор»", en:"Moy Doktor clinic", zh:"“Мой доктор”诊所", ar:"عيادة «موي دوكتور»"},
  d:{ru:"Медосвидетельствование для иностранцев. Пн–Пт 08:00–20:00, комиссия также в субботу 9:00–14:00. Справка готова за 3 рабочих дня.", en:"Medical exam for foreigners. Mon–Fri 08:00–20:00, commission also on Saturday 9:00–14:00. The certificate is ready in 3 working days.", zh:"外国人体检。周一至周五 08:00–20:00，周六 9:00–14:00 也有体检。证明 3 个工作日内出具。", ar:"الفحص الطبي للأجانب. من الاثنين إلى الجمعة 08:00–20:00 والسبت 9:00–14:00. تصدر الشهادة خلال 3 أيام عمل."}},
 {id:"pvs", q:"улица Стрелковая 23А, Владивосток", a:"ул. Стрелковая, 23А",
  n:{ru:"Паспортно-визовый сервис МВД", en:"Passport and Visa Service (Ministry of Internal Affairs)", zh:"内务部护照签证服务处", ar:"دائرة الجوازات والتأشيرات (وزارة الداخلية)"},
  d:{ru:"Обязательная государственная дактилоскопическая регистрация и анкетирование для РВПО.", en:"Mandatory state fingerprint registration and the survey for the РВПО permit.", zh:"国家指纹登记以及 РВПО 的问卷程序。", ar:"التسجيل البصمي الحكومي والاستبيان الخاص بتصريح РВПО."}},
 {id:"uvm", q:"улица Октябрьская 25, Владивосток", a:"ул. Октябрьская, 25",
  n:{ru:"Управление по вопросам миграции УМВД по Приморскому краю", en:"Migration Department, Primorsky Krai", zh:"滨海边疆区移民管理局", ar:"إدارة الهجرة في إقليم بريمورسكي"},
  d:{ru:"Подача документов на РВПО, дактилоскопия по месту регистрации, восстановление миграционной карты.", en:"Applications for the РВПО permit, fingerprinting at your place of registration, replacing a migration card.", zh:"提交 РВПО 申请、在登记地录指纹、补办移民卡。", ar:"تقديم طلبات РВПО وأخذ البصمات في مكان التسجيل واستبدال بطاقة الهجرة."}},
 {id:"amp", q:"улица Алеутская 45А, Владивосток", a:"ул. Алеутская, 45А", ph:["8 (423) 220-52-67"],
  n:{ru:"Агентство миграционной политики Приморского края", en:"Migration Policy Agency of Primorsky Krai", zh:"滨海边疆区移民政策署", ar:"وكالة سياسة الهجرة في إقليم بريمورسكي"},
  d:{ru:"Региональное агентство по миграционным вопросам.", en:"The regional agency for migration matters.", zh:"地区移民事务机构。", ar:"الوكالة الإقليمية لشؤون الهجرة."}},
 {id:"campus", q:"Владивосток, остров Русский, бухта Аякс 10", a:"г. Владивосток, о. Русский, п. Аякс, 10",
  n:{ru:"Кампус ДВФУ", en:"FEFU campus", zh:"ДВФУ 校区", ar:"حرم الجامعة"},
  d:{ru:"Остров Русский. Корпус E: отделы E744 и E745.", en:"Russky Island. Building E houses offices E744 and E745.", zh:"俄罗斯岛。E 楼设有 E744 和 E745 办公室。", ar:"جزيرة روسكي. يضم المبنى E المكتبين E744 وE745."}}
];
const OFFICIAL = [
 ["https://www.dvfu.ru/en/admission/important-information-on-arrival-to-fefu/", {ru:"Важная информация о приезде", en:"Important information on arrival", zh:"抵达须知", ar:"معلومات مهمة عند الوصول"}],
 ["https://www.dvfu.ru/en/admission/undergraduate/visa-support/rules-of-stay-for-foreign-citizens/", {ru:"Правила пребывания иностранных граждан", en:"Rules of stay for foreign citizens", zh:"外国公民居留规定", ar:"قواعد إقامة الأجانب"}],
 ["https://telegra.ph/Extension-of-visa-validity-period-02-05", {ru:"Продление визы: порядок действий", en:"Visa extension procedure", zh:"签证延期流程", ar:"إجراءات تمديد التأشيرة"}],
 ["https://www.dvfu.ru/en/campus/accomodation/", {ru:"Проживание в общежитии", en:"Student accommodation", zh:"学生住宿", ar:"السكن الطلابي"}]
];
const DIR_LOCALES = {
  stud:{n:{es:"Oficina de Estudiantes Internacionales",fr:"Bureau des étudiants internationaux",ko:"유학생 지원실",ja:"留学生オフィス"},d:{es:"Llegada, residencia, reconocimiento médico, huellas y consultas sobre la estancia.",fr:"Arrivée, résidence, examen médical, empreintes et questions courantes sur le séjour.",ko:"입국, 기숙사, 건강검진, 지문 등록 및 체류 관련 문의.",ja:"到着、学生寮、健康診断、指紋登録、滞在に関する各種相談。"}},
  visa:{n:{es:"Oficina de Visados y Registro",fr:"Bureau des visas et de l’enregistrement",ko:"비자·등록 사무실",ja:"ビザ・登録事務所"},d:{es:"Registro al llegar, prórroga del visado y pérdida del pasaporte o de la tarjeta de inmigración.",fr:"Enregistrement à l’arrivée, renouvellement du visa, perte du passeport ou de la carte de migration.",ko:"도착 후 등록, 비자 연장, 여권 또는 이민 카드 분실 관련 업무.",ja:"到着時の登録、ビザ延長、パスポートや移民カードの紛失に関する手続き。"}},
  adm:{n:{es:"Oficina de Admisiones Internacionales",fr:"Bureau des admissions internationales",ko:"국제입학처",ja:"国際入学課"},d:{es:"Admisión, contrato, matrícula y cartas de invitación para estudiantes de primer año.",fr:"Admission, contrat, inscription et invitation à entrer en Russie pour les étudiants de première année.",ko:"입학, 계약, 등록 및 신입생 입국 초청장 관련 업무.",ja:"入学、契約、入学手続き、初年度学生の入国招待状に関する手続き。"}},
  cc:{n:{es:"Centro Unificado de Atención de la FEFU",fr:"Centre de contact unifié de la FEFU",ko:"FEFU 통합 고객센터",ja:"FEFU総合コンタクトセンター"},d:{es:"Alojamiento, reparaciones, limpieza, acceso al campus y otras consultas. Lun–vie 08:00–22:00; fines de semana y festivos 09:00–21:00. Llamada gratuita dentro de Rusia.",fr:"Installation, réparations, nettoyage, accès au campus et autres questions. Lun–ven 08:00–22:00 ; week-ends et jours fériés 09:00–21:00. Appel gratuit en Russie.",ko:"입주, 수리·청소, 출입증 및 캠퍼스 관련 문의. 월~금 08:00~22:00, 주말·공휴일 09:00~21:00. 러시아 내 통화 무료.",ja:"入居、修理・清掃、入構証、キャンパスに関するお問い合わせ。月～金8:00～22:00、土日祝9:00～21:00。ロシア国内の通話は無料。"}},
    med:{n:{es:"Centro Médico de la FEFU",fr:"Centre médical de la FEFU",ko:"FEFU 의료센터",ja:"FEFU医療センター"},d:{es:"Clínica universitaria: unas 200 camas, pruebas diagnósticas y consultas.",fr:"Hôpital universitaire : environ 200 lits, examens diagnostiques et consultations.",ko:"약 200병상 규모의 대학 병원으로 진단 검사와 진료를 제공합니다.",ja:"約200床を備え、検査・診療を行う大学附属病院です。"}},
  moy:{n:{es:"Clínica «Moy Doktor»",fr:"Clinique « Moy Doktor »",ko:"모이 독토르 클리닉",ja:"モイ・ドクトル診療所"},d:{es:"Reconocimiento médico para extranjeros. Lun–vie 08:00–20:00; comisión también los sábados de 9:00 a 14:00. Certificado listo en 3 días laborables.",fr:"Examen médical pour les étrangers. Lun–ven 08:00–20:00 ; commission également le samedi de 9 h à 14 h. Certificat délivré sous 3 jours ouvrables.",ko:"외국인 건강검진. 월~금 08:00~20:00, 토요일 검진 09:00~14:00. 증명서는 영업일 기준 3일 이내 발급됩니다.",ja:"外国人向け健康診断。月～金8:00～20:00、土曜の委員会は9:00～14:00。証明書は3営業日以内に発行されます。"}},
  pvs:{n:{es:"Servicio de Pasaportes y Visados del Ministerio del Interior",fr:"Service des passeports et visas du ministère de l’Intérieur",ko:"내무부 여권·비자 서비스",ja:"内務省パスポート・ビザサービス"},d:{es:"Registro dactiloscópico estatal obligatorio y cuestionario para el permiso РВПО.",fr:"Enregistrement biométrique obligatoire et questionnaire pour le permis РВПО.",ko:"의무 국가 지문 등록 및 РВПО 허가 신청 설문.",ja:"РВПО許可に関する質問票および義務的な国の指紋登録。"}},
  uvm:{n:{es:"Departamento de Migración de Primorie",fr:"Service des migrations du kraï du Primorié",ko:"연해주 이민국",ja:"沿海地方移民局"},d:{es:"Solicitud del permiso РВПО, toma de huellas en el lugar de registro y reposición de la tarjeta de inmigración.",fr:"Demandes de permis РВПО, prise d’empreintes au lieu d’enregistrement et remplacement de la carte de migration.",ko:"РВПО 허가 신청, 등록 주소지에서의 지문 등록, 이민 카드 재발급.",ja:"РВПО許可の申請、登録地での指紋登録、移民カードの再発行。"}},
  amp:{n:{es:"Agencia de Política Migratoria de Primorie",fr:"Agence de la politique migratoire du Primorié",ko:"연해주 이민정책청",ja:"沿海地方移民政策庁"},d:{es:"Agencia regional para asuntos migratorios.",fr:"Agence régionale chargée des questions migratoires.",ko:"지역 이민 업무 담당 기관.",ja:"移民関連業務を担当する地域機関です。"}},
  campus:{n:{es:"Campus de la FEFU",fr:"Campus de la FEFU",ko:"FEFU 캠퍼스",ja:"FEFUキャンパス"},d:{es:"Isla Russki. Los departamentos E744 y E745 están en el edificio E.",fr:"Île Russki. Les bureaux E744 et E745 se trouvent dans le bâtiment E.",ko:"루스키섬. E동에 E744 및 E745 사무실이 있습니다.",ja:"ルースキー島。E棟にE744とE745の窓口があります。"}}
};
OFFICES.concat(PLACES).forEach(x => { const z=DIR_LOCALES[x.id]; if(z){Object.assign(x.n,z.n);Object.assign(x.d,z.d)} });
const OFFICIAL_LOCALES = [
 {es:"Información importante sobre la llegada",fr:"Informations importantes sur l’arrivée",ko:"도착 관련 중요 정보",ja:"到着に関する重要情報"},
 {es:"Normas de estancia para ciudadanos extranjeros",fr:"Règles de séjour pour les ressortissants étrangers",ko:"외국인 체류 규정",ja:"外国人の滞在規則"},
 {es:"Procedimiento de prórroga del visado",fr:"Procédure de renouvellement du visa",ko:"비자 연장 절차",ja:"ビザ延長の手続き"},
 {es:"Alojamiento para estudiantes",fr:"Logement étudiant",ko:"학생 숙소",ja:"学生寮"}
];
OFFICIAL.forEach((x,i)=>Object.assign(x[1],OFFICIAL_LOCALES[i]));

const LOCALE = {ru:"ru-RU", en:"en-GB", zh:"zh-CN", ar:"ar-DZ-u-nu-latn", es:"es-ES", fr:"fr-FR", ko:"ko-KR", ja:"ja-JP"};
const VOICE = {ru:"ru-RU", en:"en-US", zh:"zh-CN", ar:"ar-DZ", es:"es-ES", fr:"fr-FR", ko:"ko-KR", ja:"ja-JP"};
const $ = s => document.querySelector(s), $$ = s => Array.prototype.slice.call(document.querySelectorAll(s));
const IC = {
 send:'<path d="m22 2-7 20-4-9-9-4Z"/><path d="M22 2 11 13"/>',
 mic:'<path d="M12 2a3 3 0 0 0-3 3v7a3 3 0 0 0 6 0V5a3 3 0 0 0-3-3Z"/><path d="M19 10v2a7 7 0 0 1-14 0v-2"/><path d="M12 19v3"/>',
 moon:'<path d="M12 3a6 6 0 0 0 9 9 9 9 0 1 1-9-9Z"/>',
 sun:'<circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.93 4.93l1.41 1.41M17.66 17.66l1.41 1.41M2 12h2M20 12h2M6.34 17.66l-1.41 1.41M19.07 4.93l-1.41 1.41"/>',
 copy:'<rect width="14" height="14" x="8" y="8" rx="2"/><path d="M4 16c-1.1 0-2-.9-2-2V4c0-1.1.9-2 2-2h10c1.1 0 2 .9 2 2"/>',
 up:'<path d="M7 10v12"/><path d="M15 5.88 14 10h5.83a2 2 0 0 1 1.92 2.56l-2.33 8A2 2 0 0 1 17.5 22H4a2 2 0 0 1-2-2v-8a2 2 0 0 1 2-2h2.76a2 2 0 0 0 1.79-1.11L12 2a3.13 3.13 0 0 1 3 3.88Z"/>',
 file:'<path d="M14.5 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V7.5L14.5 2z"/><path d="M14 2v6h6M16 13H8M16 17H8M10 9H8"/>',
 pin:'<path d="M20 10c0 6-8 12-8 12s-8-6-8-12a8 8 0 0 1 16 0Z"/><circle cx="12" cy="10" r="3"/>',
 phone:'<path d="M22 16.92v3a2 2 0 0 1-2.18 2 19.79 19.79 0 0 1-8.63-3.07 19.5 19.5 0 0 1-6-6 19.79 19.79 0 0 1-3.07-8.67A2 2 0 0 1 4.11 2h3a2 2 0 0 1 2 1.72c.13.96.36 1.9.7 2.81a2 2 0 0 1-.45 2.11L8.09 9.91a16 16 0 0 0 6 6l1.27-1.27a2 2 0 0 1 2.11-.45c.91.34 1.85.57 2.81.7A2 2 0 0 1 22 16.92z"/>',
 mail:'<rect width="20" height="16" x="2" y="4" rx="2"/><path d="m22 7-8.97 5.7a1.94 1.94 0 0 1-2.06 0L2 7"/>',
 home:'<path d="m3 9 9-7 9 7v11a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z"/><path d="M9 22V12h6v10"/>',
 id:'<rect width="18" height="20" x="3" y="2" rx="2"/><circle cx="12" cy="9" r="3"/><path d="M8 17c.7-1.8 2.2-3 4-3s3.3 1.2 4 3"/>',
 wallet:'<path d="M19 7V4a1 1 0 0 0-1-1H5a2 2 0 0 0 0 4h15a1 1 0 0 1 1 1v4h-3a2 2 0 0 0 0 4h3a1 1 0 0 0 1-1v-2a1 1 0 0 0-1-1"/><path d="M3 5v14a2 2 0 0 0 2 2h15a1 1 0 0 0 1-1v-4"/>',
 pulse:'<path d="M19 14c1.49-1.46 3-3.21 3-5.5A5.5 5.5 0 0 0 16.5 3c-1.76 0-3 .5-4.5 2-1.5-1.5-2.74-2-4.5-2A5.5 5.5 0 0 0 2 8.5c0 2.3 1.5 4.05 3 5.5l7 7Z"/><path d="M3.22 12H9.5l.5-1 2 4.5 2-7 1.5 3.5h5.27"/>',
 plane:'<path d="M17.8 19.2 16 11l3.5-3.5C21 6 21.5 4 21 3c-1-.5-3 0-4.5 1.5L13 8 4.8 6.2c-.5-.1-.9.1-1.1.5l-.3.5c-.2.5-.1 1 .3 1.3L9 12l-2 3H4l-1 1 3 2 2 3 1-1v-3l3-2 3.5 5.3c.3.4.8.5 1.3.3l.5-.2c.4-.3.6-.7.5-1.2z"/>',
 shield:'<path d="M20 13c0 5-3.5 7.5-7.66 8.95a1 1 0 0 1-.67-.01C7.5 20.5 4 18 4 13V6a1 1 0 0 1 1-1c2 0 4.5-1.2 6.24-2.72a1.17 1.17 0 0 1 1.52 0C14.51 3.81 17 5 19 5a1 1 0 0 1 1 1z"/><path d="m9 12 2 2 4-4"/>',
 alert:'<path d="m21.73 18-8-14a2 2 0 0 0-3.48 0l-8 14A2 2 0 0 0 4 21h16a2 2 0 0 0 1.73-3Z"/><path d="M12 9v4M12 17h.01"/>',
 cal:'<rect width="18" height="18" x="3" y="4" rx="2"/><path d="M16 2v4M8 2v4M3 10h18"/>',
 calc:'<rect width="16" height="20" x="4" y="2" rx="2"/><path d="M8 6h8M16 14v4M16 10h.01M12 10h.01M8 10h.01M12 14h.01M8 14h.01M12 18h.01M8 18h.01"/>',
 list:'<path d="m3 17 2 2 4-4"/><path d="m3 7 2 2 4-4"/><path d="M13 6h8M13 12h8M13 18h8"/>',
 chat:'<path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"/>',
 plus:'<path d="M12 5v14M5 12h14"/>',
 dl:'<path d="M12 3v12m0 0 4-4m-4 4-4-4"/><path d="M4 21h16"/>',
 tg:'<path d="m22 2-7 20-4-9-9-4Z"/><path d="M22 2 11 13"/>',
 ext:'<path d="M15 3h6v6M10 14 21 3M18 13v6a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V8a2 2 0 0 1 2-2h6"/>'
};
const svg = (n, c) => '<svg class="i ' + (c || "") + '" viewBox="0 0 24 24" aria-hidden="true">' + IC[n] + '</svg>';
const esc = s => String(s).replace(/[&<>"']/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));

const browserLangs = Array.isArray(navigator.languages) && navigator.languages.length ? navigator.languages : [navigator.language || ""];
const browserLang = browserLangs.map(x => String(x).toLowerCase().split(/[-_]/)[0]).find(x => I[x]);
let lang = I[localStorage.lang] ? localStorage.lang : (browserLang || "ru");
let token = localStorage.tok || "", last = 0, status = "bot", busy = false, fresh = true, fu = [], transcript = [];
const makeClientToken = () => (window.crypto && typeof window.crypto.randomUUID === "function")
  ? window.crypto.randomUUID().replace(/-/g, "")
  : "web_" + Date.now().toString(36) + Math.random().toString(36).slice(2, 18);
/* A POST and the four-second poll can observe the same answer concurrently.
   Keep poll rendering out of the active send transaction and de-duplicate by
   the database message id before touching the DOM. */
let chatPostInFlight = false, pollInFlight = false, chatGeneration = 0;
let deferredPollMessages = new Map(), seenServerMessageIds = new Set();
// Network failures that never reached the server remain visible across poll/revision
// redraws until a server reply for that exact student turn arrives.
let localClientErrors = [];
let cfg = {faq:[], available:false, tg:"FEFU_Guide_bot"};
let profile = {}; try { profile = JSON.parse(localStorage.profile || "{}") } catch (e) {}
let st = {}; try { st = JSON.parse(localStorage.st || "{}") } catch (e) {}
st.dl = st.dl || {}; st.co = st.co || {on:{}, qty:{}, tuition:""}; st.ck = st.ck || {};
const saveSt = () => { try { localStorage.st = JSON.stringify(st) } catch (e) {} };
const t = k => I[lang][k];
const log = $("#log");

/* ---------- toast & clipboard ---------- */
let toastTimer;
function toast(m) { const e = $("#toast"); e.textContent = m; e.classList.add("on"); clearTimeout(toastTimer); toastTimer = setTimeout(() => e.classList.remove("on"), 1800) }
function copyText(s) {
  const done = () => toast(t("copied"));
  if (navigator.clipboard && window.isSecureContext) { navigator.clipboard.writeText(s).then(done, done); return }
  const a = document.createElement("textarea"); a.value = s; a.style.position = "fixed"; a.style.opacity = "0"; document.body.appendChild(a); a.select();
  try { document.execCommand("copy") } catch (e) {} a.remove(); done();
}

/* ---------- markdown ---------- */
const BR_RE = /\s*<\s*\/?\s*br\s*\/?\s*>\s*/gi;
function inl(s) {
  const keep = [], hold = h => "\x00" + (keep.push(h) - 1) + "\x00";
  s = s.replace(/`([^`\n]+)`/g, (_, c) => hold("<code>" + esc(c) + "</code>"));
  s = s.replace(/\[([^\]\n]+)\]\((https?:\/\/[^\s)]+)\)/g, (_, t, u) => hold('<a href="' + esc(u) + '" target="_blank" rel="noopener">' + esc(t.replace(/\*\*|__/g, "")) + "</a>"));
  s = esc(s)
    .replace(/\*\*(\S(?:.*?\S)?)\*\*/g, "<b>$1</b>")
    .replace(/(^|[^\w*])\*([^\s*](?:[^*\n]*?[^\s*])?)\*(?![\w*])/g, "$1<i>$2</i>")
    .replace(/\*\*/g, "")
    .replace(/(https?:\/\/[^\s<\x00]+[^\s<.,;:!?)\x00])/g, '<a href="$1" target="_blank" rel="noopener">$1</a>')
    .replace(/\[(\d+)\]/g, '<sup class="cite">$1</sup>');
  return s.replace(/\x00(\d+)\x00/g, (_, i) => keep[+i]);
}
const inline = s => String(s).split(BR_RE).map(inl).join("<br>");   // <br> from the model = a real line break
const plain = s => String(s).replace(BR_RE, "\n").replace(/\*\*|__/g, "").replace(/^\s*#{1,6}\s*/gm, "").replace(/\[\d+\]/g, "");
const NEXT = /^\*\*\s*(next step|следующий шаг|下一步|الخطوة التالية)/i;
const SEP_RE = /^\s*\|?\s*:?-{2,}:?\s*(\|\s*:?-{2,}:?\s*)*\|?\s*$/;
const cells = l => { l = l.trim(); if (l[0] === "|") l = l.slice(1); if (l.slice(-1) === "|") l = l.slice(0, -1); return l.split("|").map(c => c.trim()) };
function mdTable(head, body) {
  return '<div class="tw"><table><thead><tr>' + head.map(c => "<th>" + inline(c) + "</th>").join("") + "</tr></thead><tbody>" +
    body.map(r => "<tr>" + head.map((_, i) => "<td>" + inline(r[i] || "") + "</td>").join("") + "</tr>").join("") + "</tbody></table></div>";
}
function md(src) {
  let out = "", para = []; const stack = [];
  const flush = () => { if (para.length) { const raw = para.join(" "); out += '<p' + (NEXT.test(raw) ? ' class="next"' : '') + '>' + para.map(inline).join("<br>") + '</p>'; para = [] } };
  const closeAll = () => { while (stack.length) out += "</li></" + stack.pop().t + ">" };
  const item = (t, ind, html, start) => {            // nested lists by indentation
    flush();
    while (stack.length && stack[stack.length - 1].ind > ind) out += "</li></" + stack.pop().t + ">";
    let top = stack[stack.length - 1];
    if (top && top.ind === ind && top.t !== t) { out += "</li></" + stack.pop().t + ">"; top = stack[stack.length - 1] }
    if (top && top.ind === ind) out += "</li>";
    else { out += t === "ol" ? '<ol start="' + start + '">' : "<ul>"; stack.push({t: t, ind: ind}) }
    out += "<li>" + html;
  };
  const L = String(src).replace(/\r/g, "").replace(/\t/g, "    ").split("\n");
  for (let i = 0; i < L.length; i++) {
    const raw = L[i]; let m;
    if (raw.indexOf("|") >= 0 && i + 1 < L.length && L[i + 1].indexOf("|") >= 0 && SEP_RE.test(L[i + 1])) {
      flush(); closeAll();
      const head = cells(raw), body = []; i += 2;
      while (i < L.length && L[i].indexOf("|") >= 0 && L[i].trim()) body.push(cells(L[i++]));
      i--; out += mdTable(head, body); continue;
    }
    const ind = raw.match(/^ */)[0].length, l = raw.trim();
    if (!l) { flush(); continue }
    if (/^([-*_])\1{2,}$/.test(l)) { flush(); closeAll(); continue }
    if ((m = l.match(/^#{1,6}\s+(.*)$/))) { flush(); closeAll(); out += "<h4>" + inline(m[1].replace(/\s*#+$/, "")) + "</h4>"; continue }
    if ((m = l.match(/^[-*\u2022]\s+(.*)$/))) { item("ul", ind, inline(m[1])); continue }
    if ((m = l.match(/^(\d+)[.)]\s+(.*)$/))) { item("ol", ind, inline(m[2]), m[1]); continue }
    if (stack.length && ind > 0) { out += "<br>" + inline(l); continue }     // continuation line of a list item
    closeAll(); para.push(l);
  }
  flush(); closeAll(); return out;
}

/* ---------- chat ---------- */
function srcHtml(x) {
  const lbl = svg("file") + esc("[" + x.n + "] " + x.name);
  return x.url ? '<a class="src" href="' + esc(x.url) + '" target="_blank" rel="noopener">' + lbl + '</a>' : '<span class="src">' + lbl + '</span>';
}
function addMsg(role, text, o) {
  o = o || {};
  if (role === "queue") role = "bot";
  const isRatingPrompt = role !== "user" && o.src && o.src.some(s => s && s.type === "rating_request");
  const el = document.createElement(role === "user" ? "div" : "article");
  el.dir = "auto"; el.className = "msg " + role + (o.error ? " err" : "") + (isRatingPrompt ? " rating-prompt" : "");
  if (role === "user") el.textContent = text;
  else {
    let h = role === "staff" ? '<span class="who">' + esc(t("staff")) + '</span>' : "";
    h += '<div class="md">' + md(text) + '</div>';
    /* sources hidden from students per staff request */
    if (o.tools && o.tools.length) h += '<div class="tl">' + o.tools.map(k => '<button type="button" class="tbtn" data-tool="' + k + '">' + svg(k === "costs" ? "calc" : "cal") + esc(t("open_" + k)) + '</button>').join("") + '</div>';
    if (isRatingPrompt && o.mid) {
      h += '<div class="rate-stars" dir="ltr" role="group" aria-label="Conversation rating" data-mid="' + o.mid + '">' +
        [1,2,3,4,5].map(n => '<button type="button" dir="ltr" data-act="rate" data-val="' + n + '" title="' + n + '/5" aria-label="' + n + ' out of 5"><span>' + n + '</span><span aria-hidden="true">★</span></button>').join("") +
        '</div>';
    } else if (role === "bot" && o.error) {
      h += '<div class="error-actions"><span></span><button type="button" class="retry-btn" data-act="retry">' + esc(t("retry")) + '</button></div>';
    } else if (role === "bot") h += '<div class="acts"><button type="button" data-act="copy" title="' + esc(t("copy")) + '" aria-label="' + esc(t("copy")) + '">' + svg("copy") + '</button>' +
      (o.mid ? '<button type="button" data-act="up" title="' + esc(t("good")) + '" aria-label="' + esc(t("good")) + '" aria-pressed="false">' + svg("up") + '</button><button type="button" class="dn" data-act="down" title="' + esc(t("bad")) + '" aria-label="' + esc(t("bad")) + '" aria-pressed="false">' + svg("up") + '</button>' : '') + '</div>';
    el.innerHTML = h; el.dataset.text = text; if (o.mid) el.dataset.mid = o.mid;
  }
  const serverId = o.serverId || o.mid;
  if (serverId) { el.dataset.serverId = String(serverId); seenServerMessageIds.add(String(serverId)); }
  if (o.localErrorKey) el.dataset.localErrorKey = String(o.localErrorKey);
  const stick = o.scroll !== false && (isNearBottom(140) || role === "user");
  const typ = $("#typ");
  if (typ && role === "bot") {
    /* Replace the live typing row in place: the conversation never shows an empty gap. */
    if (o.replaceTyping && typ.parentNode === log) typ.replaceWith(el);
    else log.insertBefore(el, typ);
  } else {
    const anchorSpace = $("#chat-anchor-space");
    if (anchorSpace && anchorSpace.parentNode === log) log.insertBefore(el, anchorSpace);
    else log.appendChild(el);
  }
  if (stick) scrollLog();
  if (!o.error && !o.silent) transcript.push({role: role, text: text});
  return el;
}
function isNearBottom(threshold) {
  const gap = log.scrollHeight - log.scrollTop - log.clientHeight;
  return gap <= (threshold == null ? 140 : threshold);
}
function scrollLog() {
  requestAnimationFrame(() => { log.scrollTop = log.scrollHeight; });
}
/* Align only the newly submitted message inside the chat scroller. Never scroll
   the document, and do not call this from background polling. */
function clearChatAnchorSpace() {
  const space = $("#chat-anchor-space");
  if (space) space.remove();
}
function scrollToMsg(el, requestedBehavior) {
  if (!el) return;
  const go = () => {
    if (!el.isConnected) return;
    const logRect = log.getBoundingClientRect();
    const msgRect = el.getBoundingClientRect();
    const top = Math.max(0, log.scrollTop + msgRect.top - logRect.top - (log.clientTop || 0) - 12);
    /* A last message cannot reach the top if there is not enough content below
       it to scroll. Add only the missing tail-space, then it can be aligned
       precisely without moving the whole page or forcing a jump to scrollTop 0. */
    let space = $("#chat-anchor-space");
    const oldSpace = space ? space.getBoundingClientRect().height : 0;
    const baseMax = Math.max(0, log.scrollHeight - oldSpace - log.clientHeight);
    const needed = Math.max(0, top - baseMax);
    if (needed > 1) {
      if (!space) {
        space = document.createElement("div");
        space.id = "chat-anchor-space";
        space.setAttribute("aria-hidden", "true");
        space.style.cssText = "flex:0 0 auto;width:100%;pointer-events:none";
        log.appendChild(space);
      }
      space.style.height = needed + "px";
    } else if (space) space.remove();
    const maxTop = Math.max(0, log.scrollHeight - log.clientHeight);
    const behavior = requestedBehavior || (matchMedia("(prefers-reduced-motion: reduce)").matches ? "auto" : "smooth");
    log.scrollTo({top: Math.min(maxTop, top), behavior});
  };
  requestAnimationFrame(() => requestAnimationFrame(go));
}
function appendPolledMessages(messages, allowStick) {
  const stickToBottom = !!allowStick && isNearBottom(160);
  if (stickToBottom && (messages || []).some(m => !seenServerMessageIds.has(String(m.id || "")))) clearChatAnchorSpace();
  let added = 0;
  (messages || []).slice().sort((a, b) => Number(a.id || 0) - Number(b.id || 0)).forEach(m => {
    const id = String(m.id || "");
    if (!id || seenServerMessageIds.has(id)) return;
    if (m.role === "user") {
      // The bubble shown on send has no server id yet: adopt it instead of adding a copy.
      const own = Array.from(log.querySelectorAll(".msg.user:not([data-server-id])"))
        .find(el => el.textContent.trim().slice(0, 1500) === String(m.text || "").trim());
      if (own) { own.dataset.serverId = id; seenServerMessageIds.add(id); last = Math.max(last, Number(m.id) || 0); return; }
    }
    const isSystemError = (m.sources || []).some(x => x && x.type === "system_error");
    addMsg(m.role === "staff" ? "staff" : (m.role === "user" ? "user" : "bot"), m.text,
      {src:m.sources, mid:m.role === "bot" ? m.id : 0, serverId:m.id, error:isSystemError, scroll:false});
    last = Math.max(last, Number(m.id) || 0);
    added++;
  });
  if (added && stickToBottom) scrollLog();
  return added;
}
function deferPollMessages(messages) {
  (messages || []).forEach(m => {
    const id = String(m.id || "");
    if (id && !seenServerMessageIds.has(id)) deferredPollMessages.set(id, m);
  });
}
function flushDeferredPollMessages() {
  const pending = Array.from(deferredPollMessages.values());
  deferredPollMessages.clear();
  return appendPolledMessages(pending, false);
}
function clientErrorStorageKey() { return "fefu.chat.client-errors:" + (token || "unbound"); }
function saveLocalClientErrors() {
  try {
    const values = localClientErrors.slice(-12).map(x => ({key:String(x.key), question:String(x.question || "").slice(0, 1500), message:String(x.message || t("err")).slice(0, 1000)}));
    if (values.length) sessionStorage.setItem(clientErrorStorageKey(), JSON.stringify(values));
    else sessionStorage.removeItem(clientErrorStorageKey());
  } catch (e) {}
}
function loadLocalClientErrors() {
  try {
    const values = JSON.parse(sessionStorage.getItem(clientErrorStorageKey()) || "[]");
    localClientErrors = Array.isArray(values) ? values.slice(-12).filter(x => x && typeof x.key === "string")
      .map(x => ({key:x.key, question:String(x.question || ""), message:String(x.message || t("err")), generation:chatGeneration})) : [];
  } catch (e) { localClientErrors = []; }
}
function rememberClientError(question, message) {
  const key = "client-error-" + Date.now().toString(36) + "-" + Math.random().toString(36).slice(2, 8);
  localClientErrors.push({key, question: String(question || ""), message: String(message || t("err")), generation: chatGeneration});
  saveLocalClientErrors();
  return addMsg("bot", message || t("err"), {error:true, scroll:false, localErrorKey:key});
}
function restoreClientErrors() {
  localClientErrors = localClientErrors.filter(item => item.generation === chatGeneration);
  const pending = [];
  for (const item of localClientErrors) {
    const existing = log.querySelector('[data-local-error-key="' + item.key + '"]');
    let users = Array.from(log.querySelectorAll(".msg.user"));
    let user = item.question ? users.reverse().find(x => x.textContent.trim() === item.question) : null;
    if (!user && item.question) user = addMsg("user", item.question, {scroll:false, silent:true});
    let next = user && user.nextElementSibling, answered = false;
    while (next && !(next.matches && next.matches(".msg.user"))) {
      if (next.matches && next.matches(".msg.bot,.msg.staff") && next !== existing) { answered = true; break; }
      next = next.nextElementSibling;
    }
    // A client-only network notice is temporary. Once the server's durable
    // response (including a persisted system_error) arrives, replace the local
    // bubble instead of leaving two contradictory messages in the transcript.
    if (answered) { if (existing) existing.remove(); continue; }
    if (existing) { pending.push(item); continue; }
    const bubble = addMsg("bot", item.message, {error:true, scroll:false, localErrorKey:item.key, silent:true});
    if (user && bubble.parentNode === log) { bubble.remove(); user.insertAdjacentElement("afterend", bubble); }
    pending.push(item);
  }
  localClientErrors = pending;
  saveLocalClientErrors();
}
let tyTimers = [], tyStart = 0, tyTick = null;
function typing(on) {
  let e = $("#typ"); tyTimers.forEach(clearTimeout); tyTimers = []; clearInterval(tyTick); tyTick = null;
  log.setAttribute("aria-busy", on ? "true" : "false");
  const sb = $("#sb"); if (sb) sb.classList.toggle("busy", !!on);
  if (!on) { if (e) e.remove(); return }
  if (!e) {
    e = document.createElement("div"); e.id = "typ"; e.className = "typing"; e.setAttribute("role", "status"); e.setAttribute("aria-live", "polite");
    e.innerHTML = '<span class="dots" aria-hidden="true"><i></i><i></i><i></i></span><span id="tt"></span><span id="tsec" class="tsec" aria-hidden="true"></span>';
    const anchorSpace = $("#chat-anchor-space");
    if (anchorSpace && anchorSpace.parentNode === log) log.insertBefore(e, anchorSpace);
    else log.appendChild(e);
  }
  tyStart = Date.now();
  const set = k => { const x = $("#tt"); if (x) x.textContent = t(k) };
  set("s1");
  tyTimers.push(setTimeout(() => set("s2"), 900), setTimeout(() => set("s3"), 3200), setTimeout(() => set("s4"), 12000));
  /* the bubble must never disappear while waiting (e.g. if the chat log gets re-rendered) */
  tyTick = setInterval(() => {
    let b = $("#typ");
    if (!b && busy && e && !e.isConnected) {
      const anchorSpace = $("#chat-anchor-space");
      if (anchorSpace && anchorSpace.parentNode === log) log.insertBefore(e, anchorSpace); else log.appendChild(e);
      b = e;
    }
    const sec = Math.floor((Date.now() - tyStart) / 1000), x = $("#tsec");
    if (x) x.textContent = sec >= 4 ? sec + " " + (I[lang].secShort || "s") : "";
  }, 1000);
}
function setBusy(b) {
  busy = b;
  const locked = b || status === "closed";
  $("#sb").disabled = locked;
  const inp = $("#in");
  if (inp) {
    inp.disabled = locked;
    if (b) { inp.setAttribute("aria-busy","true"); if (!inp.dataset.ph) inp.dataset.ph = inp.placeholder; inp.placeholder = t("busyph") }
    else { inp.removeAttribute("aria-busy"); if (inp.dataset.ph) { inp.placeholder = inp.dataset.ph; delete inp.dataset.ph } }
  }
  const mic = $("#mic"); if (mic) mic.disabled = status === "closed";
  const newChatButton = $("#newc"); if (newChatButton) newChatButton.disabled = !!b;
  const advisor = $("#pill"); if (advisor) advisor.disabled = !cfg.available || locked || status !== "bot" || ask;
}
function profileOut() { const p = {}; if (profile.stage) p.stage = profile.stage; if (profile.basis) p.basis = profile.basis; return Object.keys(p).length ? p : null }
let ask = false;
async function send(text, human, confirm) {
  if (busy || status === "closed" || (!text && !human && confirm === undefined)) return;
  // Generate the chat token before sending, so a client timeout can safely retry
  // the same server-side conversation instead of losing the server-generated id.
  if (!token) token = localStorage.tok = makeClientToken();
  chatPostInFlight = true;
  deferredPollMessages.clear();
  const composerHadFocus = document.activeElement === $("#in") || document.activeElement === $("#sb");
  const restoreComposerFocus = () => {
    const active = document.activeElement;
    if (composerHadFocus && document.hasFocus() && (active === document.body || active === $("#in") || active === $("#sb")))
      $("#in").focus({preventScroll:true});
  };
  setBusy(true);
  location.hash.length > 1 && location.hash !== "#assistant" && (location.hash = "#assistant");
  /* Hide suggestion chips while waiting so the message stream keeps a stable shape. */
  const chips = $("#chips"); if (chips) chips.style.visibility = "hidden";
  clearChatAnchorSpace();
  let requestAnchor = null;
  if (text) { requestAnchor = addMsg("user", text, {scroll: false}); fresh = false }
  typing(true);
  /* Pin the freshly sent message at the top; the typing row remains directly below it. */
  if (requestAnchor) scrollToMsg(requestAnchor); else scrollLog();
  let d;
  try {
    const body = {token: token, text: text || "", lang: lang, human: !!human, confirm: confirm}; const p = profileOut(); if (p) body.profile = p;
    const ctl = new AbortController(), kill = setTimeout(() => ctl.abort(), 150000);
    let r; try { r = await fetch("/api/chat", {method:"POST", headers:{"Content-Type":"application/json"}, body:JSON.stringify(body), signal: ctl.signal}); } finally { clearTimeout(kill) }
    if (r.status === 429) throw new Error("slow");
    if (!r.ok) throw new Error("http");
    d = await r.json();
  } catch (e) {
    chatPostInFlight = false;
    typing(false);
    const recovered = flushDeferredPollMessages();
    /* Keep the same anchor after failures too; the error follows the user's message. */
    if (!recovered) rememberClientError(text, e.message === "slow" ? t("slow") : t("err"));
    if (chips) chips.style.visibility = "";
    setBusy(false);
    restoreComposerFocus();
    return;
  }
  /* The POST owns the response while it is active. Poll responses received in
     parallel are merged only after the POST result, with server-id de-duplication. */
  token = localStorage.tok = d.token; last = Math.max(last, Number(d.last) || 0); if (d.rev !== undefined) localStorage.rev = String(d.rev); status = d.status || status; fu = d.followups || []; fresh = false; ask = !!d.ask;
  if (d.reply) addMsg("bot", d.reply, {src:d.sources, mid:d.mid, serverId:d.mid, tools:d.tools, error:!!d.error, scroll: false, replaceTyping: true});
  typing(false);
  flushDeferredPollMessages();
  chatPostInFlight = false;
  restoreClientErrors();
  try { await loadCfg(); } catch (e) {}
  ui();
  if (chips) chips.style.visibility = "";
  setBusy(false);
  restoreComposerFocus();
}
async function poll() {
  if (!token || pollInFlight) return;
  pollInFlight = true;
  const generation = chatGeneration;
  try {
    const d = await (await fetch("/api/poll?token=" + encodeURIComponent(token) + "&after=" + last)).json();
    if (generation !== chatGeneration) return;
    if (chatPostInFlight) { deferPollMessages(d.msgs); return; }
    if (d.rev !== undefined && String(d.rev) !== (localStorage.rev || "0")) {
      localStorage.rev = d.rev; transcript = []; log.innerHTML = ""; last = 0;
      deferredPollMessages.clear(); seenServerMessageIds.clear();
      if (d.rev === -1) { greet(); return }
      setTimeout(() => poll(), 0);
      return;
    }
    appendPolledMessages(d.msgs, true);
    restoreClientErrors();
    if (d.status !== status) { status = d.status; ui() }
    if ("available" in d) {
      const nextAvail = d.avail || cfg.avail || {};
      const changed = d.available !== cfg.available || JSON.stringify(nextAvail) !== JSON.stringify(cfg.avail || {});
      cfg.available = !!d.available; cfg.avail = nextAvail;
      if (changed) ui();
    }
  } catch (e) {} finally { pollInFlight = false; }
}
async function loadCfg() {
  try {
    const r = await fetch("/api/config?lang=" + lang + "&_=" + Date.now(), {cache:"no-store", credentials:"same-origin"});
    if (!r.ok) return;
    const next = await r.json(); cfg = {...cfg, ...next};
  } catch (e) {}
}
function ui() {
  const b = $("#banner");
  const showBanner = status === "waiting" || status === "human" || status === "closed";
  b.hidden = !showBanner;
  b.className = status === "human" ? "h" : status === "closed" ? "closed" : "";
  b.textContent = status === "human" ? t("hum") : status === "waiting" ? t("wait") : status === "closed" ? t("closed") : "";
  setBusy(busy);
  const p = $("#pill"), canContact = !!cfg.available && status === "bot" && !busy && !ask;
  p.textContent = cfg.available ? t("advOn") : t("advOff");
  p.className = "pill " + (cfg.available ? "on" : "bot");
  p.disabled = !canContact;
  const av = cfg.avail || {};
  p.title = cfg.available ? t("human") : [av.reason_ru, av.hours ? ((I[lang].availabilityHours || "Часы") + ": " + av.hours) : ""].filter(Boolean).join("; ") || p.textContent;
  p.setAttribute("aria-label", cfg.available ? (t("human") + " — " + p.textContent) : p.textContent);
  const c = $("#chips"); c.innerHTML = ""; if (status !== "bot") return;
  if (ask) { [[true, {ru:"Да, связаться", en:"Yes, contact", zh:"是", ar:"نعم", es:"Sí, contactar", fr:"Oui, contacter", ko:"예, 문의할게요", ja:"はい、問い合わせる"}], [false, {ru:"Нет", en:"No", zh:"否", ar:"لا", es:"No", fr:"Non", ko:"아니요", ja:"いいえ"}]].forEach(([v, n]) => { const e = document.createElement("button"); e.type = "button"; e.className = "chip h"; e.textContent = n[lang] || n.en; e.onclick = () => { ask = false; send(null, false, v) }; c.appendChild(e) }); return }
  const base = fu.length ? fu : ((["es", "fr", "ko", "ja"].indexOf(lang) >= 0) ? t("topics").slice(0, 4).map(x => x[3]) : (cfg.faq && cfg.faq.length ? cfg.faq.map(f => f.text) : t("topics").slice(0, 4).map(x => x[3])));
  base.slice(0, 4).forEach(x => { const e = document.createElement("button"); e.type = "button"; e.className = "chip"; e.textContent = x; e.onclick = () => send(x); c.appendChild(e) });
  const qt = localStorage.qtok; if (qt) { const e = document.createElement("a"); e.className = "chip"; e.href = "/ticket/" + encodeURIComponent(qt); e.textContent = t("myt"); c.appendChild(e) }
}
function greet() { addMsg("bot", t("greet"), {silent:true}) }
function newChat() {
  if (busy) return;
  if (transcript.length && !confirm(t("newq"))) return;
  try { sessionStorage.removeItem(clientErrorStorageKey()); } catch (e) {}
  chatGeneration++; chatPostInFlight = false; deferredPollMessages.clear(); seenServerMessageIds.clear(); localClientErrors = []; clearChatAnchorSpace();
  token = ""; localStorage.removeItem("tok"); last = 0; status = "bot"; fu = []; transcript = []; fresh = true; log.innerHTML = ""; greet(); ui();
}
function exportChat() {
  if (!transcript.length) return;
  const who = {user:"Student", bot:"Assistant", queue:"Assistant", staff:"Advisor"};
  const txt = transcript.map(m => who[m.role] + ":\n" + plain(m.text)).join("\n\n");
  const a = document.createElement("a"); a.href = URL.createObjectURL(new Blob([txt], {type:"text/plain;charset=utf-8"})); a.download = "dvfu-guide-chat.txt"; a.click(); setTimeout(() => URL.revokeObjectURL(a.href), 2000);
}
log.addEventListener("click", async e => {
  const tb = e.target.closest("[data-tool]"); if (tb) { openTool(tb.dataset.tool); return }
  const b = e.target.closest("[data-act]"); if (!b) return;
  const m = b.closest(".msg"), act = b.dataset.act;
  if (act === "retry") {
    let previous = m && m.previousElementSibling;
    while (previous && !previous.classList.contains("user")) previous = previous.previousElementSibling;
    const question = previous ? previous.textContent.trim() : "";
    if (question) send(question);
    return;
  }
  if (act === "copy") { copyText(plain(m.dataset.text)); return }
  if (b.getAttribute("aria-pressed") === "true") return;
  if (act === "rate") {
    const val = +b.dataset.val;
    const mid = +(m.dataset.mid || b.closest(".rate-stars")?.dataset.mid || 0);
    if (!mid || b.disabled) return;
    const group = m.querySelectorAll("[data-act=rate]");
    group.forEach(x => { x.disabled = true; });
    try {
      const response = await fetch("/api/feedback", {method:"POST", headers:{"Content-Type":"application/json"}, body:JSON.stringify({token:token, mid:mid, val:val, kind:"rating"})});
      const result = await response.json().catch(() => ({}));
      if (!response.ok || !result.ok) throw new Error(result.detail || "rating save failed");
      group.forEach(x => x.setAttribute("aria-pressed", x === b ? "true" : "false"));
      toast(t("thanks"));
      // Show a thank-you message in the chat (same behaviour as Telegram)
      const thanksText = (result && result.thanks) || t("thanks"); try { addMsg("bot", thanksText, { silent: true, scroll: true }); } catch (e) { console.warn("rate thanks bubble", e); }
    } catch (error) {
      group.forEach(x => { x.disabled = false; });
      toast(t("err"));
    }
    return;
  }
  fetch("/api/feedback", {method:"POST", headers:{"Content-Type":"application/json"}, body:JSON.stringify({token:token, mid:+m.dataset.mid, val:act === "up" ? 1 : -1, kind:"vote"})}).catch(() => {});
  m.querySelectorAll("[data-act=up],[data-act=down]").forEach(x => x.setAttribute("aria-pressed", x === b ? "true" : "false")); toast(t("thanks"));
});

/* composer */
const input = $("#in");
const autosize = () => { input.style.height = "auto"; input.style.height = Math.min(input.scrollHeight, 150) + "px" };
input.addEventListener("input", autosize);
input.addEventListener("keydown", e => { if (e.key === "Enter" && !e.shiftKey && !e.isComposing) { e.preventDefault(); $("#f").requestSubmit() } });
$("#f").addEventListener("submit", e => { e.preventDefault(); const v = input.value.trim(); if (!v) return; input.value = ""; autosize(); send(v) });
$("#newc").onclick = newChat; $("#expc").onclick = exportChat;
$("#pill").addEventListener("click", () => { if (cfg.available && !busy && status === "bot") send(null, true); });
const SR = window.SpeechRecognition || window.webkitSpeechRecognition; let rec = null, listening = false;
if (SR) $("#mic").hidden = false;
$("#mic").onclick = () => {
  if (!SR) return; if (listening && rec) { rec.stop(); return }
  rec = new SR(); rec.lang = VOICE[lang]; rec.interimResults = true; rec.continuous = false;
  rec.onresult = e => { input.value = Array.prototype.map.call(e.results, r => r[0].transcript).join(" "); autosize() };
  rec.onend = rec.onerror = () => { listening = false; $("#mic").classList.remove("on") };
  rec.start(); listening = true; $("#mic").classList.add("on");
};

/* ---------- views ---------- */
const VIEWS = ["assistant", "tools", "directory"];
function route() {
  let v = (location.hash || "#assistant").slice(1); if (VIEWS.indexOf(v) < 0) v = "assistant";
  VIEWS.forEach(n => { $("#v-" + n).hidden = n !== v });
  $$("#tabs a").forEach(a => a.setAttribute("aria-current", a.getAttribute("href") === "#" + v ? "page" : "false"));
}
function openTool(k) { location.hash = "#tools"; route(); setTimeout(() => { const e = $("#tool-" + k); if (e) e.scrollIntoView({behavior:"smooth", block:"start"}) }, 60) }
function askAssistant(topic) {
  const q = {deadline: t("topics")[2][3], costs: t("topics")[4][3]}[topic]; location.hash = "#assistant"; route(); if (q) send(q);
}
window.addEventListener("hashchange", route);

/* ---------- date helpers ---------- */
const pd = s => { const m = /^(\d{4})-(\d{2})-(\d{2})$/.exec(s || ""); if (!m || +m[1] < 2015 || +m[1] > 2100) return null; const t = Date.UTC(+m[1], +m[2] - 1, +m[3]); const c = new Date(t); return c.getUTCMonth() === +m[2] - 1 && c.getUTCDate() === +m[3] ? t : null };
const addD = (ms, n) => ms + n * 864e5;
const addM = (ms, n) => { const d = new Date(ms); d.setUTCMonth(d.getUTCMonth() + n); return d.getTime() };
const todayMs = () => { const n = new Date(); return Date.UTC(n.getFullYear(), n.getMonth(), n.getDate()) };
const fmtD = ms => new Date(ms).toLocaleDateString(LOCALE[lang], {day:"numeric", month:"long", year:"numeric", timeZone:"UTC"});
const fmtN = n => new Intl.NumberFormat(LOCALE[lang]).format(n) + " \u20BD";

/* ---------- tools ---------- */
function toolsHtml() {
  const T = I[lang], D = T.dl, C = T.co, K = T.ck;
  const dl = '<section class="tool" id="tool-deadline"><header>' + svg("cal") + '<div><h2>' + D.T + '</h2><p>' + D.lead + '</p></div></header>' +
    '<div class="fields"><label>' + D.arr + '<input type="date" id="d-arr" min="2015-01-01" max="2100-12-31" value="' + esc(st.dl.arr || "") + '"></label>' +
    '<label>' + D.visa + '<input type="date" id="d-visa" min="2015-01-01" max="2100-12-31" value="' + esc(st.dl.visa || "") + '"></label>' +
    '<label>' + D.med + '<input type="date" id="d-med" min="2015-01-01" max="2100-12-31" value="' + esc(st.dl.med || "") + '"></label></div>' +
    '<div id="d-out"></div><button type="button" class="link" data-ask="deadline">' + D.ask + '</button><p class="fine">' + D.note + '</p></section>';
  const rows = COST.map(c => {
    const on = st.co.on[c.k] === undefined ? c.on : st.co.on[c.k];
    const q = c.q ? '<span class="q"><input type="number" min="0" max="99" data-q="' + c.k + '" value="' + (st.co.qty[c.k] === undefined ? c.q : st.co.qty[c.k]) + '" aria-label="' + C[c.qu] + '"> ' + C[c.qu] + '</span>' : '<span></span>';
    return '<div class="crow"><input type="checkbox" data-c="' + c.k + '"' + (on ? " checked" : "") + ' id="c-' + c.k + '"><label for="c-' + c.k + '">' + C[c.l] + '<br>' + q + '</label><span class="amt" id="a-' + c.k + '"></span></div>' + (c.dorm ? dormHtml(C) : "");
  }).join("");
  const co = '<section class="tool" id="tool-costs"><header>' + svg("calc") + '<div><h2>' + C.T + '</h2><p>' + C.lead + '</p></div></header>' + rows +
    '<div class="crow"><span></span><label for="c-tuition">' + C.tuition + '</label><span class="amt"><input type="number" min="0" step="1000" id="c-tuition" value="' + esc(st.co.tuition || "") + '" placeholder="0" style="width:130px"></span></div>' +
    '<div class="ctot"><span>' + C.total + '</span><output id="c-total"></output></div><button type="button" class="link" data-ask="costs">' + C.ask + '</button><p class="fine">' + C.note + '</p></section>';
  const groups = [["a1","a2","a3"], ["b1","b2","b3","b4"], ["c1","c2"], ["c3","d1","d2","d3","d4"]];
  const ck = '<section class="ckwrap" id="tool-checklist"><div class="ckhead"><div style="display:flex;gap:12px;align-items:flex-start">' + svg("list", "") + '<div><h2 style="margin:0;font-size:18px;font-weight:600">' + K.T + '</h2><p style="margin:2px 0 0;color:var(--mute);font-size:14px">' + K.lead + '</p></div></div><button type="button" class="link" id="ck-reset" style="margin:0">' + K.reset + '</button></div>' +
    '<div class="proglbl"><span id="ck-lbl"></span></div><div class="prog"><i id="ck-bar" style="width:0"></i></div><div class="ckgrid">' +
    groups.map((g, i) => '<div><h3>' + K.g[i] + '</h3>' + g.map(id => '<label class="ckrow"><input type="checkbox" data-k="' + id + '"' + (st.ck[id] ? " checked" : "") + '><span>' + K[id] + '</span></label>').join("") + '</div>').join("") + '</div></section>';
  return '<div class="pagehead"><h1>' + T.toolsT + '</h1><p>' + T.toolsLead + '</p></div><div class="tgrid">' + dl + co + '</div>' + ck;
}
const TAR_I18N = {
 scope_note:{es:"La orden establece esta tarifa para estudiantes con ciudadanía de la Federación de Rusia; no especifica una tarifa para estudiantes extranjeros. Confirma tu precio con el administrador de tu residencia.",fr:"Le tarif fixé par cette décision concerne les étudiants citoyens de la Fédération de Russie ; aucun tarif pour les étudiants étrangers n’y est indiqué. Vérifiez le vôtre auprès de l’administrateur de votre résidence.",ko:"해당 규정은 러시아 연방 시민 학생의 요금만 정하며 외국인 학생 요금은 명시하지 않습니다. 본인 요금은 기숙사 관리자에게 확인하세요.",ja:"この規程はロシア連邦国籍の学生向け料金を定めており、外国人学生の料金は記載されていません。寮の管理者にご自身の料金を確認してください。"},
 groups:{
  b45:{es:"Edificios 4–5 (categoría 1)",fr:"Bâtiments 4–5 (catégorie 1)",ko:"4~5동(1급)",ja:"4～5号棟（第1カテゴリー）"},
  b611:{es:"Edificios 6–11",fr:"Bâtiments 6–11",ko:"6~11동",ja:"6～11号棟"},
  ayax:{es:"Complejo de edificios Maly Ayax",fr:"Complexe immobilier Maly Ayax",ko:"말리 악사 건물 단지",ja:"マリー・アヤクス建物群"}
 },
 rooms:{
  b45_single:{es:"Habitación estándar individual (una estancia)",fr:"Chambre standard individuelle (une pièce)",ko:"일반형 1인 원룸",ja:"標準シングル・ワンルーム"},
  b45_dbl_alone:{es:"Habitación estándar doble (ocupación individual)",fr:"Chambre standard double (occupation individuelle)",ko:"일반형 2인실(1인 사용)",ja:"標準ツインルーム（1名利用）"},
  b45_dbl_shared:{es:"Habitación estándar doble (dos personas, precio por cama)",fr:"Chambre standard double (deux personnes, prix par lit)",ko:"일반형 2인실(2인 사용, 침대당 요금)",ja:"標準ツインルーム（2名利用、ベッド単位の料金）"},
  b611_s1:{es:"Habitación individual",fr:"Chambre individuelle",ko:"1인실",ja:"1人部屋"},
  b611_d2:{es:"Habitación doble",fr:"Chambre double",ko:"2인실",ja:"2人部屋"},
  b611_d2xl:{es:"Habitación doble (ampliada)",fr:"Chambre double (grand format)",ko:"2인실(확장형)",ja:"2人部屋（広め）"},
  b611_d2ac:{es:"Habitación doble con aire acondicionado",fr:"Chambre double avec climatisation",ko:"에어컨이 있는 2인실",ja:"エアコン付き2人部屋"},
  b611_d2mob:{es:"Habitación doble adaptada para personas con movilidad reducida",fr:"Chambre double adaptée aux personnes à mobilité réduite",ko:"이동이 불편한 학생을 위한 2인실",ja:"移動に配慮した2人部屋"},
  b611_t3bunk:{es:"Habitación triple con litera",fr:"Chambre triple avec lits superposés",ko:"2층 침대가 있는 3인실",ja:"二段ベッド付き3人部屋"},
  b611_t3two:{es:"Suite de dos habitaciones para tres personas",fr:"Suite de deux pièces pour trois personnes",ko:"2개 방으로 구성된 3인 스위트룸",ja:"2室タイプの3人用スイート"},
  b611_t3ac:{es:"Habitación triple con aire acondicionado",fr:"Chambre triple avec climatisation",ko:"에어컨이 있는 3인실",ja:"エアコン付き3人部屋"},
  b611_q4two:{es:"Suite de dos habitaciones para cuatro personas",fr:"Suite de deux pièces pour quatre personnes",ko:"2개 방으로 구성된 4인 스위트룸",ja:"2室タイプの4人用スイート"},
  ayax_s1:{es:"Habitación individual",fr:"Chambre individuelle",ko:"1인실",ja:"1人部屋"},
  ayax_d2:{es:"Habitación doble",fr:"Chambre double",ko:"2인실",ja:"2人部屋"},
  ayax_d2bunk:{es:"Habitación doble con litera",fr:"Chambre double avec lits superposés",ko:"2층 침대가 있는 2인실",ja:"二段ベッド付き2人部屋"}
 }
};

let TAR = null;   // official dormitory tariffs (tariffs.json via /api/tariffs)
async function loadTar() { try { const d = await (await fetch("/api/tariffs")).json(); TAR = d && d.rooms ? d : null; if (TAR) { Object.assign(TAR.scope_note, TAR_I18N.scope_note); TAR.groups.forEach(g => { if (TAR_I18N.groups[g.id]) Object.assign(g.n, TAR_I18N.groups[g.id]) }); TAR.rooms.forEach(r => { if (TAR_I18N.rooms[r.id]) Object.assign(r.n, TAR_I18N.rooms[r.id]) }) } } catch (e) { TAR = null } }
const DEF_ROOM = "b611_d2";
function dormInfo() {
  if (!TAR) return null;
  const r = TAR.rooms.find(x => x.id === (st.co.room || DEF_ROOM)) || TAR.rooms.find(x => x.id === DEF_ROOM) || TAR.rooms[0];
  const canDisc = TAR.discount_groups.includes(r.group) && !(r.ac && TAR.discount_excluded_ac);
  const pct = canDisc ? ({half: TAR.discounts.half.pct, free: TAR.discounts.free.pct}[st.co.disc] || 0) : 0;
  return {r, canDisc, pct, p: Math.round(r.price * (100 - pct) / 100)};
}
function dormHtml(C) {
  if (!TAR) return '<div class="dormx"><p class="fine">' + C.dormNA + '</p></div>';
  const cur = (dormInfo() || {r:{}}).r.id;
  const room = '<select data-room aria-label="' + esc(C.roomL) + '">' + TAR.groups.map(g => '<optgroup label="' + esc(g.n[lang]) + '">' + TAR.rooms.filter(r => r.group === g.id).map(r =>
    '<option value="' + r.id + '"' + (r.id === cur ? " selected" : "") + '>' + esc(r.n[lang]) + " \u2014 " + fmtN(r.price) + " / " + (r.unit === "bed" ? C.perBed : C.perRoom) + '</option>').join("") + '</optgroup>').join("") + '</select>';
  const disc = '<select data-disc aria-label="' + esc(C.discL) + '">' + [["none", C.discNone], ["half", C.disc50], ["free", C.discFree]].map(o => '<option value="' + o[0] + '"' + ((st.co.disc || "none") === o[0] ? " selected" : "") + '>' + esc(C.discL + ": " + o[1]) + '</option>').join("") + '</select>';
  return '<div class="dormx">' + room + disc + '<p class="fine" id="dorm-note"></p></div>';
}
const COST = [
  {k:"appl", l:"appl", p:5000, on:1}, {k:"equiv", l:"equiv", p:5000, on:0}, {k:"dorm", l:"dorm", p:0, q:10, qu:"months", on:1, dorm:1},
  {k:"dact", l:"dact", p:2000, on:1}, {k:"visa", l:"visaI", p:12000, q:1, qu:"times", on:1}, {k:"exit", l:"exitV", p:2000, on:0}
];
function calcDeadline() {
  const D = I[lang].dl, arr = pd(st.dl.arr), visa = pd(st.dl.visa), med = pd(st.dl.med), now = todayMs(), rows = [];
  if (arr !== null) { rows.push([addD(arr, 3), D.reg, D.regN, "reg"]); rows.push([addD(arr, 3), D.notify, D.notifyN, "notify"]); rows.push([addD(arr, 30), D.med30, D.med30N, "med30"]); rows.push([addD(arr, 90), D.fp30, D.fp30N, "fp30"]) }
  if (visa !== null) rows.push([addM(visa, -2), D.visa2, D.visa2N + " (" + D.expires + " " + fmtD(visa) + ")", "visa2"]);
  if (med !== null) rows.push([addM(med, 12), D.medv, D.medvN, "medv"]);
  rows.sort((a, b) => a[0] - b[0]);
  const dn = st.dl.done || {}, isDone = k => k === "med30" && med !== null ? true : !!dn[k];   // a medical exam date means the exam is done
  if (!rows.length) { $("#d-out").innerHTML = '<p class="empty">' + D.empty + '</p>'; return }
  let h = "";
  if (arr !== null) {
    const el = Math.round((now - arr) / 864e5), pct = Math.max(0, Math.min(100, el / 30 * 100));
    h += '<div class="proglbl"><span>' + D.day.replace("{n}", Math.max(0, el)) + '</span><span>' + fmtD(addD(arr, 30)) + '</span></div><div class="prog' + (el > 30 && !isDone("med30") ? " over" : "") + '"><i style="width:' + pct + '%"></i><span class="tick" style="inset-inline-start:10%"></span></div><div style="height:12px"></div>';
  }
  h += '<ul class="tlist">' + rows.map(r => {
    const n = Math.round((r[0] - now) / 864e5), dd = isDone(r[3]); let cls = "ok", s = D.left.replace("{n}", n);
    if (dd) s = D.doneTag; else if (n < 0) { cls = "late"; s = D.late.replace("{n}", -n) } else if (n === 0) { cls = "soon"; s = D.today } else if (n <= 7) cls = "soon";
    const chk = r[3] === "med30" && med !== null ? "" : '<label class="dn"><input type="checkbox" data-done="' + r[3] + '"' + (dd ? " checked" : "") + '> ' + D.done + '</label>';
    return '<li class="trow"' + (dd ? ' style="opacity:.6"' : "") + '><time>' + fmtD(r[0]) + '</time><div><b>' + r[1] + '</b><span class="n">' + r[2] + '</span>' + chk + '</div><span class="tag ' + cls + '">' + s + '</span></li>';
  }).join("") + '</ul>';
  $("#d-out").innerHTML = h;
}
function calcCosts() {
  let tot = 0;
  COST.forEach(c => {
    const di = c.dorm ? dormInfo() : null, price = c.dorm ? (di ? di.p : 0) : c.p;
    const on = st.co.on[c.k] === undefined ? c.on : st.co.on[c.k], q = c.q ? (st.co.qty[c.k] === undefined ? c.q : +st.co.qty[c.k] || 0) : 1, v = on ? price * q : 0; tot += v;
    const e = $("#a-" + c.k); if (e) { e.textContent = fmtN(price) + (c.q ? " \u00D7 " + q : "") + (di && di.pct ? " (\u2212" + di.pct + "%)" : ""); e.style.opacity = on ? 1 : .45 }
    if (c.dorm) { const n = $("#dorm-note"); if (n) n.textContent = (TAR ? TAR.scope_note[lang] : "") + (di && !di.canDisc && (st.co.disc || "none") !== "none" ? " " + I[lang].co.discNA : "") }
  });
  tot += Math.max(0, +st.co.tuition || 0); const o = $("#c-total"); if (o) o.textContent = fmtN(tot);
}
function calcChecklist() {
  const ids = $$("[data-k]"), done = ids.filter(x => x.checked).length;
  $("#ck-lbl").textContent = I[lang].ck.progress.replace("{a}", done).replace("{b}", ids.length); $("#ck-bar").style.width = (ids.length ? done / ids.length * 100 : 0) + "%";
}
function renderTools() {
  $("#tools-root").innerHTML = toolsHtml(); calcDeadline(); calcCosts(); calcChecklist();
}
$("#tools-root").addEventListener("input", e => {
  const x = e.target;
  if (x.id === "d-arr" || x.id === "d-visa" || x.id === "d-med") { st.dl[x.id.slice(2)] = x.value; saveSt(); calcDeadline() }
  else if (x.dataset.q) { st.co.qty[x.dataset.q] = x.value; saveSt(); calcCosts() }
  else if (x.id === "c-tuition") { st.co.tuition = x.value; saveSt(); calcCosts() }
});
$("#tools-root").addEventListener("change", e => {
  const x = e.target;
  if (x.dataset.room !== undefined) { st.co.room = x.value; saveSt(); calcCosts() }
  else if (x.dataset.disc !== undefined) { st.co.disc = x.value; saveSt(); calcCosts() }
  else if (x.dataset.c) { st.co.on[x.dataset.c] = x.checked; saveSt(); calcCosts() }
  else if (x.dataset.k) { st.ck[x.dataset.k] = x.checked; saveSt(); calcChecklist() }
  else if (x.dataset.done) { (st.dl.done = st.dl.done || {})[x.dataset.done] = x.checked; saveSt(); calcDeadline() }
});
$("#tools-root").addEventListener("click", e => {
  const a = e.target.closest("[data-ask]"); if (a) { askAssistant(a.dataset.ask); return }
  if (e.target.id === "ck-reset") { st.ck = {}; saveSt(); renderTools() }
});

/* ---------- directory ---------- */
function dirHtml() {
  const D = I[lang].dir;
  const copyBtn = s => '<button type="button" class="cp" data-copy="' + esc(s) + '" title="' + D.copy + '" aria-label="' + D.copy + '">' + svg("copy") + '</button>';
  const tel = s => s.replace(/[^\d+]/g, "").replace(/^8/, "+7");
  const offices = OFFICES.map(o => {
    const meta = [];
    if (o.room) meta.push('<div><dt>' + D.room + '</dt><dd>' + o.room + '</dd></div>');
    const main = o.phone || MAIN_PHONE;
    if (o.mail) meta.push('<div><dt>' + D.mail + '</dt><dd dir="ltr"><a href="mailto:' + o.mail + '">' + o.mail + '</a>' + copyBtn(o.mail) + '</dd></div>');
    meta.push('<div><dt>' + D.phone + '</dt><dd dir="ltr"><a href="tel:' + tel(main) + '">' + main + '</a>' + (o.ext ? ', ' + D.ext + ' ' + o.ext : '') + '</dd></div>');
    if (o.site) meta.push('<div><dt>' + D.site + '</dt><dd dir="ltr"><a href="' + o.site + '" target="_blank" rel="noopener">' + o.site.replace("https://", "") + '</a></dd></div>');
    if (o.hours) meta.push('<div><dt>' + D.hours + '</dt><dd>' + D.days + ' ' + o.hours + ', ' + D.lunch + ' ' + o.lunch + '</dd></div>');
    return '<li class="row"><b>' + o.n[lang] + '</b><p>' + o.d[lang] + '</p><dl class="meta">' + meta.join("") + '</dl></li>';
  }).join("");
  const places = PLACES.map(p => {
    const ph = (p.ph || []).map(x => '<a href="tel:' + tel(x) + '" dir="ltr">' + x + '</a>').join(", ");
    return '<li class="row"><b>' + p.n[lang] + '</b><p>' + p.d[lang] + '</p><span class="addr" lang="ru" dir="ltr">' + p.a + '</span>' + (ph ? '<p style="margin:0 0 8px">' + ph + '</p>' : '') +
      '<div class="btns"><a class="btn" target="_blank" rel="noopener" href="https://yandex.com/maps/?text=' + encodeURIComponent(p.q) + '">' + svg("pin") + D.ymap + '</a>' +
      '<a class="btn" target="_blank" rel="noopener" href="https://www.google.com/maps/search/?api=1&query=' + encodeURIComponent(p.q) + '">' + svg("pin") + D.gmap + '</a>' +
      '<button type="button" class="btn" data-copy="' + esc(p.a + ", Владивосток") + '">' + svg("copy") + D.copyAddr + '</button></div></li>';
  }).join("");
  const links = OFFICIAL.map(o => '<li><a href="' + o[0] + '" target="_blank" rel="noopener">' + svg("ext") + o[1][lang] + '</a></li>').join("");
  return '<div class="pagehead"><h1>' + D.T + '</h1><p>' + D.lead + '</p></div><div class="dgrid"><div><h2>' + D.offices + '</h2><ul class="rows">' + offices + '</ul></div>' +
    '<div><h2>' + D.places + '</h2><ul class="rows">' + places + '</ul><h2 style="margin-top:28px">' + D.official + '</h2><ul class="links">' + links + '</ul></div></div>';
}
$("#dir-root").addEventListener("click", e => { const c = e.target.closest("[data-copy]"); if (c) copyText(c.dataset.copy) });

/* ---------- static render ---------- */
function renderAll() {
  const T = I[lang]; $("#seg").setAttribute("aria-label", T.languageLabel || "Language"); $("#tabs").setAttribute("aria-label", T.sectionsLabel || "Sections"); document.documentElement.lang = lang; document.documentElement.dir = lang === "ar" ? "rtl" : "ltr"; document.title = T.brand + " | " + T.brandsub;
  $$("[data-i]").forEach(e => { e.textContent = T[e.dataset.i] });
  $$("[data-t]").forEach(e => { e.title = T[e.dataset.t]; e.setAttribute("aria-label", T[e.dataset.t]) });
  input.placeholder = T.ph;
  $$("#seg button").forEach(b => b.setAttribute("aria-pressed", b.dataset.l === lang ? "true" : "false"));
  $("#tabs").innerHTML = ["assistant", "tools", "directory"].map((v, i) => '<a href="#' + v + '">' + svg(["chat", "calc", "pin"][i]) + T.tabs[i] + '</a>').join("");
  $("#topics").innerHTML = T.topics.map((x, i) => '<li><button type="button" class="topic" data-topic="' + i + '">' + svg(x[0]) + '<span><b>' + x[1] + '</b><small>' + x[2] + '</small></span></button></li>').join("");
  const opts = (arr, vals, cur) => '<option value="">' + T.none + '</option>' + arr.map((a, i) => '<option value="' + vals[i] + '"' + (cur === vals[i] ? " selected" : "") + '>' + a + '</option>').join("");
  $("#stage").innerHTML = opts(T.stageO, ["applicant", "arrived", "student"], profile.stage); $("#basis").innerHTML = opts(T.basisO, ["contract", "budget"], profile.basis);
  const tgl = $("#tgl"); tgl.href = "https://t.me/" + (cfg.tg || "FEFU_Guide_bot"); tgl.innerHTML = svg("tg") + '<span><b>Telegram</b><small>@' + esc(cfg.tg || "FEFU_Guide_bot") + '</small></span>';
  $("#chmark").innerHTML = '<path d="M3 15c2.2-2.2 3.8-2.2 6 0s3.8 2.2 6 0 3.2-2.2 4.5-.7"/><circle cx="16" cy="7" r="2.4"/>';
  $("#sb").innerHTML = svg("send"); $("#mic").innerHTML = svg("mic"); $("#expc").innerHTML = svg("dl"); $("#newc").innerHTML = svg("plus");
  $("#th").innerHTML = svg(document.documentElement.dataset.theme === "dark" ? "sun" : "moon");
  renderTools(); $("#dir-root").innerHTML = dirHtml(); route(); ui();
}
$("#topics").addEventListener("click", e => { const b = e.target.closest("[data-topic]"); if (b) send(t("topics")[+b.dataset.topic][3]) });
$("#stage").onchange = e => { profile.stage = e.target.value; localStorage.profile = JSON.stringify(profile) };
$("#basis").onchange = e => { profile.basis = e.target.value; localStorage.profile = JSON.stringify(profile) };
$$("#seg button").forEach(b => b.onclick = async () => {
  lang = localStorage.lang = b.dataset.l; await loadCfg(); renderAll();
  if (fresh) { log.innerHTML = ""; greet() }
});
$("#th").onclick = () => { const d = document.documentElement.dataset.theme === "dark" ? "light" : "dark"; document.documentElement.dataset.theme = localStorage.th = d; $("#th").innerHTML = svg(d === "dark" ? "sun" : "moon") };
document.documentElement.dataset.theme = localStorage.th || (window.matchMedia && matchMedia("(prefers-color-scheme:dark)").matches ? "dark" : "light");

/* ---------- boot ---------- */
(async function boot() {
  await Promise.all([loadCfg(), loadTar()]); renderAll();
  if (token) {
    try {
      const d = await (await fetch("/api/poll?token=" + encodeURIComponent(token) + "&after=0")).json();
      if (d.rev !== undefined) localStorage.rev = String(d.rev);
      if (d.msgs && d.msgs.length) { fresh = false; d.msgs.forEach(m => { const systemError = (m.sources || []).some(x => x && x.type === "system_error"); addMsg(m.role, m.text, {src:m.sources, mid:m.role === "bot" ? m.id : 0, serverId:m.id, error:systemError, scroll:false}); last = Math.max(last, m.id) }); status = d.status; log.scrollTop = log.scrollHeight }
    } catch (e) {}
  }
  loadLocalClientErrors();
  restoreClientErrors();
  if (fresh) greet();
  ui(); setInterval(poll, 4000); setInterval(async () => { await loadCfg(); ui() }, 5000);
})();
