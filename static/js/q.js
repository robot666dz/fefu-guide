"use strict";
const $ = id => document.getElementById(id);
const LABELS = {ru:"Русский",en:"English",zh:"中文",ar:"العربية",es:"Español",fr:"Français",ko:"한국어",ja:"日本語"};
const T = {
 ru:{bar:"Запись в очередь",load:"Проверяем QR-код…",ok:"Откройте Telegram-бота",okm:"Запись в очередь выполняется только через бот ДВФУ Гид. Нажмите кнопку — бот спросит язык и ваше полное имя по-русски.",btn:"Открыть бота в Telegram",
    bad:"QR-код недействителен",badm:"Код устарел или неверен. Отсканируйте актуальный QR-код в кабинете E745.",
    nobot:"Запись временно недоступна",nobotm:"Онлайн-запись сейчас не работает. Обратитесь к сотруднику в кабинете E745.",
    closed:"Запись закрыта",closedm:"Приём новых записей сейчас остановлен. Обратитесь к сотруднику в кабинете E745.",
    err:"Не удалось проверить код",errm:"Проверьте соединение и обновите страницу."},
 en:{bar:"Queue booking",load:"Checking the QR code…",ok:"Open the Telegram bot",okm:"Queue booking works only through the DVFU Guide bot. Tap the button — the bot will ask for your language and your full name in Russian.",btn:"Open the bot in Telegram",
    bad:"This QR code is not valid",badm:"The code is expired or wrong. Please scan the current QR code in room E745.",
    nobot:"Booking is temporarily unavailable",nobotm:"Online booking is not working right now. Please ask the staff in room E745.",
    closed:"Booking is closed",closedm:"New bookings are paused. Please ask the staff in room E745.",
    err:"Could not check the code",errm:"Check your connection and reload the page."},
 zh:{bar:"排队登记",load:"正在验证二维码…",ok:"请打开 Telegram 机器人",okm:"排队登记只能通过 DVFU 服务机器人完成。点击按钮，机器人会询问语言和您的俄语全名。",btn:"在 Telegram 中打开机器人",
    bad:"二维码无效",badm:"二维码已过期或有误，请扫描 E745 房间里的最新二维码。",
    nobot:"登记暂时不可用",nobotm:"在线登记目前无法使用，请联系 E745 房间的工作人员。",
    closed:"登记已关闭",closedm:"目前暂停接收新的登记，请联系 E745 房间的工作人员。",
    err:"无法验证代码",errm:"请检查网络后刷新页面。"},
 ar:{bar:"التسجيل في الطابور",load:"جارٍ التحقق من رمز QR…",ok:"افتح بوت تيليغرام",okm:"التسجيل في الطابور يتم فقط عبر بوت دليل DVFU. اضغط الزر وسيسألك البوت عن لغتك واسمك الكامل بالروسية.",btn:"افتح البوت في تيليغرام",
    bad:"رمز QR غير صالح",badm:"الرمز منتهي أو خاطئ. امسح رمز QR الحالي في الغرفة E745.",
    nobot:"التسجيل غير متاح مؤقتاً",nobotm:"التسجيل عبر الإنترنت لا يعمل الآن. يرجى مراجعة الموظف في الغرفة E745.",
    closed:"التسجيل مغلق",closedm:"استقبال التسجيلات الجديدة متوقف حالياً. يرجى مراجعة الموظف في الغرفة E745.",
    err:"تعذّر التحقق من الرمز",errm:"تحقق من الاتصال وأعد تحميل الصفحة."},
 es:{bar:"Reservar turno",load:"Comprobando el código QR…",ok:"Abre el bot de Telegram",okm:"El turno se reserva solo mediante el bot Guía DVFU. Pulsa el botón: el bot te pedirá el idioma y tu nombre completo en ruso.",btn:"Abrir el bot en Telegram",
    bad:"El código QR no es válido",badm:"El código ha caducado o es incorrecto. Escanea el QR actual en la sala E745.",
    nobot:"Reserva no disponible por ahora",nobotm:"La reserva en línea no funciona ahora. Consulta al personal en la sala E745.",
    closed:"Reservas cerradas",closedm:"Las nuevas reservas están pausadas. Consulta al personal en la sala E745.",
    err:"No se pudo comprobar el código",errm:"Revisa tu conexión y recarga la página."},
 fr:{bar:"Prendre un ticket",load:"Vérification du QR code…",ok:"Ouvrez le bot Telegram",okm:"Le ticket se prend uniquement via le bot Guide DVFU. Appuyez sur le bouton : le bot demandera votre langue et votre nom complet en russe.",btn:"Ouvrir le bot dans Telegram",
    bad:"QR code invalide",badm:"Le code est expiré ou incorrect. Scannez le QR code actuel dans la salle E745.",
    nobot:"Réservation momentanément indisponible",nobotm:"La réservation en ligne ne fonctionne pas pour le moment. Adressez-vous au personnel, salle E745.",
    closed:"Réservations fermées",closedm:"Les nouvelles réservations sont suspendues. Adressez-vous au personnel, salle E745.",
    err:"Impossible de vérifier le code",errm:"Vérifiez votre connexion et rechargez la page."},
 ko:{bar:"대기열 예약",load:"QR 코드를 확인하는 중…",ok:"Telegram 봇을 여세요",okm:"대기 예약은 DVFU 안내 봇을 통해서만 가능합니다. 버튼을 누르면 봇이 언어와 러시아어 전체 이름을 묻습니다.",btn:"Telegram에서 봇 열기",
    bad:"유효하지 않은 QR 코드",badm:"코드가 만료되었거나 잘못되었습니다. E745호에서 최신 QR 코드를 스캔하세요.",
    nobot:"예약을 일시적으로 사용할 수 없음",nobotm:"온라인 예약이 현재 작동하지 않습니다. E745호 직원에게 문의하세요.",
    closed:"예약 마감",closedm:"신규 예약이 중단되었습니다. E745호 직원에게 문의하세요.",
    err:"코드를 확인할 수 없음",errm:"연결을 확인하고 페이지를 새로고침하세요."},
 ja:{bar:"順番待ち予約",load:"QRコードを確認中…",ok:"Telegramボットを開いてください",okm:"順番待ちの予約はDVFUガイドボット経由でのみ可能です。ボタンを押すと、言語とロシア語の氏名を尋ねられます。",btn:"Telegramでボットを開く",
    bad:"QRコードが無効です",badm:"コードの期限切れか誤りです。E745号室の最新のQRコードをスキャンしてください。",
    nobot:"予約を一時的に利用できません",nobotm:"オンライン予約は現在動作していません。E745号室の職員にお尋ねください。",
    closed:"予約受付終了",closedm:"新規予約は停止中です。E745号室の職員にお尋ねください。",
    err:"コードを確認できません",errm:"接続を確認してページを再読み込みしてください。"}
};
const code = (new URLSearchParams(location.search).get("c") || "").replace(/[^A-Za-z0-9]/g, "").slice(0, 16);
const browserLang = (navigator.languages && navigator.languages[0] || navigator.language || "en").split(/[-_]/)[0].toLowerCase();
let lang = new URLSearchParams(location.search).get("lang") || (function(){ try { return localStorage.qlang } catch (e) { return "" } })() || browserLang;
if (!T[lang]) lang = "en";
let state = "load", botUrl = null, redirected = false;
const ICON = {load: "⏳", ok: "✈️", bad: "⚠️", nobot: "🛠", closed: "⏸", err: "⚠️"};
const CLS = {ok: "ok", bad: "bad", nobot: "warn", closed: "warn", err: "bad", load: ""};

