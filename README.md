# FEFU Guide v11.0 — помощник для иностранных студентов и электронная очередь

Многоязычный помощник для иностранных студентов Дальневосточного федерального университета (ДВФУ / FEFU). Он работает на сайте и в Telegram, отвечает на вопросы **на основе официальных документов университета**. Перечень источников сохраняется для внутренней проверки специалистами и не выводится студенту. В панели специалиста также доступна очередь офиса виз и регистрации E744.

## Языки и визуальный стиль

Сайт, регистрация в очереди, страница талона и Telegram-бот поддерживают восемь языков: русский, английский, китайский, арабский, испанский, французский, корейский и японский. Русский используется как основной язык интерфейса и документации; язык общения со студентом можно выбрать отдельно. Только арабский интерфейс использует направление справа налево. Поиск по базе знаний поддерживает все восемь языков как равноправные языки запросов: запросы на любом из них нормализуются и сопоставляются с русскоязычными источниками через многоязычный словарь понятий, языковые варианты терминов и проверку опечаток. Для китайского и японского дополнительно используются символьные n-граммы. Для критичных сценариев добавлены тесты поиска на всех восьми языках.

Общий визуальный стиль использует предоставленные логотип с прозрачным фоном и фотографию кампуса в качестве фонового изображения; контент расположен на контрастных полупрозрачных поверхностях. Экран очереди адаптирован для больших телевизоров и небольших экранов. Общие стили находятся в `static/brand.css`, `static/fefu-bg.css` и `static/visual-refresh.css`.

## Панель чатов v11.0

Информационная полоса вверху панели чатов привязана к выбранному чату слева, а не к нажатой реплике. При выборе чата она сразу показывает имя, канал, язык, последнюю активность, краткое содержание и уровень. Уровень берётся из активного сообщения тревоги выбранного чата (или из последнего сообщения студента, если активной тревоги нет). Нажатие на отдельные сообщения не меняет сводку. Защита от гонки запросов не позволяет более старому ответу API заменить недавно выбранный чат. Подробности: `removed in v11 cleanup`.

## Основные страницы

| Назначение | Адрес | Возможности |
|---|---|---|
| Помощник студента | `/` | Чат, справочные инструменты, контакты, индикатор доступности специалиста |
| Панель специалиста | `/admin` | Чаты, очередь, экран и QR, база знаний, проверенные ответы, аналитика и настройки |
| Управление очередью | `/queue` | Записи, данные студентов, вызов следующего, приоритет и экспорт CSV |
| Экран очереди | `/display` | Текущие и следующие талоны, голосовые объявления на русском и английском |
| Печать QR-кода | `/qr` | QR-код регистрации, меняющийся ежедневно |
| Страница талона | `/ticket/{token}` | Номер с буквенным префиксом, позиция, ожидание и история изменений |

## Как работает очередь

1. Студент сканирует QR-код у офиса E745. Код меняется ежедневно по времени Владивостока; старый код не подходит для новой записи.
2. Открывается Telegram-бот студентов (`https://t.me/<BOT>?start=qCODE`) веб-страница записи удалена; запись возможна только через Telegram-бот.
3. Бот проверяет QR-код, просит ввести полное ФИО по-русски и предлагает выбрать язык общения. Латинское имя при необходимости транслитерируется в кириллицу для подтверждения.
4. При включённой по умолчанию проверке заявка сначала появляется в панели со статусом «ждёт проверки». После подтверждения сотрудником выдаётся номер; проверку можно отключить в настройках очереди. Сотруднику доступны имя, язык, контакты и дополнительные сведения записи.
5. Обычный талон получает формат **О-1, О-2, …**, срочный — **С-1, С-2, …**. Номерная часть ведётся отдельно по дню; буквенный префикс различает тип записи. В базе сохраняется числовой номер, а API, интерфейс, экран и сообщения показывают форматированный номер.
6. Студент может узнать, сколько человек перед ним. Бот присылает уведомление, когда впереди остаётся меньше заданного числа людей (по умолчанию 10; переменная `QUEUE_NOTIFY_AHEAD`).
7. При вызове следующего сначала учитываются срочные записи. Номер и окно появляются на экране, а голосовое объявление звучит по-русски и по-английски.
8. Если обычный студент не пришёл, сотрудник может отметить неявку; бот предложит выбрать сегодня, завтра или другую дату и сообщит причину переноса. Срочный талон остаётся в приоритетной очереди. Сотрудник может написать студенту из панели.

