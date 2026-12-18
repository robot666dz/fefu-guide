/* FEFU Guide v10.25 — durable chat errors, provider resilience and notification popover */
"use strict";
let CSRF = "", view = "chats", stats = null, me = null, langs = [];
// Incremented on each login attempt so a stale initial /api/me response cannot
// switch the UI back to the login form after a successful login.
let authRevision = 0;
const $ = id => document.getElementById(id);
const $$ = s => Array.from(document.querySelectorAll(s));
const esc = s => String(s == null ? "" : s).replace(/[&<>"']/g, c => ({"&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;"}[c]));
const normSearch = value => String(value == null ? "" : value).normalize("NFKD")
  .replace(/[\u0300-\u036f\u0610-\u061a\u064b-\u065f\u0670\u06d6-\u06dc\u0640]/g, "")
  .toLocaleLowerCase().replace(/ё/g, "е").replace(/[أإآٱ]/g, "ا").replace(/ة/g, "ه").replace(/ى/g, "ي").replace(/[ؤئ]/g, "و")
  .replace(/[^\p{L}\p{N}]+/gu, " ").trim();
function editDistanceOne(a, b) {
  if (a === b) return true;
  if (Math.abs(a.length - b.length) > 1 || Math.min(a.length, b.length) < 5) return false;
  let i = 0, j = 0, edits = 0;
  while (i < a.length && j < b.length) {
    if (a[i] === b[j]) { i++; j++; continue; }
    if (++edits > 1) return false;
    // One adjacent transposition is a common typing error (e.g. "passprot").
    if (a.length === b.length && a[i] === b[j + 1] && a[i + 1] === b[j]) { i += 2; j += 2; continue; }
    if (a.length > b.length) i++;
    else if (b.length > a.length) j++;
    else { i++; j++; }
  }
  return edits + (i < a.length || j < b.length ? 1 : 0) <= 1;
}
function matchesStaffSearch(query, source) {
  const q = normSearch(query), h = normSearch(source);
  if (!q) return true;
  if (h.includes(q)) return true;
  const terms = q.split(/\s+/).filter(Boolean), words = h.split(/\s+/).filter(Boolean);
  const digits = h.replace(/\D/g, "");
  return terms.every(term => {
    if (/^\d+$/.test(term)) return digits.includes(term) || words.some(word => word.includes(term));
    return words.some(word => {
      const withoutArabicArticle = word.replace(/^ال(?=.{3})/, "");
      return word === term || withoutArabicArticle === term ||
        (term.length >= 3 && (word.startsWith(term) || withoutArabicArticle.startsWith(term))) ||
        editDistanceOne(term, word) || editDistanceOne(term, withoutArabicArticle);
    });
  });
}
const NAMES = {danger: "Опасное", hard: "Сложное", unknown: "Нет ответа", normal: "Обычное"};
const REASON_RU = {"legal / status risk":"правовой / статусный риск","legal/status risk":"правовой / статусный риск","migration risk":"миграционный риск","health emergency":"угроза здоровью","suicide risk":"риск суицида","violence":"насилие","threat":"угроза","self-harm":"самоповреждение","fine":"штраф / нарушение","deportation":"депортация","urgent medical":"срочная медпомощь"};
function reasonRu(r){return r ? (REASON_RU[r] || (/[A-Za-z]/.test(r) ? "требует проверки специалистом" : r)) : "";}
const LV = ["normal", "hard", "danger", "unknown"];
const LANG_NATIVE = {ru: "Русский", en: "Английский", zh: "Китайский", ar: "Арабский", es: "Испанский", fr: "Французский", ko: "Корейский", ja: "Японский"};
const fmtT = ts => { if (!ts) return ""; const d = new Date(ts * 1000); return d.toLocaleString("ru-RU", {day: "2-digit", month: "2-digit", hour: "2-digit", minute: "2-digit"}); };
const fmtDay = ts => { if (!ts) return ""; return new Date(ts * 1000).toLocaleDateString("ru-RU", {day: "2-digit", month: "short", year: "numeric"}); };
const LANG_RU_FALLBACK = {ru:"русский",en:"английский",zh:"китайский",ar:"арабский",es:"испанский",fr:"французский",ko:"корейский",ja:"японский"};
const langName = c => (langs.find(x => x.code === c) || {ru: LANG_RU_FALLBACK[c] || "не определён", native: ""}).ru;
const channelName = c => ({web:"Сайт",telegram:"Telegram",tg:"Telegram"}[String(c || "").toLowerCase()] || "Другой канал");
const profileLabels = {stage:"Этап",basis:"Основа обучения"};
const profileValues = {
  stage:{applicant:"Абитуриент (ещё не приехал)",arrived:"Прибыл в Россию",student:"Обучается в университете"},
  basis:{contract:"Договорная основа",budget:"Бюджет / квота"}
};
const queueStatusRu = {pending:"Ожидает подтверждения",waiting:"В очереди",called:"Вызван",serving:"На приёме",served:"Обслужен",no_show:"Не явился",cancelled:"Отменён",rescheduled:"Перенесён"};
function profileLabel(k){return profileLabels[k] || "Дополнительные данные";}
function profileValue(k,v){return (profileValues[k] && profileValues[k][String(v)]) || (typeof v === "string" && /^[a-z][a-z0-9_-]*$/i.test(v) && !/[А-Яа-яЁё]/.test(v) ? "Не указано" : v);}
function isRussianAdminText(text){
  const letters = Array.from(String(text || "")).filter(ch => /\p{L}/u.test(ch));
  if (!letters.length) return true;
  const cyrillic = letters.filter(ch => /[А-Яа-яЁё]/.test(ch)).length;
  return cyrillic >= 2 && cyrillic / letters.length >= 0.55;
}
function needsAdminRussian(text){return !isRussianAdminText(text);}

/* ---------------- HTTP ---------------- */
async function api(p, method, body, opt) {
  opt = opt || {};
  const h = {"Content-Type": "application/json"};
  if (CSRF) h["x-csrf"] = CSRF;
  const r = await fetch("/admin/api/" + p, {method: method || "GET", headers: h, body: body !== undefined ? JSON.stringify(body) : undefined, credentials: "same-origin"});
  if (r.status === 401) { showLogin(); throw new Error("auth"); }
  let j = {}; try { j = await r.json(); } catch (e) {}
  if (!r.ok) {
    let msg = (j && j.detail) || ("HTTP " + r.status);
    if (typeof msg !== "string") msg = JSON.stringify(msg);
    if (r.status === 429) msg = "Слишком много попыток. Подождите.";
    if (!opt.quiet) toast(msg, "danger", {ttl: 6000});
    throw new Error(msg);
  }
  return j;
}

function showLogin(msg) {
  const app = $("app"), login = $("login"), err = $("lerr");
  if (app) app.hidden = true;
  if (login) login.hidden = false;
  if (err) err.textContent = msg || "";
  const pw = $("pw");
  if (pw) pw.focus();
}

async function doLogin(ev) {
  if (ev) { ev.preventDefault(); ev.stopPropagation(); }
  const passwordInput = $("pw"), button = $("lbtn"), error = $("lerr");
  const pw = passwordInput ? passwordInput.value : "";
  if (!pw || !button) return;

  // Supersede the unauthenticated boot check before waiting for the login API.
  const attempt = ++authRevision;
  button.disabled = true;
  if (error) error.textContent = "Проверяю пароль…";

  try {
    const response = await fetch("/api/login", {
      method: "POST",
      headers: {"Content-Type": "application/json"},
      body: JSON.stringify({password: pw}),
      credentials: "same-origin",
      cache: "no-store"
    });
    const result = await response.json().catch(() => ({}));

    if (!response.ok) {
      if (error) error.textContent = response.status === 429
        ? (result.detail || "Слишком много попыток. Подождите и повторите.")
        : (result.detail || "Неверный пароль администратора.");
      return;
    }
    if (attempt !== authRevision) return;

    // Verify that the browser accepted the HttpOnly session cookie. A 200 from
    // /api/login alone is not enough if the browser blocks or drops Set-Cookie.
    const meResponse = await fetch("/api/me", {
      method: "GET", credentials: "same-origin", cache: "no-store"
    });
    if (!meResponse.ok) {
      if (error) error.textContent = "Пароль принят, но браузер не сохранил сессию. Откройте панель по тому же адресу и протоколу (HTTP/HTTPS), затем повторите вход.";
      return;
    }
    const session = await meResponse.json();
    if (attempt !== authRevision) return;
    if (!session || !session.ok) {
      if (error) error.textContent = "Не удалось подтвердить сессию администратора. Повторите вход.";
      return;
    }

    if (passwordInput) passwordInput.value = "";
    if (error) error.textContent = "";
    await start(session, attempt);
  } catch (e) {
    if (attempt === authRevision && error) {
      error.textContent = "Ошибка соединения при входе. Проверьте адрес сервера и повторите попытку.";
    }
    console.error("admin login failed", e);
  } finally {
    if (button) button.disabled = false;
  }
}

async function start(session, revision) {
  // When called from login/boot, use the session response already verified.
  // This avoids a second race-prone /api/me request during UI transition.
  if (!session) {
    const response = await fetch("/api/me", {credentials: "same-origin", cache: "no-store"});
    if (!response.ok) { showLogin("Сессия истекла. Войдите снова."); return false; }
    session = await response.json();
  }
  if (revision !== undefined && revision !== authRevision) return false;
  if (!session || !session.ok) { showLogin("Не удалось подтвердить вход администратора."); return false; }

  CSRF = session.csrf || CSRF;
  me = session;
  $("login").hidden = true;
  $("app").hidden = false;
  $("ver").textContent = " v10.25";
  bindTabs(); loadLangs(); tick(); show(location.hash.slice(1) || "chats");
  clearInterval(window.__tick); window.__tick = setInterval(tick, 4000);
  clearInterval(window.__slow); window.__slow = setInterval(slowTick, 15000);
  return true;
}

async function boot() {
  const revision = authRevision;
  try {
    const response = await fetch("/api/me", {credentials: "same-origin", cache: "no-store"});
    // Ignore the old unauthenticated response if a login attempt has started
    // while this request was in flight.
    if (revision !== authRevision) return;
    if (!response.ok) return showLogin();
    const session = await response.json();
    if (revision !== authRevision) return;
    await start(session, revision);
  } catch (e) {
    if (revision === authRevision) showLogin("Сервер недоступен. Проверьте соединение.");
  }
}
async function loadLangs() { try { langs = await api("langs", "GET", undefined, {quiet: true}); fillLangs(); } catch (e) {} }

/* ---------------- toasts & sound ---------------- */
const TCOL = {danger: "var(--l-danger)", hard: "var(--l-hard)", unknown: "var(--l-unknown)", normal: "var(--l-normal)", info: "var(--brand)", ok: "var(--ok)"};
function readAdminConfig() {
  // Old/corrupt localStorage must never abort admin.js before the login handler
  // is attached. Accept only known boolean settings and fall back safely.
  const allowed = ["sound", "popup", "system", "danger", "hard", "unknown"];
  try {
    const raw = window.localStorage.getItem("admCfg");
    if (!raw) return {};
    const parsed = JSON.parse(raw);
    if (!parsed || typeof parsed !== "object" || Array.isArray(parsed)) throw new Error("invalid admin config");
    const clean = {};
    for (const key of allowed) if (typeof parsed[key] === "boolean") clean[key] = parsed[key];
    return clean;
  } catch (e) {
    try { window.localStorage.removeItem("admCfg"); } catch (ignored) {}
    console.warn("Invalid saved admin preferences were reset; defaults will be used.");
    return {};
  }
}
const CFG = Object.assign({sound: true, popup: true, system: false, danger: true, hard: true, unknown: true}, readAdminConfig());
let actx = null, seenAlert = new Set(), primedAlerts = false;
document.addEventListener("click", () => {
  try {
    const AudioCtx = window.AudioContext || window.webkitAudioContext;
    if (!AudioCtx) return;
    actx = actx || new AudioCtx();
    if (actx.state !== "running") actx.resume().catch(() => {});
  } catch (e) {}
}, true);
function ring(level) {
  if (!CFG.sound || !actx || actx.state !== "running") return;
  ({danger: [980, 660, 980, 660, 980], hard: [660, 660], unknown: [440]}[level] || [520]).forEach((f, i) => {
    const o = actx.createOscillator(), g = actx.createGain(), t = actx.currentTime + i * .22;
    o.frequency.value = f; g.gain.setValueAtTime(.0001, t); g.gain.exponentialRampToValueAtTime(.25, t + .02); g.gain.exponentialRampToValueAtTime(.0001, t + .18);
    o.connect(g).connect(actx.destination); o.start(t); o.stop(t + .2);
  });
}
async function queueCallChime(volume) {
  if (!actx) return false;
  try { if (actx.state === "suspended") await actx.resume(); } catch (e) { return false; }
  if (actx.state !== "running") return false;
  const v = Math.max(0, Math.min(1, Number(volume) || 0));
  if (!v) return false;
  // Same soft descending double-bell used by the public display.
  [{freq:783.99, at:0}, {freq:659.25, at:.205}].forEach(note => {
    [{mult:1, gain:1}, {mult:2, gain:.13}].forEach(partial => {
      const o = actx.createOscillator(), g = actx.createGain(), t = actx.currentTime + note.at;
      o.type = "sine"; o.frequency.setValueAtTime(note.freq * partial.mult, t);
      g.gain.setValueAtTime(.0001, t); g.gain.exponentialRampToValueAtTime(Math.max(.0002, .075 * v * partial.gain), t + .018); g.gain.exponentialRampToValueAtTime(.0001, t + .29);
      o.connect(g).connect(actx.destination); o.start(t); o.stop(t + .31);
    });
  });
  await new Promise(resolve => setTimeout(resolve, 535));
  return true;
}
function primeQueueSpeech(synth) {
  if (!synth || typeof SpeechSynthesisUtterance === "undefined") return;
  try {
    synth.cancel(); synth.resume();
    const primer = new SpeechSynthesisUtterance(" ");
    primer.lang = "ru-RU"; primer.volume = 0;
    synth.speak(primer);
  } catch (e) {}
}
function toast(msg, level, o) {
  o = o || {}; level = TCOL[level] ? level : "info";
  if (o.sound) ring(level === "info" || level === "ok" ? "unknown" : level);
  if (!o.nosys && CFG.system && document.hidden && level === "danger" && "Notification" in window && Notification.permission === "granted") { try { new Notification("ДВФУ Гид: опасное сообщение", {body: String(msg)}); } catch (e) {} }
  const box = $("toasts");
  while (box.children.length > 5) box.firstChild.remove();
  const el = document.createElement("div"); el.className = "toast " + level; el.style.setProperty("--c", TCOL[level]);
  const tt = document.createElement("span"); tt.className = "tt"; tt.textContent = msg; el.appendChild(tt);
  if (o.actions && o.actions.length) {
    const tx = document.createElement("div"); tx.className = "tx";
    o.actions.forEach(a => { const b = document.createElement("button"); b.type = "button"; b.textContent = a.t; b.onclick = () => { el.remove(); a.fn && a.fn(); }; tx.appendChild(b); });
    el.appendChild(tx);
  }
  el.onclick = e => { if (e.target.tagName !== "BUTTON") el.remove(); };
  box.appendChild(el); setTimeout(() => el.remove(), o.ttl || 5200);
  try { if (box.matches(":popover-open")) box.hidePopover(); box.showPopover(); } catch (e) {}
}

/* ---------------- tabs ---------------- */
const VIEWS = ["chats", "queue", "screen", "answers", "analytics", "kb", "audit", "settings"];
function show(v) {
  v = String(v || "chats").replace(/^#/, "");
  if (VIEWS.indexOf(v) < 0) v = "chats";
  view = v;
  try { if (location.hash.slice(1) !== v) location.hash = v; } catch (e) {}
  VIEWS.forEach(n => {
    const e = $("v-" + n);
    if (!e) return;
    const on = n === v;
    e.hidden = !on;
    e.style.display = on ? "" : "none";
  });
  $$("#tabs button").forEach(b => b.setAttribute("aria-selected", b.dataset.v === v ? "true" : "false"));
  try { closePanel(); } catch (e) {}
  try {
    if (v === "chats") loadConvs(true);
    else if (v === "queue") Q.open();
    else if (v === "screen") SCR.open();
    else if (v === "answers") ANS.open();
    else if (v === "analytics") AN.open();
    else if (v === "kb") KB.open();
    else if (v === "audit") AUD.open();
    else if (v === "settings") SET.open();
  } catch (err) {
    console.error("view open failed", v, err);
    const root = $(v === "queue" ? "qroot" : v === "screen" ? "sroot" : null);
    if (root) root.innerHTML = '<div class="empty">Ошибка: ' + esc(err.message || err) + '</div>';
  }
}
function bindTabs() {
  const nav = $("tabs");
  if (!nav || nav.dataset.bound) return;
  nav.dataset.bound = "1";
  nav.addEventListener("click", e => {
    const b = e.target.closest("button[data-v]");
    if (!b || !nav.contains(b)) return;
    e.preventDefault();
    show(b.dataset.v);
  });
}
bindTabs();
window.addEventListener("hashchange", () => {
  const v = location.hash.slice(1);
  if (v && v !== view) show(v);
});

/* ---------------- polling ---------------- */
let alertsCache = [];
async function tick() {
  try { await refreshStats(); } catch (e) { return; }
  try { await refreshAlerts(); } catch (e) {}
  if (view === "chats") { loadConvs(false).catch(() => {}); if (cur) pollConv(); }
  if (view === "queue") Q.tick();
}
async function slowTick() { try { await refreshStats(); } catch (e) {} if (view === "chats") loadConvs(false).catch(() => {}); }
async function refreshStats() {
  stats = await api("stats", "GET", undefined, {quiet: true});
  const av = stats.avail || {};
  const on = !!av.available, b = $("onb");
  b.classList.toggle("on", on);
  b.classList.toggle("off", !on);
  b.textContent = on ? (av.mode === "always" ? "На связи · всегда" : "На связи") : "Только бот";
  b.dataset.available = on ? "true" : "false";
  b.setAttribute("aria-label", on ? "Консультант доступен клиентам. Открыть настройки" : "Консультант сейчас недоступен. Клиентам отвечает бот. Открыть настройки");
  b.title = (av.reason_ru || "") + (av.hours ? " · рабочие часы " + av.hours : "") + "\nНажмите, чтобы изменить доступность";
  const okM = Object.values(stats.models || {}).filter(m => !m.unavailable).length;
  $("st").textContent = `v${stats.version || "10"} · KB ${stats.chunks} · моделей ${okM} · ${stats.now || ""}`;
  const cache = (stats.cache || {}).pending || 0;
  $("bCache").hidden = !cache; $("bCache").textContent = cache;
  const q = (stats.queue || {});
  $("bQ").hidden = !(q.waiting + q.pending > 0); $("bQ").textContent = q.pending ? "новые: " + q.pending : q.waiting || "";
}
async function refreshAlerts() {
  const L = await api("alerts", "GET", undefined, {quiet: true});
  alertsCache = L;
  $("belln").hidden = !L.length; if (L.length) $("belln").textContent = L.length > 99 ? "99+" : L.length;
  $("bUnr").hidden = !L.length; if (L.length) $("bUnr").textContent = L.length;
  const fresh = L.filter(a => !seenAlert.has(a.id));
  if (!primedAlerts) { L.forEach(a => seenAlert.add(a.id)); primedAlerts = true; }
  else if (fresh.length) {
    for (const a of fresh) {
      seenAlert.add(a.id);
      const lv = a.level in NAMES ? a.level : "hard";
      if (CFG.popup && CFG[lv] !== false) toast(`${NAMES[lv]} · ${a.name || channelName(a.channel) || "чат"}: ${String(a.text_ru || "Сообщение на иностранном языке — откройте чат для русской сводки.").slice(0, 160)}`, lv, {sound: true, ttl: 9000, actions: [{t: "Открыть чат", fn: () => openConv(a.conv, a.id)}, {t: "Обработано", fn: () => ack(a.id)}]});
    }
  }
  if (!$("panel").hidden && $("panel").dataset.kind === "alerts") renderAlerts();
}
function renderAlerts() {
  const p = $("panel"); p.dataset.kind = "alerts";
  p.innerHTML = `<h3>Оповещения <span class="muted" style="font-weight:400;font-size:12.5px">непроверенные сообщения</span></h3>` +
    (alertsCache.length ? alertsCache.map(a => `<div class="al" data-id="${a.id}" data-c="${a.conv}"><span class="lchip ${a.level}">${NAMES[a.level] || a.level}</span><span class="lt">${esc(String(a.text_ru || "Сообщение на иностранном языке — откройте чат для русской сводки.").slice(0, 220))}<small>${esc(a.name || channelName(a.channel))} · ${fmtT(a.ts)}${a.reason ? " · " + esc(reasonRu(a.reason)) : ""}</small></span></div>`).join("") : '<div class="empty">Нет тревожных сообщений</div>');
  p.querySelectorAll(".al").forEach(e => e.onclick = () => { openConv(+e.dataset.c, +e.dataset.id); });
}
async function ack(mid) { try { await api("level", "POST", {mid: mid, level: "handled"}); toast("Отмечено как обработанное", "ok", {}); refreshAlerts(); loadConvs(true); if (cur) pollConv(true); } catch (e) {} }
function positionPanel(kind) {
  const p = $("panel"), header = $("app").querySelector("header");
  const trigger = kind === "online" ? $("onb") : $("bell");
  if (!p || p.hidden || !header || !trigger) return;

  // The old fixed top:60px placed the panel at an arbitrary point inside the
  // toolbar. The header creates its own stacking context (backdrop-filter), so
  // the panel could be painted underneath it and its heading looked clipped.
  // Anchor it to the active trigger, lift only its top border over the toolbar,
  // and let the heading begin below the toolbar edge.
  const hr = header.getBoundingClientRect();
  const tr = trigger.getBoundingClientRect();
  const vw = Math.max(document.documentElement.clientWidth, window.innerWidth || 0);
  const vh = Math.max(document.documentElement.clientHeight, window.innerHeight || 0);
  const width = Math.min(440, Math.max(220, vw - 24));
  const left = Math.max(12, Math.min(vw - width - 12, tr.right - width));
  // The panel is portalled to <body>, so it is not clipped by the toolbar's
  // horizontal overflow or its backdrop-filter stacking context. Slightly overlap
  // the toolbar edge, but the high z-index keeps the panel painted in front.
  const top = Math.max(8, hr.bottom - 8);
  p.style.left = `${Math.round(left)}px`;
  p.style.right = "auto";
  p.style.top = `${Math.round(top)}px`;
  p.style.maxHeight = `${Math.max(120, vh - top - 12)}px`;
}
function openPanel(kind) {
  const p = $("panel");
  if (p.dataset.kind === kind && !p.hidden) { closePanel(); return; }
  if (kind === "alerts") renderAlerts(); else renderOnline();
  p.hidden = false;
  p.dataset.kind = kind;
  // Top layer: nothing on the page (chat header included) can paint over it.
  p.popover = "manual";
  try { if (!p.matches(":popover-open")) p.showPopover(); } catch (e) {}
  $("bell").setAttribute("aria-expanded", kind === "alerts" ? "true" : "false");
  $("onb").setAttribute("aria-expanded", kind === "online" ? "true" : "false");
  // Measure only after the panel becomes visible, so viewport anchoring is exact.
  positionPanel(kind);
}
function closePanel() {
  const p = $("panel");
  try { p.hidePopover(); } catch (e) {}
  p.hidden = true;
  p.dataset.kind = "";
  $("bell").setAttribute("aria-expanded", "false");
  $("onb").setAttribute("aria-expanded", "false");
}
document.addEventListener("click", e => { const p = $("panel"); if (!p.hidden && !p.contains(e.target) && !e.target.closest("#bell,#onb,#setroot")) closePanel(); });
document.addEventListener("keydown", e => {
  if (e.key !== "Escape" || $("panel").hidden) return;
  const kind = $("panel").dataset.kind;
  closePanel();
  (kind === "online" ? $("onb") : $("bell")).focus();
});
window.addEventListener("resize", () => { const p = $("panel"); if (!p.hidden) positionPanel(p.dataset.kind); }, {passive: true});
$("app").querySelector("header").addEventListener("scroll", () => { const p = $("panel"); if (!p.hidden) positionPanel(p.dataset.kind); }, {passive: true});
$("bell").onclick = () => openPanel("alerts");
function renderOnline() {
  const av = (stats && stats.avail) || {}, p = $("panel"); p.dataset.kind = "online";
  const effective = av.available
    ? "Сейчас доступен клиентам — кнопка связи видна на странице студента."
    : av.online
      ? "Переключатель включён, но сейчас вне рабочих часов. Студентам отвечает бот."
      : "Выключено. На странице студента отображается «Бот отвечает».";
  p.innerHTML = `<h3>Доступность консультанта</h3>
   <p class="muted online-state ${av.available ? "is-on" : "is-off"}" style="margin:0 0 10px;font-size:13px;white-space:normal"><b>${effective}</b><br>${esc(av.reason_ru || "")} ${av.hours ? " · рабочие часы " + esc(av.hours) : ""}</p>
   <label class="fld" style="display:block"><span class="muted" style="font-size:12.5px">Режим доступности</span><select id="omode"><option value="auto"${av.mode !== "always" ? " selected" : ""}>По рабочим часам</option><option value="always"${av.mode === "always" ? " selected" : ""}>Всегда (игнорировать рабочие часы)</option></select></label>
   <label class="fld" style="display:block;margin-top:8px"><span class="muted" style="font-size:12.5px">Заметка для сотрудников</span><input id="onote" value="${esc(av.note || "")}" maxlength="200"></label>
   <div class="btnrow"><button class="btn ${av.online ? "d" : "on"}" id="otog" type="button">${av.online ? "Выключить" : "Включить"}</button><button class="btn g" id="osave" type="button">Сохранить режим</button></div>`;
  // Read the current controls at click time: selecting «Всегда» and pressing «Включить»
  // must save that selected mode, not the previously persisted one.
  $("otog").onclick = () => setOnline(!av.online, $("omode").value, $("onote").value);
  $("osave").onclick = () => setOnline(av.online, $("omode").value, $("onote").value);
}
async function setOnline(on, mode, note) {
  const controls = [$("otog"), $("osave")].filter(Boolean);
  controls.forEach(x => x.disabled = true);
  try {
    const result = await api("online", "POST", {online: on, mode: mode || (stats.avail || {}).mode || "auto", note: note == null ? ((stats.avail || {}).note || "") : note});
    if (result.avail) stats.avail = result.avail;
    await refreshStats(); closePanel();
    const av = (stats && stats.avail) || {};
    const message = av.available ? "Консультант доступен клиентам" : av.online ? "Включено, но сейчас вне рабочих часов — клиентам отвечает бот" : "Выключено: клиентам отвечает бот";
    toast(message, av.available ? "ok" : "info", {ttl: 4500});
  } catch (e) {
    controls.forEach(x => x.disabled = false);
  }
}
$("onb").onclick = () => openPanel("online");
$("outb").onclick = async () => { try { await api("logout", "POST", {}); } catch (e) {} CSRF = ""; showLogin(); };

/* ================================================================ CHATS */
let conversationListBound = false;
let convs = [], convSig = "", cur = null, curMsgs = new Map(), curTargetMid = null, convOpenSeq = 0, filter = "all", search = "";
$$(".filters .fb").forEach(b => b.onclick = () => { filter = b.dataset.f; $$(".filters .fb").forEach(x => x.setAttribute("aria-pressed", x === b ? "true" : "false")); loadConvs(true); });
$("qsearch").oninput = () => { search = $("qsearch").value.toLowerCase().trim(); renderConvs(); };
bindConversationList();

async function loadConvs(force) {
  const flag = filter === "alerts" ? "alerts" : "";
  const L = await api("convs?flag=" + flag, "GET", undefined, {quiet: true});
  const sig = L.map(c => [c.id, c.updated, c.unread, c.status, c.sev, c.flag_n, c.missed, c.in_queue, c.control_mid, c.control_level, (c.brief || "").slice(0, 70), (c.last || "").slice(0, 40)].join(":")).join("|");
  convs = L;
  if (sig !== convSig || force) { convSig = sig; renderConvs(); }
}
function safeRender(fn) { try { fn(); } catch (e) { console.error("render failed:", fn.name, e); } }
function syncListConversation(c) {
  if (!c) return;
  const row = convs.find(x => Number(x.id) === Number(c.id));
  if (!row) return;
  row.brief = c.brief || row.brief;
  row.status = c.status || row.status;
  row.sev = c.sev || row.sev;
  row.sev_reason = c.sev_reason || row.sev_reason;
  safeRender(renderConvs);
}
function sevOf(c) { return c.sev in NAMES ? c.sev : "normal"; }
function renderConvs() {
  const box = $("clist");
  let L = convs.filter(c => {
    if (filter === "human" && c.status !== "human") return false;
    if (filter === "queue" && !c.in_queue) return false;
    if (filter === "unread" && !(c.unread > 0)) return false;
    if (filter === "alerts" && !(c.flag_n > 0)) return false;
    if (filter === "unknown" && sevOf(c) !== "unknown") return false;
    if (search && !matchesStaffSearch(search, [c.id, c.ext, c.name, c.tg_name, c.channel, c.lang, c.status, c.last, c.brief].join(" "))) return false;
    return true;
  });
  if (!L.length) { box.innerHTML = `<div class="empty">${search ? "По запросу ничего не найдено. Проверьте написание или попробуйте часть имени / сообщения." : "Чатов нет"}</div>`; return; }
  box.innerHTML = L.map(c => {
    const s = sevOf(c), fl = c.flag_n > 0;
    const cls = "ci" + (s !== "normal" ? " lvl " + s : "") + (Number(c.id) === Number(cur && cur.id) ? " sel" : "");
    const ch = channelName(c.channel);
    return `<button type="button" class="${cls}" data-id="${Number(c.id)}">
      <span class="row1"><b class="nm">${esc(c.name || ("Чат #" + c.id))}</b><span class="badges">${ch ? `<span class="tag">${esc(ch)}</span>` : ""}${c.in_queue ? '<span class="tag h">в очереди</span>' : ""}${c.status === "human" ? '<span class="tag w">у консультанта</span>' : c.status === "waiting" ? '<span class="tag w">ожидает консультанта</span>' : ""}${c.missed ? `<span class="tag w">пропущено ${c.missed}</span>` : ""}${c.unread ? `<span class="unread">${c.unread}</span>` : ""}${s !== "normal" ? `<span class="sev ${s}" title="${esc(reasonRu(c.sev_reason) || "")}">${NAMES[s]}${fl ? " " + c.flag_n : ""}</span>` : ""}</span></span>
      ${c.brief ? `<span class="brief">${esc(String(c.brief).replace(/\*\*/g, ""))}</span>` : ""}
      <small style="font-size:11px;opacity:.7">Язык: ${esc(langName(c.lang))} · ${fmtT(c.updated)}</small></button>`;
  }).join("");
  // Selection is delegated from the stable list container. This survives every
  // innerHTML refresh and always drives the conversation-scoped header directly.
  bindConversationList();
}
function bindConversationList() {
  const list = $("clist");
  if (!list || conversationListBound) return;
  conversationListBound = true;
  list.addEventListener("click", event => {
    const button = event.target && event.target.closest ? event.target.closest("button.ci[data-id]") : null;
    if (!button || !list.contains(button)) return;
    const cid = Number(button.dataset.id);
    if (!Number.isSafeInteger(cid) || cid <= 0) return;
    event.preventDefault();
    openConv(cid);
  });
}
async function openConv(cid, jumpMid) {
  if (view !== "chats") show("chats");
  const requestId = ++convOpenSeq;
  const selected = convs.find(x => Number(x.id) === Number(cid)) || null;
  // Mark the selected row and paint the header synchronously from the left-list
  // record. The summary belongs to the conversation, never to a clicked message.
  cur = selected ? Object.assign({}, selected) : {id: Number(cid), name: "Чат #" + cid, status: "bot", sev: "normal"};
  const listButton = $("clist") && $("clist").querySelector(`button.ci[data-id="${Number(cid)}"]`);
  if (listButton) $$("#clist .ci").forEach(x => x.classList.toggle("sel", x === listButton));
  curMsgs = new Map(); curTargetMid = Number(cur.control_mid || 0) || null;
  curTickets = []; curAvail = null; lastLogId = 0;
  cur.jump = jumpMid || null;
  $("log").innerHTML = '<div class="empty">Загрузка переписки…</div>';
  $("rb").hidden = false;
  renderHead(); safeRender(renderConvs); safeRender(renderSide);
  try {
    const d = await api("conv/" + cid, "GET", undefined, {quiet: true});
    // Ignore stale responses if the user selected another chat while this request was in flight.
    if (requestId !== convOpenSeq || !cur || Number(cur.id) !== Number(cid)) return;
    cur = d.conv; curMsgs = new Map(); curTargetMid = Number(cur.control_mid || 0) || null;
    curTickets = d.tickets || []; curAvail = d.avail; cur.jump = jumpMid || null;
    syncListConversation(cur);
    $("log").innerHTML = ""; lastLogId = 0;
    renderHead(); safeRender(renderConvs); safeRender(renderSide);
    addMsgs(d.msgs);
    // Refresh metadata from the conversation response; messages do not drive this header.
    renderHead();
    if (jumpMid) { const e = $("log").querySelector('[data-mid="' + jumpMid + '"]'); if (e) e.scrollIntoView({block: "center"}); else $("log").scrollTop = $("log").scrollHeight; }
    else $("log").scrollTop = $("log").scrollHeight;
    $("lg").value = cur.lang || "";
    if (window.innerWidth < 900) document.body.classList.add("mobchat");
  } catch (e) {
    if (requestId === convOpenSeq) $("log").innerHTML = '<div class="empty">Не удалось загрузить переписку</div>';
  }
}
let curTickets = [], curAvail = null, lastLogId = 0;
async function pollConv(force) {
  if (!cur) return;
  const cid = Number(cur.id);
  const selectionAtStart = convOpenSeq;
  try {
    const d = await api("conv/" + cid, "GET", undefined, {quiet: true});
    // A poll started for the previous chat must never replace the newly selected chat.
    if (!cur || Number(cur.id) !== cid || selectionAtStart !== convOpenSeq) return;
    const before = lastLogId;
    const changed = d.msgs.length && d.msgs[d.msgs.length - 1].id > lastLogId;
    if (!changed && !force && JSON.stringify(d.conv) === JSON.stringify(cur) && JSON.stringify(d.tickets || []) === JSON.stringify(curTickets)) return;
    cur = d.conv; curTargetMid = Number(cur.control_mid || 0) || null; curTickets = d.tickets || []; curAvail = d.avail;
    syncListConversation(cur);
    const log = $("log");
    if (force) {
      const oldTop = log.scrollTop;
      const wasNearBottom = log.scrollHeight - log.scrollTop - log.clientHeight < 280;
      log.innerHTML = ""; curMsgs.clear(); lastLogId = 0;
      addMsgs(d.msgs);
      // Always restore position: stay at bottom if user was near it (after send/reply),
      // otherwise keep previous scroll offset so the chat does not jump to the top.
      if (wasNearBottom) log.scrollTop = log.scrollHeight;
      else log.scrollTop = Math.min(oldTop, Math.max(0, log.scrollHeight - log.clientHeight));
    } else addMsgs(d.msgs);
    renderHead(); safeRender(renderSide);
    if (changed && before && cur.status === "human" && false) ring("unknown");
  } catch (e) {}
}
function getTargetMessage() {
  if (!cur) return null;
  const id = Number(cur.control_mid || curTargetMid || 0);
  if (id) {
    const loaded = curMsgs.get(id);
    if (loaded) return loaded;
    return {id, role: "user", level: cur.control_level || cur.sev || "normal", reviewed: !!cur.control_reviewed};
  }
  // Backward-compatible fallback for old servers: choose a stable chat-level target,
  // never whichever message was most recently clicked.
  const messages = Array.from(curMsgs.values()).filter(m => m.role === "user").sort((a, b) => a.id - b.id);
  const target = [...messages].reverse().find(m => ["danger", "hard", "unknown"].includes(m.level) && !m.reviewed) || messages[messages.length - 1] || null;
  return target;
}
function summaryText(c) {
  const raw = String((c && (c.brief || c.summary || c.last)) || "").replace(/\s+/g, " ").trim();
  if (!raw) return "Краткое содержание пока не сформировано";
  if (!isRussianAdminText(raw)) return "Иноязычное сообщение — русская сводка загружается.";
  return raw.length > 320 ? raw.slice(0, 317) + "…" : raw;
}
function convStatusLabel(c) {
  if (!c) return "—";
  if (c.status === "human") return "У консультанта";
  if (c.status === "waiting") return "Ожидает консультанта";
  if (c.status === "closed") return "Завершён";
  return "Отвечает бот";
}
function renderHead() {
  const box = $("ab");
  const c = cur;
  if (!box) return;
  if (!c) {
    box.innerHTML = '<div class="chat-summary-empty"><b>Сводка чата</b><span>Выберите чат слева — здесь появятся его данные, краткое содержание и управление статусом.</span></div>';
    box.dataset.chatId = "";
    return;
  }

  const target = getTargetMessage();
  const lv = NAMES[c.control_level] ? c.control_level : (NAMES[c.sev] ? c.sev : (target && NAMES[target.level] ? target.level : "normal"));
  const isAlert = ["danger", "hard", "unknown"].includes(lv);
  const reviewed = !!(target && target.reviewed);
  const summary = summaryText(c); // Always the selected conversation's summary, never a clicked message.
  const channel = channelName(c.channel);
  const lang = c.lang ? langName(c.lang) : "—";
  const updated = c.updated ? fmtT(c.updated) : "—";
  const contact = c.phone || c.tg_name || "";
  const actions = isAlert
    ? (reviewed
        ? '<button type="button" class="summary-reopen" data-summary-action="reopen">Вернуть в активные</button>'
        : '<button type="button" class="summary-false" data-summary-action="false">Ложная тревога</button><button type="button" class="summary-done" data-summary-action="handled">Обработано</button>')
    : "";

  box.dataset.chatId = String(c.id);
  box.innerHTML = `
    <section class="chat-summary-card ${lv}" data-chat-id="${Number(c.id) || 0}">
      <div class="chat-summary-main">
        <div class="chat-summary-identity">
          <b class="chat-summary-name">${esc(c.name || ("Чат #" + c.id))}</b>
          <span class="chat-summary-id">#${esc(c.id)}</span>
          <span class="chat-summary-state ${esc(c.status || "bot")}">${esc(convStatusLabel(c))}</span>
        </div>
        <div class="chat-summary-meta">
          <span><i>Канал</i> ${esc(channel)}</span>
          <span><i>Язык</i> ${esc(lang)}</span>
          <span><i>Активность</i> ${esc(updated)}</span>
          ${contact ? `<span><i>Контакт</i> ${esc(contact)}</span>` : ""}
        </div>
        <div class="chat-summary-brief"><b>Краткое содержание</b><span title="${esc(summary)}">${esc(summary)}</span></div>
      </div>
      <div class="chat-summary-actions">
        <label class="summary-level"><span>Уровень</span><select id="summaryLevel" aria-label="Изменить уровень выбранного чата">${LV.map(x => `<option value="${x}"${x === lv ? " selected" : ""}>${NAMES[x]}</option>`).join("")}</select></label>
        ${actions}
      </div>
    </section>`;

  const select = $("summaryLevel");
  if (select && target) select.onchange = () => setLevel(target, select.value);
  if (select && !target) select.disabled = true;
  box.querySelectorAll("[data-summary-action]").forEach(btn => btn.onclick = () => {
    const action = btn.dataset.summaryAction;
    if (action === "false" && !confirm("Снять тревогу и отметить активное сообщение этого чата как ложное срабатывание?")) return;
    if (target) setLevel(target, action === "false" ? "normal" : action === "handled" ? "handled" : "reopen");
  });
}

function addMsgs(ms) {
  const log = $("log");
  let added = false;
  const inserted = [];
  for (const m of ms) {
    if (m.id <= lastLogId) { curMsgs.set(m.id, m); continue; }
    // Position pings (ahead/next) are stored as queue_silent and must not clutter the staff chat.
    if (m.role === "queue_silent") { curMsgs.set(m.id, m); lastLogId = m.id; continue; }
    const el = renderMsg(m); log.appendChild(el); curMsgs.set(m.id, m); lastLogId = m.id; added = true; inserted.push(m);
  }
  if (added) { const near = log.scrollHeight - log.scrollTop - log.clientHeight < 280; if (near) log.scrollTop = log.scrollHeight; }
  if (inserted.length && $("auto").checked) autoTranslateMessages(inserted);
}
function safeMarkdown(s) {
  let x = esc(s);
  x = x.replace(/\[([^\]]+)\]\((https?:\/\/[^\s)]+)\)/g, '<a href="$2" target="_blank" rel="noopener noreferrer">$1</a>');
  x = x.replace(/\*\*(.+?)\*\*/gs, "<strong>$1</strong>").replace(/(^|[^*])\*(?!\s)(.+?)(?<!\s)\*(?!\*)/gs, "$1<em>$2</em>").replace(/`([^`]+)`/g, "<code>$1</code>");
  return x;
}
function renderMsg(m) {
  const el = document.createElement("div");
  const isAlert = m.role === "user" && ["danger", "hard", "unknown"].includes(m.level);
  const lv = isAlert ? m.level : "";
  const rev = m.reviewed ? " rev" : "";
  el.className = "m " + m.role + (isAlert ? " lv " + lv + rev : "");
  el.dataset.mid = m.id;
  el.style.setProperty("--c", "var(--l-" + (lv || "normal") + ")");
  const who = m.role === "user" ? "Студент" : m.role === "staff" ? "Консультант" : m.role === "queue" ? "Очередь" : "Бот";
  let h = `<small>${who} · ${fmtT(m.ts)}${m.orig ? " · оригинал на русском ниже" : ""}</small>`;
  h += `<div class="txt" dir="auto">${safeMarkdown(m.text)}</div>`;
  if (m.orig && m.role === "staff") h += `<div class="trans" dir="auto">${esc(m.orig)}</div>`;
  const acts = [];
  if (m.role === "staff" || m.role === "bot") acts.push(`<button type="button" data-a="edit">Изменить</button><button type="button" data-a="del">Удалить</button>`);
  if (needsAdminRussian(m.text) && !(m.role === "staff" && m.orig)) acts.push(`<button type="button" data-a="tr">Перевести на русский</button>`);
  if (m.fb != null) acts.push(`<span class="muted" style="font-size:13px">${m.fb_kind === "rating" ? "Оценка: " + m.fb + "/5" : (m.fb > 0 ? "👍" : "👎")}</span>`);
  if (acts.length) h += `<div class="act">${acts.join("")}</div>`;
  el.innerHTML = h;
  el.querySelectorAll("[data-a]").forEach(b => b.onclick = () => msgAction(m, b.dataset.a, el));
  if (m.orig && m.role === "staff") {
    // The staff-original field is already the Russian source; keep it instead of creating a duplicate translation.
  } else if ((m.translated && isRussianAdminText(m.translated)) || ($("auto").checked && m.ru && isRussianAdminText(m.ru) && needsAdminRussian(m.text))) {
    m.translated = (m.translated && isRussianAdminText(m.translated)) ? m.translated : m.ru;
    if (m.translated) showTr(el, m.translated);
  }
  return el;
}

function showTr(el, txt) {
  let t = el.querySelector(".trans"); if (!t) { t = document.createElement("div"); t.className = "trans"; t.dir = "auto"; t.lang = "ru"; el.querySelector(".act").before(t); }
  t.textContent = txt;
}
async function msgAction(m, a, el) {
  if (a === "tr") {
    const t = el.querySelector(".trans");
    if (m.translated && t) { t.remove(); m.translated = ""; return; }
    if (m.ru && isRussianAdminText(m.ru) && needsAdminRussian(m.text)) { showTr(el, m.ru); m.translated = m.ru; return; }
    try { const r = await api("translate", "POST", {mid: m.id}); showTr(el, r.text); m.translated = r.text; m.ru = r.text; } catch (e) {}
  } else if (a === "edit") {
    const n = prompt("Изменить текст сообщения:", m.text); if (n == null) return;
    try { const r = await api("msg/edit", "POST", {mid: m.id, text: n}); toast(r.synced ? "Сохранено" : "Сохранено в панели (в Telegram не отправлено)", r.synced ? "ok" : "info", {}); pollConv(true); } catch (e) {}
  } else if (a === "del") {
    if (!confirm("Удалить сообщение?")) return;
    try { await api("msg/delete", "POST", {mid: m.id}); el.remove(); toast("Удалено", "ok", {}); if (curTargetMid === m.id) { curTargetMid = null; renderHead(); } } catch (e) {}
  }
}

async function setLevel(m, level) {
  try {
    if (!m || !m.id || !cur) return;
    const chatId = Number(cur.id);
    curTargetMid = Number(m.id);
    await api("level", "POST", {mid: m.id, level: level === "handled" ? "handled" : level});
    const msg = level === "normal" ? "Ложная тревога снята" : level === "handled" ? "Отмечено как обработанное" : level === "reopen" ? "Тревога снова активна" : "Уровень обновлён: " + (NAMES[level] || level);
    toast(msg, "ok", {});
    await refreshAlerts();
    if (cur && Number(cur.id) === chatId) await pollConv(true);
    await loadConvs(true);
  } catch (e) {}
}
function canTranslateToAdminRussian(m) {
  return !!m && ["user", "bot", "staff"].includes(m.role) && !(m.role === "staff" && m.orig) && needsAdminRussian(m.text);
}
async function autoTranslateMessages(messages) {
  if (!$("auto").checked) return;
  const pending = [];
  for (const m of messages || []) {
    if (!canTranslateToAdminRussian(m)) continue;
    const el = $("log").querySelector(`[data-mid="${Number(m.id)}"]`);
    if (!el) continue;
    if (m.ru && isRussianAdminText(m.ru)) {
      m.translated = m.ru;
      showTr(el, m.ru);
    } else if (!m.translated && !m.__tr) {
      m.__tr = 1;
      pending.push(m);
    }
  }
  // Avoid one model request per message: translate up to 25 texts in one request.
  for (let i = 0; i < pending.length; i += 25) {
    const batch = pending.slice(i, i + 25);
    try {
      const response = await api("translate/batch", "POST", {mids: batch.map(m => m.id)}, {quiet:true});
      const translated = new Map((response.items || []).map(x => [Number(x.id), x.text]));
      for (const m of batch) {
        const text = translated.get(Number(m.id));
        const el = $("log").querySelector(`[data-mid="${Number(m.id)}"]`);
        if (text && isRussianAdminText(text) && el && $("auto").checked) {
          m.ru = text; m.translated = text; showTr(el, text);
        } else if (!text && el && $("auto").checked) {
          // Never leave the admin with unexplained foreign-only content when translation is unavailable.
          showTr(el, "Перевод на русский временно недоступен. Оригинал сообщения сохранён.");
        }
        m.__tr = 0;
      }
    } catch (e) {
      for (const m of batch) m.__tr = 0;
    }
  }
}

function renderSide() {
  const c = cur; if (!c) { $("side").innerHTML = ""; return; }
  let prof = {}; try { prof = JSON.parse(c.profile || "{}"); } catch (e) {}
  let prefs = {}; try { prefs = JSON.parse(c.pref || "{}"); } catch (e) {}
  const kv = (k, v) => `<div class="it"><span class="muted">${esc(k)}: </span>${esc(v == null || v === "" ? "—" : v)}</div>`;
  const status = c.status === "human" ? "У консультанта" : c.status === "waiting" ? "Ожидает консультанта" : c.status === "closed" ? "Завершён" : "Отвечает бот";
  const profileRows = Object.keys(prof).length
    ? Object.entries(prof).map(([k, v]) => kv(profileLabel(k), profileValue(k, typeof v === "object" ? JSON.stringify(v) : v))).join("")
    : '<div class="it muted">Нет данных</div>';
  const tickets = curTickets.length ? curTickets.map(t => `<div class="it"><b>${esc(t.display_no || t.no)}</b> · ${fmtDay(Date.parse(t.qdate) / 1000)} · ${esc(queueStatusRu[t.status] || "Статус уточняется")}${t.priority === "urgent" ? " · срочно" : ""} <a href="#" data-qt="${Number(t.id)}">Открыть запись</a></div>`).join("") : '<div class="it muted">Нет записей</div>';
  $("side").innerHTML = `<h3>Студент</h3>${kv("Имя", c.name)}${kv("Канал", channelName(c.channel))}${kv("Язык общения", c.lang ? langName(c.lang) : "")}${kv("Статус", status)}${kv("Уровень обращения", (NAMES[sevOf(c)] || "Обычное") + (reasonRu(c.sev_reason) ? " · " + reasonRu(c.sev_reason) : ""))}${kv("Оценка студента", (function(){const rs=Array.from(curMsgs.values()).filter(m=>m.fb_kind==="rating").map(m=>m.fb).filter(v=>v>=1&&v<=5);return rs.length?rs[rs.length-1]+"/5 ("+rs.length+")":"—";})())}${kv("Создан", fmtDay(c.created))}
    <h3>Профиль студента</h3>${profileRows}
    <h3>Консультант</h3>${kv("На связи", (curAvail || {}).available ? "Да" : "Нет")}${kv("Причина", (curAvail || {}).reason_ru || "—")}
    <h3>Записи в очередь</h3>${tickets}`;
  $("side").querySelectorAll("[data-qt]").forEach(a => a.onclick = e => { e.preventDefault(); show("queue"); Q.open({tid: +a.dataset.qt}); });
}

/* reply bar */
const TPLS = ["Здравствуйте! Я консультант отдела по работе с иностранными студентами. Чем могу помочь?", "Пожалуйста, напишите ваше имя, группу и подробности вопроса.", "Пожалуйста, подойдите в кабинет E745 с паспортом.", "Пожалуйста, подойдите в кабинет E744 (офис визы и регистрации) с паспортом.", "Ваш вопрос передан специалисту, ответим в ближайшее время."];
$("tpl").innerHTML = '<option value="">Шаблоны…</option>' + TPLS.map(t => `<option>${esc(t)}</option>`).join("");
$("tpl").onchange = () => { if ($("tpl").value) { $("msg").value = $("tpl").value; $("tpl").value = ""; } };
function fillLangs() {
  const sel = $("lg"); if (!sel) return;
  const cur_ = sel.value;
  sel.innerHTML = '<option value="">Автоопределение</option>' + langs.map(l => `<option value="${l.code}">${esc(l.ru)}</option>`).join("");
  sel.value = cur_ || (cur && cur.lang) || "";
}
$("msg").addEventListener("keydown", e => { if (e.key === "Enter" && !e.shiftKey && !e.isComposing) { e.preventDefault(); sendReply(); } });
$("sendb").onclick = sendReply;
$("auto").addEventListener("change", () => {
  if (!cur) return;
  for (const m of curMsgs.values()) {
    const el = $("log").querySelector(`[data-mid="${Number(m.id)}"]`);
    if (!el || (m.role === "staff" && m.orig)) continue;
    if ($("auto").checked) {
      if (m.ru && isRussianAdminText(m.ru) && needsAdminRussian(m.text)) { m.translated = m.ru; showTr(el, m.ru); }
    } else {
      const tr = el.querySelector(".trans"); if (tr && !(m.role === "staff" && m.orig)) tr.remove();
      m.translated = ""; m.__tr = 0;
    }
  }
  if ($("auto").checked) autoTranslateMessages(Array.from(curMsgs.values()));
});
let pv = null;
$("trb").onclick = () => preview();
async function preview() {
  const text = $("msg").value.trim(); if (!text || !cur) return null;
  const lg = $("lg").value || cur.lang || "en";
  if (lg === "ru") { toast("Студент пишет на русском — перевод не нужен", "info", {ttl: 2500}); return null; }
  try {
    const r = await api("preview", "POST", {id: cur.id, text: text, lang: lg});
    pv = {orig: text, text: r.text}; $("pv").hidden = false; $("pvnote").textContent = "Перевод на " + langName(r.lang) + " (можно поправить перед отправкой):"; $("pvtx").value = r.text; $("pvback").textContent = r.back && r.back !== r.text ? "Обратный перевод: " + r.back : "";
    return pv;
  } catch (e) { return null; }
}
async function sendReply() {
  if (!cur) return;
  let text = $("msg").value.trim(), orig = "";
  if (!text) return;
  const lg = $("lg").value || cur.lang || "en";
  if ($("trout").checked && lg !== "ru") {
    const p = await preview(); if (!p) return;
    text = $("pvtx").value.trim() || p.text; orig = p.orig;
  }
  $("sendb").disabled = true;
  try {
    await api("reply", "POST", {id: cur.id, text: text, orig: orig});
    $("msg").value = ""; $("pv").hidden = true; pv = null; $("pvtx").value = "";
    toast("Отправлено", "ok", {ttl: 2200, nosys: true}); await pollConv(true); loadConvs(true); renderSide();
  } finally { $("sendb").disabled = false; }
}
$("msg").addEventListener("input", () => { $("trb").hidden = !$("msg").value.trim(); $("trb").textContent = "Перевести на " + langName($("lg").value || (cur && cur.lang) || "en"); });
$("learnb").onclick = async () => { if (!cur) return; try { await api("learn", "POST", {id: cur.id}); toast("Сохранено в базу знаний (staff_verified.md)", "ok", {}); } catch (e) {} };
$("closeb").onclick = async () => { if (!cur || !confirm("Вернуть диалог боту?")) return; try { await api("close", "POST", {id: cur.id}); toast("Диалог возвращён боту", "ok", {}); pollConv(true); loadConvs(true); renderSide(); } catch (e) {} };
$("delb").onclick = async () => { if (!cur || !confirm("Удалить чат со всеми сообщениями? Действие необратимо.")) return; const id = cur.id; try { await api("conv/delete", "POST", {id: id}); cur = null; $("log").innerHTML = '<div class="empty">Выберите чат слева</div>'; $("rb").hidden = true; $("ab").innerHTML = ""; $("side").innerHTML = ""; loadConvs(true); toast("Чат удалён", "ok", {}); } catch (e) {} };

/* ================================================================ QUEUE */
const Q = {
  date: "", data: null, sig: "", desk: 1, busy: false, searchQuery: "",
  async open(o) {
    o = o || {};
    // empty date = the server's "today" (office time zone, not the browser's UTC day)
    $("qroot").innerHTML = '<div class="empty">Загрузка…</div>';
    await this.load(o.tid);
  },
  async load(tid) {
    try {
      this.data = await api("queue?date=" + encodeURIComponent(this.date), "GET", undefined, {quiet: true});
      this.date = this.data.date; this.desk = Math.min(this.desk || 1, this.data.settings.desks || 1);
      this.sig = sigOf(this.data); this.render();
      if (tid) this.modal(tid);
    } catch (e) { $("qroot").innerHTML = '<div class="empty">Не удалось загрузить очередь</div>'; }
  },
  async tick() {
    if (!this.data || $("dlg").open) return;
    try {
      const d = await api("queue?date=" + encodeURIComponent(this.date), "GET", undefined, {quiet: true});
      const s = sigOf(d); this.data = d;
      if (s !== this.sig) { this.sig = s; this.render(); }
    } catch (e) {}
  },
  go(day) {
    const d = new Date(this.date + "T00:00:00Z");
    if (day === 0) { this.date = ""; return this.load(); }
    d.setUTCDate(d.getUTCDate() + day);
    this.date = d.toISOString().slice(0, 10); this.load();
  },
  async act(id, action, extra) {
    if (this.busy) return null;
    this.busy = true;
    try {
      const r = await api("queue/action", "POST", Object.assign({id: id, action: action, desk: this.desk}, extra || {}));
      await this.load(); return r;
    } catch (e) { return null; } finally { this.busy = false; }
  },
  render() {
    const D = this.data; if (!D) return;
    const st = D.settings, c = D.counts || {};
    const dayRu = new Date(D.date + "T00:00:00Z").toLocaleDateString("ru-RU", {weekday: "long", day: "numeric", month: "long", year: "numeric", timeZone: "UTC"});
    const desks = Math.max(1, st.desks || 1);
    let h = `<div class="qhead">
      <div class="date"><button class="btn g" type="button" data-d="-1" aria-label="Предыдущий день">‹</button><input type="date" id="qdate" value="${D.date}"><button class="btn g" type="button" data-d="0">Сегодня</button><button class="btn g" type="button" data-d="1" aria-label="Следующий день">›</button></div>
      <span class="muted" style="text-transform:capitalize">${esc(dayRu)}${D.is_today ? " · сегодня" : ""}</span>
      <div class="sp"></div>
      <span class="muted">Код дня: <span class="code" style="font-size:16px">${esc(D.code)}</span></span>
    </div>
    <div class="deskbar">
      <button class="btn" id="qnext" type="button">▶ Вызвать следующего</button>
      <label class="muted" style="font-size:13px">окно <select id="qdesk">${Array.from({length: desks}, (_, i) => `<option value="${i + 1}"${i + 1 === this.desk ? " selected" : ""}>${i + 1}</option>`).join("")}</select></label>
      <button class="btn g" id="qadd" type="button">+ Добавить студента</button>
      <button class="btn g" id="qexp" type="button">Экспорт CSV</button>
      <button class="btn g" id="qset" type="button">⚙ Настройки очереди</button>
      <div class="sp"></div>
      <a class="btn g" href="/display" target="_blank" rel="noopener">🖥 Экран для ТВ</a>
      <a class="btn g" href="/qr" target="_blank" rel="noopener">🔳 QR на печать</a>
      <a class="btn g" href="/queue" target="_blank" rel="noopener">Отдельная страница очереди</a>
    </div>
    <div class="qcards">
      <div class="qc"><b>${c.total || 0}</b><span>записано на день</span></div>
      <div class="qc"><b>${c.waiting || 0}</b><span>ожидают</span></div>
      <div class="qc urg"><b>${c.urgent || 0}</b><span>срочные</span></div>
      <div class="qc"><b>${c.called || 0}</b><span>вызваны / на приёме</span></div>
      <div class="qc"><b>${c.done || 0}</b><span>обслужены</span></div>
      <div class="qc"><b>${c.noshow || 0}</b><span>не пришли / перенесены</span></div>
      <div class="qc"><b>${c.capacity ? (c.total || 0) + " / " + c.capacity : (c.total || 0)}</b><span>вместимость дня</span></div>
    </div>`;
    h += `<div class="queue-findbar">
      <label for="qticket-search">Поиск по студентам</label>
      <input id="qticket-search" type="search" value="${esc(this.searchQuery)}" placeholder="ФИО, номер талона, паспорт, телефон, e-mail, группа…" autocomplete="off">
      <span class="muted" id="qsearch-count" aria-live="polite"></span>
      <button class="btn g" type="button" id="qsearch-clear">Очистить</button>
    </div><div id="qresults" aria-live="polite"></div>`;
    $("qroot").innerHTML = h;
    $("qroot").querySelectorAll("[data-d]").forEach(b => b.onclick = () => this.go(+b.dataset.d));
    $("qdate").onchange = e => { this.date = e.target.value || this.date; this.load(); };
    $("qdesk").onchange = e => { this.desk = +e.target.value; };
    $("qnext").onclick = () => this.callNext();
    $("qadd").onclick = () => this.addModal();
    $("qexp").onclick = () => { location.href = "/admin/api/queue/export?date=" + encodeURIComponent(this.date); };
    $("qset").onclick = () => this.settingsModal();
    const searchInput = $("qticket-search");
    searchInput.oninput = () => { this.searchQuery = searchInput.value; this.renderResults(); };
    $("qsearch-clear").onclick = () => { this.searchQuery = ""; searchInput.value = ""; this.renderResults(); searchInput.focus(); };
    this.renderResults();
  },
  ticketMatches(t, query) {
    const f = t.fields || {};
    const searchable = [t.id, t.no, t.display_no, t.name, t.ext, t.phone, t.email, t.note,
      t.channel, t.status_ru, t.qdate, f.passport, f.birth_date, f.country, f.student_id,
      f.group, f.purpose, f.arrival, f.visa_until, f.registration_until, f.telegram_user_id,
      f.telegram_chat_id, f.telegram_username, f.telegram_name, ...(Array.isArray(f.tags) ? f.tags : [])].join(" ");
    return matchesStaffSearch(query, searchable);
  },
  renderResults() {
    const D = this.data; if (!D || !$("qresults")) return;
    const all = D.tickets || [];
    const visible = all.filter(t => this.ticketMatches(t, this.searchQuery));
    const P = visible.filter(t => t.status === "pending");
    const T = visible.filter(t => t.status !== "pending");
    const count = $("qsearch-count");
    if (count) count.textContent = this.searchQuery ? `Найдено: ${visible.length} из ${all.length}` : `Всего заявок: ${all.length}`;
    let html = "";
    if (P.length) html += `<section class="pend" aria-label="Заявки на проверку"><h3>Ждут проверки <span class="badge">${P.length}</span></h3>
      <p>Студент отсканировал QR. Проверьте документы и выдайте номер.</p>` + P.map(t => { const f = t.fields || {}; return `<div class="preq">
        <div class="who"><b>${esc(t.name)}</b><small>${fmtT(t.created)} · ${t.channel === "telegram" ? "Telegram" : "сайт"} · ${esc(LANG_NATIVE[t.lang] || "Не определён")} · дата визита ${esc(t.qdate || "—")}</small>
        ${t.channel === "telegram" ? `<small>Аккаунт ID: ${esc(f.telegram_user_id || t.ext || "—")} · Чат ID: ${esc(f.telegram_chat_id || t.ext || "—")}${f.telegram_username ? ` · @${esc(f.telegram_username)}` : ""}</small><small>${esc(f.telegram_name || "")}</small>` : ""}</div>
        ${t.channel === "telegram" ? `<button type="button" class="btn g" data-act="chat" data-id="${t.id}">Открыть чат</button>` : ""}
        <button type="button" class="btn" data-act="review" data-id="${t.id}">Проверить и добавить</button>
        <button type="button" class="btn dngr" data-act="reject" data-id="${t.id}">Отклонить</button></div>`; }).join("") + `</section>`;
    html += T.length ? `<div class="queue-table-wrap"><table class="qtbl"><thead><tr><th>№</th><th>Студент</th><th>Дата</th><th>Статус</th><th>Приоритет</th><th class="hide-m">Контакты</th><th>Действия</th></tr></thead><tbody>` + T.map(t => this.row(t)).join("") + `</tbody></table></div>`
      : (!P.length ? `<div class="panel empty">${this.searchQuery ? "По этому запросу студенты не найдены. Проверьте номер, фамилию или часть контактных данных." : "На этот день ещё никто не записан. Покажите студентам QR-код (страница «Экран и QR»)."}</div>` : "");
    $("qresults").innerHTML = html;
    $("qresults").querySelectorAll("[data-act]").forEach(b => b.onclick = () => this.rowAct(b.dataset.act, +b.dataset.id, b));
  },
  row(t) {
    const f = t.fields || {}; const tags = (f.tags || []);
    const contact = [t.phone, t.email].filter(Boolean).join(" · ");
    const data = [f.country, f.passport ? "паспорт " + f.passport : "", f.purpose, f.group].filter(Boolean).join(" · ");
    const pos = t.status === "waiting" && t.ahead != null ? `<span class="muted" style="font-size:12px"> · впереди ${t.ahead}</span>` : "";
    const desk = t.desk && (t.status === "called" || t.status === "serving") ? `<span class="muted" style="font-size:12px"> · окно ${t.desk}</span>` : "";
    let acts = `<button type="button" data-act="open" data-id="${t.id}">Открыть</button><button type="button" data-act="edit" data-id="${t.id}">Изменить</button>`;
    if (t.status === "waiting") acts += `<button type="button" class="primary" data-act="call" data-id="${t.id}">Вызвать</button><button type="button" data-act="up" data-id="${t.id}" title="Выше">↑ Выше</button><button type="button" data-act="down" data-id="${t.id}" title="Ниже">↓ Ниже</button>`;
    // "Начать приём" removed: finish is available immediately after call, in a distinct success color.
    if (t.status === "serving" || t.status === "called") acts += `<button type="button" class="ok" data-act="finish" data-id="${t.id}">Завершить</button>`;
    if (t.status === "called" || t.status === "serving") acts += `<button type="button" class="dngr" data-act="noshow" data-id="${t.id}">Не пришёл</button>`;
    if (["pending", "waiting", "called", "serving"].includes(t.status)) acts += `<button type="button" class="dngr" data-act="cancel" data-id="${t.id}">Убрать из очереди</button>`;
    const overdue = (t.status === "called" || t.status === "serving") && t.called_at && (Date.now() / 1000 - t.called_at > 5 * 60);
    return `<tr class="${t.priority === "urgent" ? "urg" : ""} ${t.status === "no_show" || t.status === "reissued" || t.status === "cancelled" ? "noshow" : ""} ${t.status === "done" ? "done" : ""} ${overdue ? "overdue" : ""}">
      <td class="no" data-label="№">${esc(t.display_no || t.no)}</td>
      <td data-label="Студент"><div class="nm">${esc(t.name)}</div><div class="muted q-student-meta">${esc(data)}</div>${tags.length ? `<div class="tags">${tags.map(x => `<span class="tag t">${esc(x)}</span>`).join("")}</div>` : ""}${t.note ? `<div class="muted q-student-meta">✎ ${esc(t.note.slice(0, 120))}</div>` : ""}${overdue ? '<div class="overdue-hint">⚠ Более 5 мин без завершения</div>' : ""}</td>
      <td data-label="Дата">${esc(t.qdate || "—")}</td>
      <td data-label="Статус"><span class="st ${esc(t.status)}${overdue ? " overdue" : ""}">${esc(t.status_ru)}${overdue ? " · просрочен" : ""}</span>${pos}${desk}</td>
      <td data-label="Приоритет">${t.priority === "urgent" ? '<span class="prio urgent">срочно</span>' : '<span class="prio">обычная</span>'}${t.noshow_count ? `<div class="muted" style="font-size:11.5px">не пришёл раз: ${t.noshow_count}</div>` : ""}</td>
      <td class="hide-m" data-label="Контакты">${esc(contact || "—")}</td>
      <td data-label="Действия"><div class="acts">${acts}</div></td></tr>`;
  },
  async rowAct(a, id, btn) {
    if (a === "chat") { const t = (this.data.tickets || []).find(x => x.id === id); if (t && t.conv) return openConv(+t.conv); }
    if (a === "open" || a === "edit") return this.modal(id);
    if (a === "cancel") { const t = (this.data.tickets || []).find(x => x.id === id); if (!confirm(`Убрать ${t ? t.name : "студента"} из очереди? История останется в системе.`)) return; const r = await this.act(id, "cancel"); if (r) { toast("Убрано из активной очереди; запись сохранена в истории", "ok", {ttl: 4000}); await this.load(); } return; }
    if (a === "review") return this.reviewModal(id);
    if (a === "reject") return this.reject(id);
    if (a === "noshow") { const t = (this.data.tickets || []).find(x => x.id === id); if (!confirm(`Отметить «не пришёл»: ${t ? t.name + " (" + (t.display_no || t.no) + ")" : id}?\nСтуденту придёт сообщение с предложением нового времени (кроме срочных).`)) return; }
    let r = null;
    if (a === "call") r = await this.act(id, "call");
    else if (a === "serve") r = await this.act(id, "serve");
    else if (a === "finish") r = await this.act(id, "finish");
    else if (a === "noshow") r = await this.act(id, "noshow");
    else if (a === "up") r = await this.act(id, "move", {where: "up"});
    else if (a === "down") r = await this.act(id, "move", {where: "down"});
    if (!r) return;
    const t = r.ticket || {};
    if (a === "call") toast(`Вызван ${t.display_no || t.no} к окну ${t.desk || this.desk}. Объявление показано на экране.`, "ok", {ttl: 4000});
    else if (a === "noshow") toast(`Отмечено «не пришёл» ${t.display_no || t.no}. Студенту отправлено сообщение.`, "info", {ttl: 5000});
    else if (a === "serve") toast(`Начат приём ${t.display_no || t.no}`, "ok", {ttl: 3000});
    else if (a === "finish") toast(`Приём ${t.display_no || t.no} завершён`, "ok", {ttl: 3000});
  },
  async reject(id) {
    const reason = prompt("Отклонить заявку? Можно указать причину — студент её увидит.", "");
    if (reason === null) return;
    try { await api("queue/approve", "POST", {id: id, reject: true, reason: reason}); toast("Заявка отклонена", "info", {ttl: 3000}); } catch (e) {}
    if ($("dlg").open) $("dlg").close();
    this.load();
  },
  reviewModal(id) {
    const t = (this.data.tickets || []).find(x => x.id === id); if (!t) return;
    const f = t.fields || {}, dlg = $("dlg");
    dlg.innerHTML = `<h2>Проверка заявки <span class="sp"></span><button class="btn g sm" type="button" id="vclose">Закрыть</button></h2>
      <div class="fld"><label class="wide">ФИО (как в паспорте, по-русски)<input id="vname" value="${esc(t.name)}" maxlength="100"></label>
      <label>Язык<select id="vlang">${this.langSel(t.lang)}</select></label><label>Дата визита<input id="vdate" type="date" value="${esc(t.qdate)}" min="${esc(this.data.today || t.qdate)}"></label>
      <label>Приоритет<select id="vprio"><option value="normal">обычная</option><option value="urgent">срочная</option></select></label>
      <label>Телефон<input id="vphone" value="${esc(t.phone || f.phone || "")}" maxlength="40"></label>
      <label>E-mail<input id="vemail" value="${esc(t.email || f.email || "")}" maxlength="80"></label>
      ${this.fieldsHtml(f, ["passport", "birth_date", "country", "student_id", "group", "purpose", "arrival", "visa_until", "registration_until"])}
      <label class="wide">Комментарий<input id="vnote" maxlength="300" value="${esc(t.note || "")}"></label>
      <label class="chk wide"><input type="checkbox" id="vok"> Личность и документы проверены</label></div>
      <p class="ferr" id="verr" role="alert"></p>
      <div class="btnrow"><button class="btn" type="button" id="vadd">Подтвердить и выдать номер</button><button class="btn g" type="button" id="vrej">Отклонить</button></div>`;
    dlg.showModal(); $("vclose").onclick = () => dlg.close();
    $("vrej").onclick = () => this.reject(id);
    $("vadd").onclick = async () => {
      const err = $("verr"); err.textContent = "";
      if (!$("vok").checked) { err.textContent = "Отметьте, что личность и документы проверены."; return; }
      const fields = {}; dlg.querySelectorAll("[data-f]").forEach(i => fields[i.dataset.f] = i.value.trim());
      const body = {id: id, name: $("vname").value.trim(), lang: $("vlang").value, qdate: $("vdate").value, priority: $("vprio").value, phone: $("vphone").value.trim(), email: $("vemail").value.trim(), note: $("vnote").value.trim(), fields: fields};
      $("vadd").disabled = true;
      try { const r = await api("queue/approve", "POST", body, {quiet: true}); dlg.close(); toast(`${r.ticket.name} в очереди: ${r.ticket.display_no}`, "ok", {ttl: 5000}); this.load(); }
      catch (e) { if (e.message !== "auth") err.textContent = e.message; }
      if ($("vadd")) $("vadd").disabled = false;
    };
  },
  async callNext() {
    if (this.busy) return; this.busy = true;
    try {
      const r = await api("queue/call_next", "POST", {desk: this.desk});
      await this.load();
      if (!r.ok) toast("В очереди никого нет", "info", {ttl: 3000});
      else toast(`Вызван ${r.ticket.display_no || r.ticket.no} к окну ${r.ticket.desk || this.desk}`, "ok", {ttl: 4000});
    } catch (e) {} finally { this.busy = false; }
  },
  langSel(v) { return ["ru", "en", "zh", "ar", "es", "fr", "ko", "ja"].map(c => `<option value="${c}"${v === c ? " selected" : ""}>${LANG_NATIVE[c]}</option>`).join(""); },
  fieldsHtml(f, keys) {
    const DEF = this.data.fields || {};
    return Object.keys(DEF).filter(k => k !== "phone" && k !== "email" && keys.indexOf(k) >= 0).map(k => `<label${k === "purpose" || k === "comment" ? ' class="wide"' : ""}>${esc(DEF[k])}<input data-f="${k}" value="${esc(f[k] || "")}" maxlength="200"${k === "birth_date" || k === "arrival" || k === "visa_until" || k === "registration_until" ? ' placeholder="ДД.ММ.ГГГГ"' : ""}></label>`).join("");
  },
  async modal(tid) {
    const D = this.data; const t0 = (D.tickets || []).find(x => x.id === tid); if (!t0) return;
    let ev = [];
    try { ev = await api("queue/events/" + tid, "GET", undefined, {quiet: true}); } catch (e) {}
    const t = t0; const f = t.fields || {};
    const dayF = d => d ? new Date(d + "T00:00:00").toLocaleDateString("ru-RU") : "";
    const dlg = $("dlg");
    dlg.innerHTML = `<h2>${t.display_no || t.no} · ${esc(t.name)} <span class="st ${esc(t.status)}">${esc(t.status_ru)}</span> ${t.priority === "urgent" ? '<span class="prio urgent">срочно</span>' : '<span class="prio">обычная</span>'} <span class="sp" style="flex:1"></span><button class="btn g sm" type="button" id="mclose">Закрыть</button></h2>
      <div class="muted" style="font-size:12.5px;margin:-6px 0 12px">записан ${fmtT(t.created)} · дата ${esc(dayF(t.qdate))}${t.ahead != null ? " · впереди " + t.ahead : ""}${t.desk && t.called_at ? " · окно " + t.desk : ""}${t.noshow_count ? " · «не пришёл» раз: " + t.noshow_count : ""}${t.reissued_from ? " · перенос с №" + t.reissued_from : ""}</div>
      <div class="sect"><h3>Данные студента</h3><div class="fld">
        <label>ФИО (по-русски)<input id="mname" value="${esc(t.name)}" maxlength="100"></label>
        <label>Язык<select id="mlang">${this.langSel(t.lang)}</select></label>
        ${t.status === "pending" ? `<label>Дата визита<input id="mqdate" type="date" value="${esc(t.qdate)}" min="${esc(D.today || t.qdate)}"></label>` : ""}
        <label>Приоритет<select id="mprio"><option value="normal"${t.priority !== "urgent" ? " selected" : ""}>обычная</option><option value="urgent"${t.priority === "urgent" ? " selected" : ""}>срочная</option></select></label>
        <label>Теги (через запятую: страна и т.д.)<input id="mtags" value="${esc((f.tags || []).join(", "))}" maxlength="200"></label>
        <label>Телефон<input id="mphone" value="${esc(t.phone || f.phone || "")}" maxlength="40"></label>
        <label>E-mail<input id="memail" value="${esc(t.email || f.email || "")}" maxlength="80"></label>
        ${this.fieldsHtml(f, ["passport", "birth_date", "country", "student_id", "group", "purpose", "arrival", "visa_until", "registration_until"])}
        <label class="wide">Комментарий<input id="mnote" value="${esc(t.note || "")}" maxlength="300"></label>
        <label class="wide">Внутренний комментарий<input data-f="comment" value="${esc(f.comment || "")}" maxlength="600"></label>
      </div>
      <div class="btnrow"><button class="btn" type="button" id="msave">Сохранить данные</button><label class="muted" style="font-size:13px;display:flex;gap:6px;align-items:center"><input type="checkbox" id="mnotify" checked> сообщить студенту в Telegram, что данные обновлены</label></div></div>
      <div class="sect"><h3>Действия</h3><div class="btnrow">
        ${t.status === "waiting" ? `<button class="btn" type="button" id="mcall">Вызвать к окну ${this.desk}</button>` : ""}
        ${t.status === "serving" || t.status === "called" ? '<button class="btn ok" type="button" id="mfinish">Завершить</button>' : ""}
        ${t.status === "called" || t.status === "serving" ? '<button class="btn dngr" type="button" id="mns">Не пришёл</button>' : ""}
        ${t.status === "waiting" ? '<button class="btn g" type="button" id="mup">↑ Выше</button><button class="btn g" type="button" id="mdn">↓ Ниже</button><button class="btn g" type="button" id="mtop">В начало</button>' : ""}
        ${t.status === "waiting" || t.status === "called" || t.status === "serving" || t.status === "pending" ? '<button class="btn g" type="button" id="mpost">Перенести</button><button class="btn dngr" type="button" id="mcancel">Убрать из очереди (сохранить запись)</button>' : ""}
        ${["done", "cancelled", "no_show", "reissued"].includes(t.status) ? `<label>Дата новой записи<input type="date" id="mrdate" value="${esc(D.today || t.qdate)}" min="${esc(D.today || t.qdate)}"></label><button class="btn" type="button" id="mrebook">Создать новую заявку на повторный визит</button>` : ""}
      </div>
      <div id="mdsend" style="margin-top:10px" hidden><div class="fld"><label class="wide">Сообщение студенту (в его чат в Telegram / на сайте)<textarea id="msay" maxlength="2000" placeholder="Например: ваш новый номер 45, подойдите к окну 1"></textarea></label></div><div class="btnrow"><button class="btn" type="button" id="msayb">Отправить сообщение</button></div></div>
      <div id="mdate" class="btnrow" hidden><label class="muted" style="font-size:13px">Новая дата <input type="date" id="mdt" value="${t.qdate}"></label><button class="btn" type="button" id="mpostb">Перенести на эту дату (студенту придёт новое сообщение)</button></div>
      </div>
      <div class="sect"><h3>История</h3>${ev.length ? ev.map(e => `<div class="ev"><b>${esc(evName(e.kind))}</b> ${esc(e.detail || "")}<small>${fmtT(e.ts)}</small></div>`).join("") : '<div class="muted">Нет событий</div>'}</div>`;
    dlg.showModal();
    const refresh = async () => { await this.load(); if (dlg.open) this.modal(tid); };
    $("mclose").onclick = () => dlg.close();
    $("msave").onclick = async () => {
      const fields = {}; dlg.querySelectorAll("[data-f]").forEach(i => fields[i.dataset.f] = i.value.trim());
      fields.tags = $("mtags").value.split(/[,;]+/).map(x => x.trim()).filter(Boolean);
      const body = {id: tid, name: $("mname").value.trim(), lang: $("mlang").value, ...( $("mqdate") ? {qdate: $("mqdate").value} : {}), priority: $("mprio").value, phone: $("mphone").value.trim(), email: $("memail").value.trim(), note: $("mnote").value.trim(), fields: fields, notify: $("mnotify").checked};
      try { await api("queue/ticket", "POST", body); toast("Данные сохранены", "ok", {ttl: 2600}); refresh(); } catch (e) {}
    };
    const A = async (act, extra, msg) => { const r = await this.act(tid, act, extra); if (r) { toast(msg, "ok", {ttl: 3500}); refresh(); } };
    if ($("mcall")) $("mcall").onclick = () => A("call", {}, `Вызван ${t.display_no || t.no} к окну ${this.desk}. Объявление показано на экране.`);
    if ($("mfinish")) $("mfinish").onclick = () => A("finish", {}, `Приём ${t.display_no || t.no} завершён`);
    if ($("mns")) $("mns").onclick = () => { if (confirm(`Отметить «не пришёл» ${t.display_no || t.no}?\nСтуденту придёт сообщение с предложением нового времени (срочные остаются на экране).`)) A("noshow", {}, `Отмечено «не пришёл» ${t.display_no || t.no}`); };
    if ($("mup")) $("mup").onclick = () => A("move", {where: "up"}, "Порядок изменён");
    if ($("mdn")) $("mdn").onclick = () => A("move", {where: "down"}, "Порядок изменён");
    if ($("mtop")) $("mtop").onclick = () => A("move", {where: "top"}, "Номер в начале очереди");
    if ($("mpost")) $("mpost").onclick = () => { $("mdate").hidden = !$("mdate").hidden; };
    if ($("mpostb")) $("mpostb").onclick = () => A("postpone", {date: $("mdt").value}, "Запись перенесена");
    if ($("mrebook")) $("mrebook").onclick = async () => { try { const r = await api("queue/rebook", "POST", {id: tid, date: $("mrdate").value}); toast(`Создана новая заявка на ${r.ticket.qdate}; старый талон сохранён`, "ok", {ttl: 5000}); dlg.close(); this.date = r.ticket.qdate; await this.load(); this.reviewModal(r.ticket.id); } catch (e) {} };
    if ($("mcancel")) $("mcancel").onclick = () => { if (confirm("Отменить запись студента?")) A("cancel", {}, "Запись отменена"); };
    // add a "say" button next to actions
    const bar = dlg.querySelector(".sect:nth-of-type(2) .btnrow");
    if (bar) { const b = document.createElement("button"); b.className = "btn g"; b.type = "button"; b.textContent = "✉ Написать студенту"; b.onclick = () => { $("mdsend").hidden = !$("mdsend").hidden; if (!$("mdsend").hidden) $("msay").focus(); }; bar.appendChild(b); }
    $("msayb").onclick = async () => { const txt = $("msay").value.trim(); if (!txt) return; try { await api("queue/action", "POST", {id: tid, action: "say", text: txt}); toast("Сообщение отправлено студенту", "ok", {ttl: 3000}); $("msay").value = ""; refresh(); } catch (e) {} };
  },
  addModal() {
    const dlg = $("dlg"); const D = this.data;
    dlg.innerHTML = `<h2>Добавить студента в очередь <span class="sp" style="flex:1"></span><button class="btn g sm" type="button" id="aclose">Закрыть</button></h2>
      <p class="muted" style="font-size:13px;margin:-6px 0 12px">Для тех, кто записался по телефону или пришёл лично. Имя — обязательно по-русски.</p>
      <div class="fld"><label>ФИО (по-русски)<input id="aname" maxlength="100" placeholder="Иванов Иван"></label>
      <label>Язык<select id="alang">${this.langSel("ru")}</select></label>
      <label>Дата<input type="date" id="adate" value="${this.date}"></label>
      <label>Приоритет<select id="aprio"><option value="normal">обычная</option><option value="urgent">срочная</option></select></label>
      <label>Теги<input id="atags" maxlength="200" placeholder="Китай, обмен"></label>
      <label>Телефон<input id="aphone" maxlength="40"></label>
      <label>E-mail<input id="aemail" maxlength="80"></label>
      ${this.fieldsHtml({}, ["passport", "birth_date", "country", "student_id", "group", "purpose", "arrival", "visa_until", "registration_until"])}
      <label class="wide">Комментарий<input id="anote" maxlength="300"></label>
      <label class="wide">Telegram chat id (необязательно, чтобы бот писал студенту)<input id="atg" maxlength="30"></label>
      </div>
      <p class="ferr" id="aerr" role="alert"></p>
      <div class="btnrow"><button class="btn" type="button" id="aadd">Добавить в очередь</button></div>`;
    dlg.showModal(); $("aclose").onclick = () => dlg.close();
    $("aadd").onclick = async () => {
      const err = $("aerr"); err.textContent = "";
      const nm = $("aname").value.trim().replace(/\s+/g, " ");
      if (!nm) { err.textContent = "Введите ФИО студента."; $("aname").focus(); return; }
      if (/[A-Za-z]/.test(nm)) { err.textContent = "Введите ФИО кириллицей (по-русски): латиница не подходит."; $("aname").focus(); return; }
      if (/\d/.test(nm)) { err.textContent = "В имени не должно быть цифр."; $("aname").focus(); return; }
      if (nm.split(/[\s\-]+/).filter(Boolean).length < 2) { err.textContent = "Нужны минимум два слова: фамилия и имя."; $("aname").focus(); return; }
      const fields = {}; dlg.querySelectorAll("[data-f]").forEach(i => fields[i.dataset.f] = i.value.trim());
      fields.tags = $("atags").value.split(/[,;]+/).map(x => x.trim()).filter(Boolean);
      const body = {name: $("aname").value.trim(), lang: $("alang").value, date: $("adate").value, priority: $("aprio").value, phone: $("aphone").value.trim(), email: $("aemail").value.trim(), note: $("anote").value.trim(), tg_chat: $("atg").value.trim(), fields: fields};
      $("aadd").disabled = true;
      try { const r = await api("queue/add", "POST", body, {quiet: true}); dlg.close(); toast(`Студент ${r.ticket.name} добавлен: ${r.ticket.display_no || r.ticket.no}`, "ok", {ttl: 4000}); this.date = $("adate").value || this.date; this.load(); } catch (e) { if (e.message !== "auth") err.textContent = e.message || "Не удалось добавить студента."; }
      $("aadd").disabled = false;
    };
  },
  settingsModal() {
    const S = this.data.settings, dlg = $("dlg");
    const cb = (k, lab) => `<label class="chk"><input type="checkbox" id="s_${k}"${S[k] ? " checked" : ""}> ${lab}</label>`;
    dlg.innerHTML = `<h2>Настройки очереди <span class="sp" style="flex:1"></span><button class="btn g sm" type="button" id="sclose">Закрыть</button></h2>
     <div class="fld">
      <label>Название услуги<input id="s_service_name" value="${esc(S.service_name)}"></label>
      <label>Кабинет<input id="s_office" value="${esc(S.office)}"></label>
      <label>Окон (столов)<input type="number" id="s_desks" min="1" max="20" value="${S.desks}"></label>
      <label>Минут на одного студента<input type="number" id="s_avg_minutes" min="1" max="120" value="${S.avg_minutes}"></label>
      <label>Вместимость дня (0 = без ограничений)<input type="number" id="s_capacity" min="0" max="10000" value="${S.capacity}"></label>
      <label>Начало работы<input id="s_work_from" value="${esc(S.work_from)}"></label>
      <label>Конец работы<input id="s_work_to" value="${esc(S.work_to)}"></label>
     </div>
     <h3 style="margin:14px 0 6px;font-size:14px">Озвучивание объявлений</h3>
     <div class="fld">
      ${cb("sound_ru", "Русские объявления")}${cb("sound_en", "Английские объявления")}
      <label>Громкость (0–1)<input type="number" id="s_volume" min="0" max="1" step="0.05" value="${S.volume}"></label>
      <label>Скорость речи (0.8–1.2)<input type="number" id="s_rate" min="0.8" max="1.2" step="0.05" value="${S.rate}"></label>
      <label>Повторов (1–3)<input type="number" id="s_repeat" min="1" max="3" value="${S.repeat}"></label>
      <label>Высота голоса (0.85–1.15)<input type="number" id="s_pitch" min="0.85" max="1.15" step="0.05" value="${S.pitch}"></label>
     </div>
     <div class="voice-pair" id="s_voice_pair">
      <div class="voice-field"><label>Русский голос<select id="s_voice_ru"></select></label><button class="btn g voice-test" type="button" id="test_ru">▶ Тест</button></div>
      <div class="voice-field"><label>Английский голос<select id="s_voice_en"></select></label><button class="btn g voice-test" type="button" id="test_en">▶ Тест</button></div>
     </div>
     <p class="audio-note" id="s_tts_note">Используются голоса, установленные на компьютере, где открыто табло. Для более естественного русского объявления выберите женский голос в списке.</p>
     <div class="fld" style="margin-top:10px">${cb("show_waiting_count", "Показывать число ожидающих на экране")}${cb("show_names", "Показывать полные имена на публичном экране")}${cb("accept_new", "Принимать новые записи по QR")}${cb("require_approval", "Номер только после проверки сотрудником")}${cb("auto_noshow", "Автоматически отмечать «не пришёл»")}
      <label>Минут до авто-отметки<input type="number" id="s_auto_noshow_min" min="1" max="120" value="${S.auto_noshow_min}"></label></div>
     <p class="muted" style="font-size:12px;margin:6px 0">По умолчанию на экране видны инициалы и фамилия. Полные имена — только при включении этой настройки.</p>
     <div class="btnrow"><button class="btn" type="button" id="ssave">Сохранить настройки</button><button class="btn g" type="button" id="srot">Обновить код и QR (код дня)</button></div>
     <p class="muted" style="font-size:12.5px;margin-top:8px">Код QR меняется каждый день сам по себе. «Обновить код» делает его недействительным немедленно.</p>`;
    dlg.showModal(); $("sclose").onclick = () => dlg.close();
    const synth = window.speechSynthesis;
    const fill = () => ["ru", "en"].forEach(l => {
      const sel = $("s_voice_" + l); if (!sel) return;
      const saved = S["voice_" + l] || "";
      const list = (synth ? synth.getVoices() : []).filter(v => v.lang && v.lang.toLowerCase().startsWith(l));
      sel.innerHTML = '<option value="">Автоматически · лучший доступный</option>' + list.map(v => `<option value="${esc(v.name)}">${esc(v.name)} · ${esc(v.lang)}</option>`).join("");
      sel.value = list.some(v => v.name === saved) ? saved : "";
    });
    fill(); if (synth) synth.onvoiceschanged = fill;
    ["ru", "en"].forEach(l => $("test_" + l).onclick = async () => {
      const text = l === "ru" ? "Номер О пять, пройдите к окну номер один." : "Number O five, please proceed to window number one.";
      if (!synth) { toast("В этом браузере нет синтеза речи.", "info"); return; }
      // Prime speech synchronously in the button click before awaiting the chime.
      primeQueueSpeech(synth);
      await queueCallChime($("s_volume").value);
      const u = new SpeechSynthesisUtterance(text); u.lang = l === "ru" ? "ru-RU" : "en-GB";
      const v = synth.getVoices().find(x => x.name === $("s_voice_" + l).value); if (v) u.voice = v;
      u.rate = +$("s_rate").value || 0.94; u.pitch = +$("s_pitch").value || 1; u.volume = +$("s_volume").value;
      synth.resume(); synth.speak(u);
    });
    $("srot").onclick = async () => { if (!confirm("Сделать старый код QR недействительным и выдать новый?")) return; try { const r = await api("queue/rotate", "POST", {}); dlg.close(); toast("Новый код: " + r.code + ". Распечатайте новый QR.", "ok", {ttl: 7000}); this.load(); } catch (e) {} };
    $("ssave").onclick = async () => {
      const body = {};
      ["service_name", "office", "work_from", "work_to"].forEach(k => body[k] = $("s_" + k).value.trim());
      ["desks", "avg_minutes", "capacity", "repeat", "auto_noshow_min"].forEach(k => body[k] = parseInt($("s_" + k).value, 10) || 0);
      ["volume", "rate", "pitch"].forEach(k => body[k] = parseFloat($("s_" + k).value) || 0);
      ["sound_ru", "sound_en", "show_waiting_count", "show_names", "accept_new", "require_approval", "auto_noshow"].forEach(k => body[k] = $("s_" + k).checked);
      body.voice_ru = $("s_voice_ru").value; body.voice_en = $("s_voice_en").value;
      if (!body.sound_ru && !body.sound_en) { toast("Включите хотя бы один язык объявлений", "info", {ttl: 3500}); return; }
      try { await api("queue/settings", "POST", body); toast("Настройки сохранены", "ok", {ttl: 2600}); dlg.close(); this.load(); } catch (e) {}
    };
  }
};
const sigOf = d => JSON.stringify([d.date, d.code, d.counts, (d.tickets || []).map(t => [t.id, t.status, t.priority, t.desk, t.name, t.fields, t.phone, t.email, t.note, t.version, t.ahead])]);
const EV = {approved: "Проверено сотрудником", rejected: "Заявка отклонена", created: "Запись создана", reissued: "Запись перенесена", updated: "Данные обновлены", called: "Вызван", recall: "Повторный вызов", served: "Начало приёма", done: "Приём завершён", cancelled: "Отменено", noshow: "Не пришёл", no_show: "Не пришёл", moved: "Порядок изменён", priority: "Приоритет изменён", say: "Сообщение студенту", postpone: "Перенесено", ahead: "Уведомление: впереди", next: "Уведомление: следующий", noshow_urgent: "Не пришёл (срочный)", noshow_prompt: "Предложено новое время"};
const evName = k => EV[k] || k;

/* ================================================================ SCREEN & QR */
const SCR = {
  async open() {
    $("sroot").innerHTML = '<div class="empty">Загрузка…</div>';
    try {
      const D = await api("queue", "GET", undefined, {quiet: true});
      this.render(D);
    } catch (e) {}
  },
  render(D) {
    const st = D.settings;
    $("sroot").innerHTML = `<div class="qhead"><h2 style="margin:0;font-size:19px">Экран для ТВ и QR-код</h2><div class="sp"></div><span class="muted">код дня:</span> <span class="code">${esc(D.code)}</span></div>
    <div class="two">
      <div class="panel"><h3>QR для записи в очередь</h3>
        <div class="qrbox"><img alt="QR" src="/api/queue/qr.svg?scale=12&t=${Date.now()}">
        <div><p style="margin:0 0 8px">Студент сканирует QR → открывается бот <b>@${esc(st.bot || "FEFU_Guide_bot")}</b> → вводит ФИО по-русски и язык → получает номер.</p>
        <p class="muted" style="font-size:13px;word-break:break-all">${esc(D.qr_url || "")}</p>
        <div class="btnrow"><a class="btn" href="/qr" target="_blank" rel="noopener">Открыть версию для печати</a><button class="btn g" type="button" id="srot2">Обновить код</button></div>
        <p class="muted" style="font-size:12.5px;margin-top:8px">Код меняется каждый день автоматически. Распечатанный QR сегодняшнего дня завтра перестанет работать.</p></div></div>
      </div>
      <div class="panel"><h3>Экран в зале (ТВ)</h3>
        <p style="margin:0 0 8px">Откройте на ТВ или мониторе в кабинете <b>/display</b>. На экране — вызванные номера, кто следующий, сколько ожидают. Объявление звучит по-русски и по-английски.</p>
        <div class="btnrow"><a class="btn" href="/display" target="_blank" rel="noopener">Открыть экран</a><a class="btn g" href="/queue" target="_blank" rel="noopener">Страница очереди</a></div>
        <ul class="muted" style="font-size:13px;margin:10px 0 0;padding-inline-start:18px;line-height:1.6">
          <li>Браузер ТВ требует одного клика <b>«Включить звук»</b> при первом запуске (ограничение браузеров).</li>
          <li>Русский и английский звук, громкость, скорость и число повторов — в <a href="#" id="s2set">настройках очереди</a>.</li>
          <li>Срочные номера выделяются и вызываются первыми. Если студент «не пришёл», его номер остаётся на экране (срочные) или снимается после переноса (обычные).</li>
        </ul>
        <p style="margin:10px 0 0">Звук: русский — <b>${st.sound_ru ? "вкл" : "выкл"}</b>, английский — <b>${st.sound_en ? "вкл" : "выкл"}</b>, громкость ${st.volume}, повторов ${st.repeat}</p>
      </div>
    </div>`;
    $("srot2").onclick = async () => { if (!confirm("Сделать старый код недействительным и выдать новый?")) return; try { const r = await api("queue/rotate", "POST", {}); toast("Новый код: " + r.code, "ok", {ttl: 6000}); this.open(); } catch (e) {} };
    $("s2set").onclick = e => { e.preventDefault(); show("queue"); Q.open(); setTimeout(() => Q.settingsModal(), 400); };
  }
};

/* ================================================================ ANSWERS (cache bank) */
const ANS = {
  st: "pending",
  async open() {
    $("aroot").innerHTML = `<div class="qhead"><h2 style="margin:0;font-size:19px">Банк ответов</h2><div class="sp"></div><span class="muted" style="font-size:13px;max-width:520px">Повторяющиеся вопросы сохраняются здесь. После вашего одобрения бот отвечает на них мгновенно, без обращения к модели.</span></div>
     <div class="panel"><h3>Проверить повторный вопрос</h3><div class="fld"><label>Вопрос студента<input id="ctq" placeholder="например: где офис визы?"></label><label>Язык<select id="ctl">${["ru", "en", "zh", "ar", "es", "fr", "ko", "ja"].map(c => `<option value="${c}">${LANG_NATIVE[c]}</option>`).join("")}</select></label></div><div class="btnrow"><button class="btn" type="button" id="ctb">Проверить</button></div><div id="ctr" style="margin-top:8px"></div></div>
     <div class="sttabs">${[["pending", "На проверке"], ["approved", "Одобрены"], ["rejected", "Отклонены"], ["all", "Все"]].map(([k, n]) => `<button class="fb" data-s="${k}" aria-pressed="${k === this.st}" type="button">${n}</button>`).join("")}</div>
     <div id="alist"><div class="empty">Загрузка…</div></div>`;
    $$(".sttabs .fb").forEach(b => b.onclick = () => { this.st = b.dataset.s; this.open(); });
    $("ctb").onclick = async () => { try { const r = await api("cache/test?q_=" + encodeURIComponent($("ctq").value) + "&lang=" + $("ctl").value); $("ctr").innerHTML = r.hit ? `<div class="box ok-t">Попадание: сходство ${r.score}. Ответ: ${esc(r.entry.answer.slice(0, 400))}</div>` : `<div class="box">Не найдено (лучшее сходство ${r.score})</div>`; } catch (e) {} };
    this.load();
  },
  async load() {
    try {
      const r = await api("cache?status=" + this.st, "GET", undefined, {quiet: true});
      const L = r.items || [];
      $("alist").innerHTML = L.length ? L.map(e => this.item(e)).join("") : `<div class="panel empty">Здесь пока пусто.${this.st === "pending" ? " Повторяющиеся вопросы появятся после того, как модель наберёт их в ходе диалогов." : ""}</div>`;
      L.forEach(e => {
        const box = $(`ac${e.id}`);
        box.querySelector("[data-a=approve]").onclick = async () => { try { await api("cache", "POST", {id: e.id, action: "approve", answer: box.querySelector("textarea").value}); toast("Ответ одобрен: бот будет отвечать мгновенно", "ok", {}); this.load(); refreshStats(); } catch (er) {} };
        box.querySelector("[data-a=reject]").onclick = async () => { try { await api("cache", "POST", {id: e.id, action: "reject"}); toast("Отклонено", "info", {}); this.load(); } catch (er) {} };
        box.querySelector("[data-a=recheck]").onclick = async () => { try { await api("cache", "POST", {id: e.id, action: "recheck"}); toast("Проверено заново против текущей базы", "ok", {}); this.load(); } catch (er) {} };
        box.querySelector("[data-a=chip]").onclick = async () => { try { await api("cache", "POST", {id: e.id, action: "chip", chip: !e.chip}); toast(e.chip ? "Убрано из подсказок" : "Вопрос добавлен в подсказки", "ok", {}); this.load(); } catch (er) {} };
        box.querySelector("[data-a=delete]").onclick = async () => { if (!confirm("Удалить запись?")) return; try { await api("cache", "POST", {id: e.id, action: "delete"}); this.load(); } catch (er) {} };
        box.querySelector("[data-a=pending]").onclick = async () => { try { await api("cache", "POST", {id: e.id, action: "pending"}); toast("Возвращено на проверку", "info", {}); this.load(); } catch (er) {} };
      });
    } catch (e) {}
  },
  item(e) {
    const stt = {pending: "на проверке", approved: "одобрено", rejected: "отклонено"}[e.status] || e.status;
    const cls = e.status === "approved" ? "ok-t" : e.status === "rejected" ? "bad-t" : "";
    return `<div class="ac" id="ac${e.id}"><div class="q">${esc(e.q)}</div>
      <div class="meta"><span class="${cls}">${stt}</span>${e.canon ? `<span>→ ${esc(e.canon)}</span>` : ""}<span>язык: ${esc(LANG_NATIVE[e.lang] || "Не определён")}</span><span>попаданий: ${e.hits || 0}</span><span>создано: ${fmtT(e.created)}</span>${e.stale ? '<span class="bad-t">база знаний изменилась — проверьте заново</span>' : ""}${e.chip ? "<span>★ в подсказках</span>" : ""}</div>
      <textarea spellcheck="false">${esc(e.answer)}</textarea>
      <div class="ops">
        <button class="btn sm" type="button" data-a="approve">✓ Одобрить и запомнить</button>
        <button class="btn g sm" type="button" data-a="reject">Отклонить</button>
        ${e.status === "approved" && e.stale ? '<button class="btn g sm" type="button" data-a="recheck">Перепроверить</button>' : ""}
        ${e.status === "approved" ? `<button class="btn g sm" type="button" data-a="chip">${e.chip ? "Убрать из подсказок" : "В подсказки"}</button>` : ""}
        ${e.status !== "pending" ? '<button class="btn g sm" type="button" data-a="pending">На проверку</button>' : ""}
        <button class="btn g sm" type="button" data-a="delete">Удалить</button>
      </div></div>`;
  }
};

/* ================================================================ ANALYTICS */
const FAQ_LANGS = ["en", "ru", "zh", "ar", "es", "fr", "ko", "ja"];
const AN = {
  async open() {
    $("anroot").innerHTML = '<div class="empty">Загрузка…</div>';
    try {
      const [a, faq, st] = await Promise.all([api("analytics", "GET", undefined, {quiet: true}), api("faq", "GET", undefined, {quiet: true}), refreshStats().then(() => stats)]);
      const mx = Math.max(1, ...a.daily.map(x => x.n));
      const langRu = {ru: "русский", en: "английский", zh: "китайский", ar: "арабский", es: "испанский", fr: "французский", ko: "корейский", ja: "японский"};
      const days = a.queue_days || [];
      $("anroot").innerHTML = `
      <div class="qhead"><h2 style="margin:0;font-size:19px">Аналитика</h2><div class="sp"></div><span class="muted">${esc(st.now || "")}</span></div>
      <div class="qcards"><div class="qc"><b>${a.questions}</b><span>вопросов всего</span></div><div class="qc"><b>${a.answered_pct == null ? "—" : a.answered_pct + "%"}</b><span>с ответом из базы</span></div><div class="qc"><b>${a.gaps}</b><span>пробелов в базе</span></div><div class="qc"><b>${a.cache_hits || 0}</b><span>попаданий в банк ответов</span></div><div class="qc"><b>${a.up} / ${a.down}</b><span>👍 / 👎 от студентов</span></div><div class="qc"><b>${a.rating_avg != null ? a.rating_avg + "/5" : "—"}</b><span>средняя оценка (${a.rating_count || 0})</span></div><div class="qc"><b>${(st.convs || 0)}</b><span>чатов</span></div></div>
      <div class="two"><div class="panel"><h3>Вопросы за 14 дней</h3><div class="bars">${a.daily.map(d => `<div style="height:${Math.max(2, Math.round(100 * d.n / mx))}%"><span>${d.n}</span></div>`).join("")}</div><div class="axis">${a.daily.map(d => `<span>${d.d.slice(8)}</span>`).join("")}</div></div>
      <div class="panel"><h3>Языки студентов</h3>${a.langs.map(l => `<div class="kv"><span>${esc(langRu[l.k] || l.k)}</span><b>${l.n}</b></div>`).join("") || '<div class="muted">нет данных</div>'}<h3 style="margin-top:14px">Каналы</h3>${a.channels.map(c => `<div class="kv"><span>${esc(channelName(c.k))}</span><b>${c.n}</b></div>`).join("") || '<div class="muted">нет данных</div>'}
      <h3 style="margin-top:14px">Банк ответов</h3><div class="kv"><span>на проверке</span><b>${a.cache.pending || 0}</b></div><div class="kv"><span>одобрено</span><b>${a.cache.approved || 0}</b></div><div class="kv"><span>отклонено</span><b>${a.cache.rejected || 0}</b></div></div></div>
      <div class="panel"><h3>Очередь за последние дни</h3>${days.length ? `<div style="overflow:auto"><table class="tbl"><thead><tr><th>Дата</th><th>Записались</th><th>Срочные</th><th>Обслужены</th><th>Не пришли / перенесены</th></tr></thead><tbody>${days.map(d => `<tr><td>${esc(d.d)}</td><td>${d.n}</td><td>${d.urg || 0}</td><td>${d.done || 0}</td><td>${d.ns || 0}</td></tr>`).join("")}</tbody></table></div>` : '<div class="muted">Ещё нет данных</div>'}</div>
      <div class="panel"><h3>Вопросы-подсказки (чипы) на стартовой странице</h3>${faq.length ? `<div style="overflow:auto"><table class="tbl"><thead><tr>${FAQ_LANGS.map(c => `<th>${LANG_NATIVE[c]}</th>`).join("")}<th>Счётчик</th><th>Закреплён</th><th></th></tr></thead><tbody>${faq.map(f => `<tr data-faq="${f.id}">${FAQ_LANGS.map(c => `<td><input class="fi" data-k="${c}" value="${esc(f[c] || "")}" style="width:100%;padding:4px"></td>`).join("")}<td>${f.count}</td><td><input type="checkbox" class="fp" ${f.pinned ? "checked" : ""}></td><td><button class="btn g sm" type="button" data-save="${f.id}">Сохранить</button> <button class="btn g sm" type="button" data-del="${f.id}">Удалить</button></td></tr>`).join("")}</tbody></table></div>` : '<div class="muted">Нет чипов</div>'}</div>
      <div class="panel"><h3>Оценки студентов (1–5)</h3>
      <div class="kv">${[1,2,3,4,5].map(n => `<span>${n}★</span><b>${(a.rating_dist && a.rating_dist[n]) || (a.rating_dist && a.rating_dist[String(n)]) || 0}</b>`).join("")}</div>
      ${(a.rating_detail && a.rating_detail.length) ? `<div style="overflow:auto;margin-top:10px"><table class="tbl"><thead><tr><th>Оценка</th><th>Канал</th><th>Язык</th><th>Имя / ID</th><th>Фрагмент</th><th>Когда</th></tr></thead><tbody>${a.rating_detail.map(r => `<tr><td><b>${r.val}/5</b></td><td>${esc(channelName(r.channel))}</td><td>${esc(LANG_NATIVE[r.lang] || "Не определён")}</td><td>${esc(r.name || r.ext || ("#" + r.conv))}</td><td>${esc((r.msg_preview_ru || "Сообщение на языке студента").slice(0,80))}</td><td>${fmtT(r.ts)}</td></tr>`).join("")}</tbody></table></div>` : '<div class="muted">Пока нет оценок 1–5</div>'}</div>
      <div class="panel"><h3>Пробелы в базе знаний (вопросы, где бот не нашёл ответа)</h3>${(st.gaps || []).length ? (st.gaps || []).map(g => `<div class="kv"><span>${esc(g.question_ru || "Вопрос на языке студента — откройте соответствующий чат для перевода") }</span><small class="muted">${fmtT(g.ts)}</small></div>`).join("") : '<div class="muted">Нет</div>'}</div>`;
      $("anroot").querySelectorAll("[data-save]").forEach(b => b.onclick = async () => { const tr = b.closest("tr"); const v = {}; tr.querySelectorAll(".fi").forEach(i => v[i.dataset.k] = i.value); const body = {id: +b.dataset.save, pinned: tr.querySelector(".fp").checked}; FAQ_LANGS.forEach(c => body[c] = v[c] || v.ru); try { await api("faq/save", "POST", body); toast("Сохранено", "ok", {ttl: 2500}); } catch (e) {} });
      $("anroot").querySelectorAll("[data-del]").forEach(b => b.onclick = async () => { if (!confirm("Удалить вопрос-подсказку?")) return; try { await api("faq/delete", "POST", {id: +b.dataset.del}); b.closest("tr").remove(); } catch (e) {} });
    } catch (e) { $("anroot").innerHTML = '<div class="empty">Не удалось загрузить</div>'; }
  }
};

/* ================================================================ KB */
const KB = {
  cur: null,
  list: [],
  async open() {
    $("ed").value = ""; $("fname").value = ""; $("kinfo").textContent = "";
    $("ksave").onclick = () => this.save(); $("knew").onclick = () => { this.cur = null; $("ed").value = "# Новый раздел\n\n## Подраздел\nТекст...\n"; $("fname").value = ""; $("fname").focus(); };
    $("kdel").onclick = async () => { if (!this.cur || !confirm("Удалить файл " + this.cur + "?")) return; try { const r = await api("kb/delete", "POST", {name: this.cur}); toast("Файл удалён · фрагментов базы: " + r.chunks, "ok", {}); this.cur = null; $("ed").value = ""; $("fname").value = ""; this.load(); } catch (e) {} };
    $("kreload").onclick = async () => { try { const r = await api("reload", "POST", {}); toast("База знаний перезагружена: " + r.chunks + " фрагментов", "ok", {}); this.load(); } catch (e) {} };
    const s = $("kbsearch"); if (s) { s.value = ""; s.oninput = () => this.render(); }
    this.load();
  },
  async load() {
    try {
      this.list = await api("kb", "GET", undefined, {quiet: true});
      this.render();
    } catch (e) {}
  },
  render() {
    const q = (($("kbsearch") && $("kbsearch").value) || "").trim();
    const L = q ? this.list.filter(f => matchesStaffSearch(q, f.name || "")) : this.list;
    $("kinfo").textContent = (q ? L.length + " / " : "") + this.list.length + " файлов";
    $("files").innerHTML = L.map(f => `<button type="button" class="ci" data-n="${esc(f.name)}"${f.name === this.cur ? ' style="background:var(--panel2)"' : ""}><b style="font-size:13px;word-break:break-word">${esc(f.name)}</b><small>${Math.round(f.size / 1024)} КБ · ${new Date(f.mtime * 1000).toLocaleDateString("ru-RU")}</small></button>`).join("") || '<div class="muted" style="padding:12px">Ничего не найдено</div>';
    $("files").querySelectorAll(".ci").forEach(b => b.onclick = () => this.openFile(b.dataset.n));
  },
  async openFile(n) {
    try { const r = await api("kb/file?name=" + encodeURIComponent(n)); this.cur = n; $("fname").value = n; $("ed").value = r.content; this.render(); } catch (e) {}
  },
  async save() {
    const n = $("fname").value.trim(); if (!n) return toast("Укажите имя файла", "info", {});
    try { const r = await api("kb/save", "POST", {name: n, content: $("ed").value}); this.cur = n; toast("Сохранено и загружено · фрагментов: " + r.chunks, "ok", {}); this.load(); } catch (e) {}
  }
};

/* ================================================================ AUDIT */
const AUD = {
  async open() {
    $("audroot").innerHTML = '<div class="empty">Загрузка…</div>';
    try {
      const L = await api("audit?n=300", "GET", undefined, {quiet: true});
      $("audroot").innerHTML = `<div class="qhead"><h2 style="margin:0;font-size:19px">Журнал действий</h2><div class="sp"></div><button class="btn g" type="button" id="ar">Обновить</button></div>` +
        `<div style="overflow:auto"><table class="tbl"><thead><tr><th>Время</th><th>IP</th><th>Действие</th><th>Объект</th><th>Детали</th></tr></thead><tbody>${L.map(r => `<tr><td>${fmtT(r.ts)}</td><td>${esc(r.ip)}</td><td>${esc(r.action)}</td><td>${esc(r.target)}</td><td style="max-width:420px;white-space:normal">${esc(r.detail)}</td></tr>`).join("") || '<tr><td colspan="5" class="muted">Пусто</td></tr>'}</tbody></table></div>`;
      $("ar").onclick = () => this.open();
    } catch (e) {}
  }
};

/* ================================================================ SETTINGS */
const SET = {
  async open() {
    $("setroot").innerHTML = '<div class="empty">Загрузка…</div>';
    try {
      const [st, dg] = await Promise.all([api("stats", "GET", undefined, {quiet: true}), api("diag", "GET", undefined, {quiet: true})]);
      stats = st; this.st = st; this.dg = dg;
      const av = st.avail;
      const botRow = (n, b) => `<div class="kv"><span>${n}</span><b class="${b.configured && !b.error ? "ok-t" : "bad-t"}">${b.configured ? (b.error ? "ошибка: " + esc(String(b.error).slice(0, 80)) : "@" + esc(b.username || "…")) : "не настроен"}</b></div>`;
      $("setroot").innerHTML = `
      <div class="qhead"><h2 style="margin:0;font-size:19px">Настройки и диагностика</h2><div class="sp"></div><span class="muted">версия ${esc(dg.version || "10")}</span></div>
      <div class="two">
      <div class="panel"><h3>Консультант на связи</h3>
        <p class="muted" style="font-size:13px;margin:0 0 8px">Клиент видит «Консультант на связи», когда выключатель включён. Режим «по часам» — только в рабочие часы (${esc(av.hours)}).</p>
        <div class="fld"><label class="chk"><input type="checkbox" id="e_on"${av.online ? " checked" : ""}> Консультант на связи</label><label>Режим<select id="e_mode"><option value="auto"${av.mode !== "always" ? " selected" : ""}>по рабочим часам</option><option value="always"${av.mode === "always" ? " selected" : ""}>всегда</option></select></label><label>Заметка<input id="e_note" value="${esc(av.note || "")}" maxlength="200"></label></div>
        <p class="muted" style="font-size:12.5px;margin:8px 0">Сейчас: <b>${esc(av.reason_ru)}</b></p>
        <div class="btnrow"><button class="btn" type="button" id="e_save">Сохранить</button></div></div>
      <div class="panel"><h3>Бот для студентов</h3>
        ${botRow("Бот студентов", dg.bots && dg.bots.student || {configured:false})}
        <p class="muted" style="font-size:13px;margin:8px 0">Вопросы التنبيه والطلبات تظهر في المحادثات والتنبيهات داخل لوحة الإدارة. حجز الطابور متاح من بوت الطلاب فقط.</p>
      </div>
      </div>
      <div class="two">
      <div class="panel"><h3>Модели и службы</h3>
        ${Object.entries(dg.models || {}).map(([m, x]) => `<div class="kv"><span>${esc(m)} <small class="muted">вызовов ${x.calls}, ошибок ${x.fails}</small></span><b class="${x.unavailable ? "bad-t" : "ok-t"}">${x.unavailable ? "недоступна" : x.rate_limited ? "пауза" : "работает"}</b></div>`).join("") || '<div class="muted">нет данных</div>'}
        <div class="kv"><span>База знаний</span><b>${dg.kb_chunks} фрагментов · v${esc(String(dg.kb_version))}</b></div>
        <div class="kv"><span>Публичный адрес</span><b>${esc(dg.public_url || "не задан (PUBLIC_BASE_URL)")}</b></div>
        <div class="btnrow"><button class="btn" type="button" id="e_llm">Проверить все модели</button></div><div id="e_llmr" style="margin-top:8px"></div></div>
      <div class="panel"><h3>Оповещения в панели</h3>
        <p class="muted" style="font-size:13px;margin:0 0 8px">Звук и всплывающие карточки при тревожных сообщениях.</p>
        <div class="fld">${[["sound", "Звук"], ["popup", "Всплывающие карточки"], ["danger", "Оповещать: опасные"], ["hard", "Оповещать: сложные"], ["unknown", "Оповещать: без ответа"]].map(([k, l]) => `<label class="chk"><input type="checkbox" data-cfg="${k}"${CFG[k] ? " checked" : ""}> ${l}</label>`).join("")}<label class="chk"><input type="checkbox" data-cfg="system"${CFG.system ? " checked" : ""}> Уведомления браузера (нужно разрешение)</label></div>
        <div class="btnrow"><button class="btn g" type="button" id="e_ping">Проверить звук</button></div>
        <h3 style="margin-top:14px">Выход</h3><div class="btnrow"><button class="btn g" type="button" id="e_out">Выйти из панели</button></div></div>
      </div>`;
      $("e_save").onclick = () => setOnline($("e_on").checked, $("e_mode").value, $("e_note").value).then(() => this.open());
      $("e_out").onclick = () => $("outb").onclick();
      $("e_llm").onclick = async () => { $("e_llmr").innerHTML = '<div class="muted">Проверяю модели…</div>'; try { const r = await api("diag/llm", "POST", {}, {quiet: true}); $("e_llmr").innerHTML = Object.entries(r).map(([m, v]) => `<div class="kv"><span>${esc(m)}</span><b class="${v === "ok" ? "ok-t" : "bad-t"}">${v === "ok" ? "ok" : esc(v)}</b></div>`).join(""); } catch (e) { $("e_llmr").innerHTML = '<div class="bad-t">Ошибка проверки</div>'; } };
      $("setroot").querySelectorAll("[data-cfg]").forEach(i => i.onchange = async () => { CFG[i.dataset.cfg] = i.checked; localStorage.admCfg = JSON.stringify(CFG); if (i.dataset.cfg === "system" && i.checked && "Notification" in window && Notification.permission === "default") { try { await Notification.requestPermission(); } catch (e) {} } });
      $("e_ping").onclick = () => ring("danger");
    } catch (e) { $("setroot").innerHTML = '<div class="empty">Не удалось загрузить</div>'; }
  }
};

(function () {
  const grip = $("grip"), host = $("v-chats");
  if (!grip || !host) return;
  try { const w = parseInt(localStorage.admLw, 10); if (w >= 220 && w <= 640) host.style.setProperty("--lw", w + "px"); } catch (e) {}
  let drag = false;
  const clamp = w => Math.max(220, Math.min(640, w));
  grip.addEventListener("pointerdown", e => { drag = true; grip.setPointerCapture(e.pointerId); e.preventDefault(); });
  grip.addEventListener("pointermove", e => {
    if (!drag) return;
    const r = host.getBoundingClientRect(), rtl = getComputedStyle(host).direction === "rtl";
    host.style.setProperty("--lw", clamp(rtl ? r.right - e.clientX : e.clientX - r.left) + "px");
  });
  const stop = () => { if (!drag) return; drag = false; try { localStorage.admLw = parseInt(host.style.getPropertyValue("--lw"), 10); } catch (e) {} };
  grip.addEventListener("pointerup", stop);
  grip.addEventListener("pointercancel", stop);
  grip.addEventListener("keydown", e => {
    if (e.key !== "ArrowLeft" && e.key !== "ArrowRight") return;
    const cur = parseInt(getComputedStyle(host).gridTemplateColumns, 10) || 340;
    const w = clamp(cur + (e.key === "ArrowRight" ? 20 : -20));
    host.style.setProperty("--lw", w + "px");
    try { localStorage.admLw = w; } catch (x) {}
  });
  grip.addEventListener("dblclick", () => { host.style.removeProperty("--lw"); try { localStorage.removeItem("admLw"); } catch (e) {} });
})();

/* ---------------- boot ---------------- */
$("lf").addEventListener("submit", doLogin);
boot();