function paint() {
  const t = T[lang];
  document.documentElement.lang = lang; document.documentElement.dir = lang === "ar" ? "rtl" : "ltr";
  document.title = t.bar + " · ДВФУ Гид";
  $("barTitle").textContent = t.bar;
  $("langs").innerHTML = Object.keys(T).map(l => `<button type="button" data-l="${l}" aria-pressed="${l === lang}">${LABELS[l]}</button>`).join("");
  $("langs").querySelectorAll("button").forEach(b => b.onclick = () => { lang = b.dataset.l; try { localStorage.qlang = lang } catch (e) {} paint(); });
  $("ico").textContent = ICON[state];
  $("card").className = "card " + CLS[state];
  $("head").textContent = state === "load" ? t.load : t[state];
  $("msg").textContent = state === "load" ? "" : t[state + "m"] || "";
  const go = $("go");
  if (state === "ok" && botUrl) { go.hidden = false; go.textContent = t.btn; go.href = botUrl; } else go.hidden = true;
}

async function init() {
  paint();
  if (!code) { state = "bad"; paint(); return; }
  try {
    const r = await fetch("/api/queue/entry?c=" + encodeURIComponent(code), {cache: "no-store"});
    if (!r.ok) throw new Error("http " + r.status);
    const d = await r.json();
    if (!d.valid) state = "bad";
    else if (!d.bot_enabled || !d.bot_url) state = "nobot";
    else if (!d.accepting) state = "closed";
    else { state = "ok"; botUrl = d.bot_url; }
  } catch (e) { state = "err"; }
  paint();
  if (state === "ok" && botUrl && !redirected) { redirected = true; setTimeout(() => { location.href = botUrl; }, 600); }
}
init();