## Установка и запуск

Требуется Python 3.11 или новее. Используйте отдельное виртуальное окружение и устанавливайте актуальные исправленные версии FastAPI/Starlette из `requirements.txt`.

```bash
python -m venv .venv
. .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env         # Windows: copy .env.example .env
# заполните переменные окружения и задайте секреты
uvicorn app:app --host 0.0.0.0 --port 8000
```

SQLite создаётся в `data.db` и работает в режиме WAL; отдельный сервис базы данных не требуется. Без `GROQ_API_KEY` (или пары `LLM_BASE_URL` и `LLM_API_KEY`) сервер и очередь запускаются, но помощник не сможет генерировать новые ответы. Если провайдер возвращает `401 invalid_api_key`, создайте/вставьте действующий ключ и перезапустите сервер: кодом приложения недействительный ключ исправить нельзя. При работе за обратным прокси задайте `TRUST_PROXY=1` и `PUBLIC_BASE_URL=https://ваш-домен`.

### Основные переменные `.env`

| Переменная | Назначение |
|---|---|
| `GROQ_API_KEY` или `LLM_BASE_URL` + `LLM_API_KEY` | Доступ к языковой модели |
| `ADMIN_TOKEN` | Уникальный пароль администратора (не менее 32 случайных символов); секрет не короче 32 символов; пустое, короткое или шаблонное значение отключает вход |
| `QUEUE_TOKEN` | Отдельный пароль сотрудника очереди; доступен только к операциям очереди, не к полной панели |
| `TELEGRAM_BOT_TOKEN` / `TELEGRAM_BOT_USERNAME` | Токен и имя бота студентов `FEFU_Guide_bot` |
| `PUBLIC_BASE_URL` | Публичный URL сайта для QR-кодов и талонов |
| `QUEUE_NOTIFY_AHEAD` | Порог уведомления о числе людей впереди; по умолчанию 10 |
| `QUEUE_SECRET` | Постоянный секрет HMAC для QR-кода. Можно оставить пустым: сервер создаст случайный секрет и сохранит его в SQLite; резервируйте `data.db` вместе с настройками. |
| `ACACHE_AUTO` | Режим использования сохранённых ответов после проверки |

## Первоначальная настройка

1. Создайте бота студентов `FEFU_Guide_bot` через `@BotFather` и задайте `TELEGRAM_BOT_TOKEN` в `.env`. Отдельный бот сотрудников больше не используется.
2. Запустите приложение и войдите в `/admin`. Запись в очередь доступна студентам только через Telegram-бот; веб-сайт предоставляет QR-код и статус талона.
3. Откройте `/qr` или раздел экрана и QR в панели и распечатайте актуальный QR-код. Имя пользователя бота должно совпадать с `TELEGRAM_BOT_USERNAME`.
4. Через три минуты после последнего сообщения бот предлагает оценить диалог по шкале 1–5. Запрос оценки не закрывает чат: студент может продолжить переписку до тех пор, пока пользователь или сотрудник явно не завершит диалог. История сохраняется.
5. Откройте `/display` на телевизоре или мониторе. Это только информационное табло: на нём нет кнопок, переключателей громкости или настроек. Система автоматически пытается включить объявления; если браузер блокирует автовоспроизведение, одного нажатия в любом пустом месте экрана достаточно, чтобы разрешить звук без показа панели управления.
6. Все параметры объявлений — русский/английский язык, голос, громкость, скорость и повторы — меняются только в `/admin` → «Очередь» → «Настройки очереди». Экран `/display` получает эти настройки от сервера и только показывает информацию.
7. В настройках уведомлений укажите, какие уровни сообщений должны отправляться сотрудникам.


## Частная поставка конфигурации

По отдельному запросу владельца в эту частную ZIP-копию включён его `.env`. Не публикуйте этот архив, не загружайте файл в Git и не пересылайте его посторонним. Поскольку значения секретов уже были показаны в содержимом переписки, перед реальным запуском замените ключ Groq, токен Telegram и оба внутренних токена доступа (`ADMIN_TOKEN` и `QUEUE_TOKEN`).

## Чат студента и интерактивные состояния (v11.21)

- После отправки сообщения прокрутка плавно совмещает начало новой реплики студента с верхом области чтения чата. При ожидании и после прихода ответа эта точка не прыгает к началу ответа бота.
- Индикатор подготовки ответа находится прямо после последнего сообщения, а не закрепляется у нижнего края окна. При получении ответа он заменяется сообщением бота в том же DOM-месте, без промежуточного пустого состояния.
- При ошибке запроса сообщение об ошибке также остаётся рядом с отправленным вопросом; позиция чтения не сбрасывается вниз.
- Для кнопок, чипов, действий сообщений и переключателя темы унифицированы hover/active/focus-состояния. Цвет границы, фон, тень и клавиатурное кольцо рассчитываются от переменных текущей темы; для тёмной темы используется отдельная контрастность. Учитывается `prefers-reduced-motion`.
- Обновлены cache-busting-метки статических файлов и отображаемая версия до v11.21.

## Исправление конкурентного обновления чата (v11.22)

- Исправлена гонка между `POST /api/chat` и фоновым `GET /api/poll`: polling больше не может вставить ответ в DOM и прокрутить переписку, пока активен запрос отправки.
- Сообщения из polling, полученные во время отправки, временно буферизуются и объединяются с ответом POST по серверному ID; повторный ответ не дублируется.
- Фоновое обновление больше не принудительно прокручивает чат к новому сообщению. Автопрокрутка применяется только когда студент уже находится около конца переписки.
- При чтении истории сохранение позиции прокрутки имеет приоритет над автоматической прокруткой.
- Добавлена блокировка параллельных polling-запросов и защита от устаревших ответов после создания нового чата.
- Кнопка нового чата блокируется на время отправки, чтобы ответ старой беседы не попал в новую.
- Позиция отправленного сообщения вычисляется относительно контейнера переписки, а фокус возвращается в поле ввода без прокрутки страницы только если поле/кнопка отправки имели фокус до запроса.
- Добавлены проверки регрессии для гонки polling/POST, дедупликации серверных сообщений и сохранения позиции чтения.

## Поиск и интерфейс очереди (v11.20)

Поиск в панели нормализует регистр, диакритику и распространённые варианты арабского написания, поддерживает частичный ввод и одиночную опечатку/перестановку соседних букв, а также поиск телефона по цифрам без форматирующих символов. Нечёткое расширение BM25 применяется к неизвестным словам, а не к словам, уже точно найденным в документах: это уменьшает ложные совпадения. Дизайн списка талонов обновлён: карточки студентов крупнее, кнопки действий контрастнее, имеют более удобную область нажатия и заметный фокус клавиатуры.

## Помощник и сохранённые ответы

- Помощник анализирует вопрос, ищет релевантные документы и формирует ответ на их основе. Список найденных источников сохраняется в истории для внутренней проверки специалистами; публичный интерфейс студентам этот список не показывает.
- Новые проверенные ответы можно сохранять в банк ответов через панель. Специалист может одобрить, отредактировать или отклонить кандидат.
- После одобрения похожие повторные вопросы могут получать сохранённый ответ без повторного вызова языковой модели.
- Уровни риска `normal`, `hard` и `danger` отображаются и в списке чатов, и внутри переписки.

## База знаний и безопасность

Каталог `knowledge/` содержит материалы о визах, регистрации, проживании, оплате, поступлении, медосмотре, безопасности и контактах университета. Источники и заметки по исследованию собраны в каталоге `research/`. Материалы можно редактировать через раздел базы знаний в панели.

Панель использует HttpOnly-cookie, SameSite=Strict, CSRF-проверку, ограничение попыток входа и лимиты запросов. Сессии администратора и оператора очереди разделены по ролям; `QUEUE_TOKEN` не открывает административные API. После обновления старые сессии инвалидируются, поэтому сотрудникам потребуется войти заново. Добавлены ограничения размера тела запроса (включая потоковые запросы), защитные HTTP-заголовки, строгая CSP, безопасное формирование CSV и ограничение накопления ключей rate-limit. По умолчанию вход отключён, пока вместо шаблонного `ADMIN_TOKEN` не задан собственный секрет. QR-код формируется с помощью HMAC. Файл `.env` содержит секреты и не должен попадать в Git, публичные архивы или общедоступные резервные копии; поставляемая с этой рабочей копией конфигурация предназначена только для частного развёртывания владельцем проекта. Используйте HTTPS, задайте `TRUST_PROXY=1` только за доверенным прокси и не переиспользуйте один секрет для разных ролей. После утечки или публикации `.env` замените все содержащиеся в нём ключи и токены.

## Структура проекта

```text
app.py             FastAPI: страницы, API и обработка запросов
assistant.py       маршрутизация помощника, анализ и банк ответов
telegram.py        бот студентов, очередь и запрос оценки
qsystem.py         очередь, номера, экран и уведомления
severity.py        классификация риска сообщений
kb.py, search.py, glossary.py, llm.py, config.py, db.py, texts.py, textfmt.py
qrgen.py, n2w.py   QR-коды и озвучивание чисел по-русски/английски
static/             страницы сайта, панель, экран, очередь и QR
knowledge/          документы базы знаний
research/           исследовательские материалы и источники
tests/              интеграционные и браузерные тесты
docs/               документация проекта
```

## Проверки

```bash
python3 tests/run_e2e.py     # интеграционные тесты с имитациями Telegram и LLM
pytest -q tests             # автономные модульные тесты и тесты поиска (без внешних API)
python3 tests/ui_check.py    # браузерные тесты (нужны Playwright и Chromium)
```

## Windows: запуск с файлом `.env`

Приложение автоматически загружает файл `.env` из корня проекта (рядом с `app.py`). На Windows проверьте, что файл не получил скрытое расширение `.txt`. Для переименования файла настроек используйте:

```powershell
Copy-Item .\FEFU-Guide.env .\.env -Force
Get-Item .\.env
```

Затем откройте `.env` и заполните `GROQ_API_KEY` и `TELEGRAM_BOT_TOKEN` новыми, ещё не раскрытыми значениями. `ADMIN_TOKEN` и `QUEUE_TOKEN` должны быть разными случайными секретами длиной не менее 32 символов. Если при запуске выводится предупреждение `ADMIN_TOKEN is blank/default`, проверьте, что `.env` лежит рядом с `app.py`, а не в другой папке, и что значение не пустое и не короче 32 символов.



## Исправление v11.2
- Защитный middleware переведён на чистый ASGI, чтобы исключить обрыв потоковых ответов HTML/FileResponse и ошибку `Too little data for declared Content-Length`.
- `.env` загружается по абсолютному пути рядом с `config.py`, независимо от текущего каталога PowerShell; встроенный парсер работает и без `python-dotenv`.


## Исправление v11.3: единый язык ответа
- Модель получает усиленное требование отвечать на выбранном языке, даже если база знаний, история переписки или исходные документы написаны по-русски.
- Для не-русских ответов переведены все русские подписи и формулировки; русские имена людей передаются фонетически в письменности языка студента, без кириллицы.
- Удалено требование дословно цитировать русскую строку из списка администраторов общежитий: теперь берутся точные факты, но должности переводятся, а имена транслитерируются.
- Добавлена финальная проверка ответа, включая ответы из кеша, уточняющие сообщения, small-talk и follow-up вопросы. Если модель всё же оставляет кириллицу, выполняется отдельное исправление.
- Email, URL, телефоны, даты, номера корпусов и ссылки на источники защищаются от изменения при языковом исправлении.


## v11.5: alert quick controls and assistant naming

- Renamed the assistant in all eight supported interface/bot languages to describe it as an assistant **for international students**, not as an office assistant.
- Added a compact alert-control strip at the top of each flagged student message in the staff chat. Staff can change severity, mark a false positive, mark an alert handled, or reopen a reviewed alert.
- Fixed the reopen action so it sets `reviewed=0` instead of mistakenly marking the alert as handled.
- Force-refreshes the existing message DOM after a staff action so the displayed alert state immediately matches the saved database state.
- Added automated API and UI-string regression tests for these changes.


## Историческая заметка v11.6: завершение чата и оценка (поведение заменено в v11.20)

- В версии v11.6 автоматический запрос оценки закрывал диалог. Начиная с v11.20 это поведение отменено: запрос оценки не закрывает чат, и студент может продолжать переписку.
- Передача консультанту по-прежнему проверяет реальную доступность и не переводит чат в `waiting`, если консультант выключен или вне рабочего времени.
- Кнопки оценки 1–5 вынесены из `.acts`, получили независимые квадратные размеры и изолированное направление LTR внутри RTL-интерфейсов.
- Добавлены регрессионные тесты на отсутствие ложной передачи и на верстку оценки.


## v11.7 — Fixed conversation alert summary

- Alert controls are now in a persistent summary strip above the message stream, not inside student message bubbles.
- Click any student message to select it; the summary strip shows its brief summary and lets staff change its level.
- Only messages with an active severity classification receive the corresponding danger/hard/unknown color.
- Setting a message to normal clears it as a false positive; promoting a normal message to danger/hard/unknown makes it an active, unreviewed alert.
- Reviewed alerts can be reopened from the same strip.

## v11.8 — availability control and admin toolbar

- The staff availability button now reflects the **effective student-visible state** (`available`), not only the stored on/off toggle. When auto-schedule is active outside working hours, staff see that the bot is answering.
- The quick toggle now saves the currently selected schedule mode and staff note. Selecting “Always” then pressing “Enable” no longer silently reuses the previously saved schedule.
- The student header availability pill is now an actionable contact button when an advisor is available. It opens the existing confirmation step before handoff; while unavailable, busy, closed, or waiting, it is disabled and remains a status indicator.
- Student availability refreshes without browser caching; the public client page follows the same effective availability returned by `/api/config` and `/api/poll`.
- The admin header is kept on one horizontal row. At narrow widths it scrolls horizontally rather than wrapping controls or moving Logout to a second line.

Validation: `python -m unittest discover -s tests -p 'test_app.py'` (25 tests passed), `node --check static/admin.js`, inline client JavaScript syntax check, and Python compile check. A Chromium visual smoke test could not be completed in this environment because Chromium did not launch; verify the visual layout in the deployment browser after installation.


## v11.9 — persistent per-chat information header

- Added a permanent conversation information bar above the message history. It is outside the scrollable message log and refreshes whenever a different conversation is selected.
- The bar shows the student's chat name and ID, channel, language, current conversation status, last activity, optional contact, and a concise summary of the selected/latest student message.
- Severity controls and alert actions remain in this header; message bubbles only receive the corresponding severity color and do not contain duplicate alert controls.
- Added a non-empty static placeholder so the header remains visible even before JavaScript populates the selected conversation.
- Bumped the admin CSS/JS asset versions to prevent stale browser cache from hiding the new interface.

Validation: unit/API tests, JavaScript syntax, Python compile, and an optional Playwright UI smoke test.


## Version 10.10 — ratings and analytics

- Fixed web conversation rating submissions: the rating endpoint now accepts 1–5 only when the submitted message is a real rating prompt.
- Conversation ratings are stored separately from per-answer thumbs votes, so ratings and helpfulness counts no longer contaminate one another.
- Existing Telegram ratings and the previously accepted 1-star web ratings are backfilled during the SQLite migration by matching the `rating_request` message marker. Rejected web ratings (values 2–5 before this fix) were never stored and cannot be reconstructed.
- Analytics now counts and lists conversation ratings only; 👍/👎 remain in their own counters. The staff conversation view distinguishes rating entries from answer votes.
- The student rating prompt and stars are slightly larger and more readable while remaining compact and responsive. Analytics summary cards and labels have a modest typography increase.


## Русскоязычная панель администратора и компоновка сводки (v11.23)

- Административные подписи, состояния, каналы, названия языков, причины и профильные значения отображаются по-русски независимо от языка переписки. Имена, номера, контакты и исходные тексты остаются исходными идентификаторами/данными.
- Для сообщений на иностранных языках автоматически показывается русский перевод под исходным текстом. Сохранённые русские переводы распознаются корректно и повторно не запрашиваются; переводы запрашиваются ограниченными пакетами.
- Оповещения и аналитические фрагменты не показывают необработанный иностранный текст: используется русская сводка либо русское уведомление об открытии чата.
- Сводка чата, метаданные и действия находятся в раздельных областях. Длинный текст переносится; кнопки имеют отдельную строку, не накладываются на сводку и не обрезаются фиксированной высотой.
- Для CSS/JavaScript обновлены cache-busting метки.


## Исправление слоя всплывающих панелей администратора (v11.0)

- Панель уведомлений и доступности теперь располагается относительно фактической позиции кнопки, а не с жёстким `top: 60px`.
- Слой панели поднят выше stacking context шапки (`backdrop-filter`), поэтому заголовок больше не оказывается под верхней полосой.
- Позиция пересчитывается при изменении размера окна и горизонтальной прокрутке шапки.
- Добавлены ARIA-состояния для кнопки уведомлений, закрытие по `Escape` и возврат фокуса к кнопке.
- Новые правила вынесены в последний CSS-файл `static/admin-overlays.css`, чтобы предыдущие темы не переопределяли слой.


## v11.25 — устойчивость ответов и сохранение ошибок

- Ошибки генерации, временные отказы провайдера и ограничения частоты сохраняются в историю как отдельные сообщения бота. Общая защита обработчика покрывает веб-чат и Telegram; ошибки остаются видимыми после polling и перезагрузки страницы и содержат действие повторной попытки.
- При сетевом тайм-ауте клиент заранее создаёт стабильный chat token и временно сохраняет ошибку в sessionStorage. Временная ошибка удаляется только после получения сохранённого ответа сервера. Ошибки из истории также восстанавливаются с кнопкой повтора.
- Операционные ошибки исключены из контекста LLM, чтобы сообщение о сбое провайдера не загрязняло следующий ответ.
- Добавлены повторы и короткий backoff для временных сетевых/серверных ошибок, охлаждение модели после 429/5xx и пропуск недоступных моделей при failover. Пустой ответ провайдера считается ошибкой, а не успешным ответом.
- Ответ `/api/chat` возвращает текущую ревизию чата; клиент синхронизирует её перед следующим poll, чтобы не очищать и не собирать только что обновлённый transcript. Первичная загрузка истории также восстанавливает сообщения system_error как ошибки с кнопкой повтора.
- Всплывающая панель уведомлений вынесена непосредственно в `body`, выше stacking context верхней панели и вне её clipping-контейнера.
- Admin version/cache tags обновлены до 11.0.

Validation: `pytest -q` (75 passed, 24 subtests), `python tests/run_e2e.py` (PASS; no failures), Python compile, JavaScript syntax checks, audio/display test, and Chromium notification panel layout at 1920/1366/900/390 px.

## Answer style and contact policy (v11.3)

- **Natural conversation, not a form.** The answer prompt (`ANSWER` in `assistant.py`) tells the model to write like a human adviser:
  answer first, only the details that matter, no «Куда / Кому / Документы / Срок / Как / Контакты / Часы работы» template.
- **E-mail first, phone only on request.** `contact_policy.py` detects (ru/en/ar/zh) whether the student asks for a phone number or a call;
  the router also returns `wants_phone`. Without such a request the model is told not to write phones, `add_contacts()` appends an
  e-mail only, and `strip_phones()` removes any phone that still slips through, but only when the answer contains an e-mail
  (so a phone is never the only contact removed). `112` and other emergency numbers are never touched. `SHOW_PHONES=1` restores the old behaviour.
- **Context-aware answer bank.** Short follow-ups ("and how much?") and phone questions skip the word-matched answer bank and go through the full pipeline.
- **General-knowledge answers** (`ALLOW_GENERAL_ANSWERS=1`): everyday-life questions that no document covers get a short answer marked as general
  advice; they are logged as knowledge gaps so staff can add the topic to the knowledge base. Never used for visas, migration, fees, deadlines or rules.
- Tests: `python -m unittest tests.test_contact_policy` (no extra packages needed).

