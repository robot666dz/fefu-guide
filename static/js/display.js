"use strict";
const $ = id => document.getElementById(id);
let cursor = 0, first = true, lastAnn = null;
let S = {sound_ru: true, sound_en: true, volume: .78, rate: .94, repeat: 1, pitch: 1};
let voices = [], enabled = true, audioUnlocked = false, speechPrimed = false;
let speaking = false, queue = [], flashNo = 0, audioContext = null;
function loadVoices() {
  voices = window.speechSynthesis ? speechSynthesis.getVoices() : [];
}
if (window.speechSynthesis) {
  loadVoices();
  speechSynthesis.addEventListener?.("voiceschanged", loadVoices);
  speechSynthesis.onvoiceschanged = loadVoices;
}
function voiceFor(lang) {
  const L = voices.filter(v => v.lang && v.lang.toLowerCase().startsWith(lang === "ru" ? "ru" : "en"));
  if (!L.length) return null;
  const chosen = L.find(v => v.name === S["voice_" + lang]);
  if (chosen) return chosen;
  return L.find(v => /google/i.test(v.name)) || L[0];
}
function unlockAudioContextFromGesture() {
  try {
    const AudioCtx = window.AudioContext || window.webkitAudioContext;
    if (!AudioCtx) return Promise.resolve(false);
    audioContext = audioContext || new AudioCtx();
    if (audioContext.state === "suspended") return audioContext.resume().then(() => audioContext.state === "running").catch(() => false);
    return Promise.resolve(audioContext.state === "running");
  } catch (e) { return Promise.resolve(false); }
}
function primeSpeechFromGesture() {
  if (!window.speechSynthesis || typeof SpeechSynthesisUtterance === "undefined") return false;
  try {
    speechSynthesis.resume();
    // A silent utterance initiated directly by the click unlocks browser speech
    // before the real announcement is queued after the chime.
    const primer = new SpeechSynthesisUtterance(" ");
    primer.lang = "ru-RU";
    primer.volume = 0;
    primer.rate = 1;
    speechSynthesis.speak(primer);
    return true;
  } catch (e) { return false; }
}
function activateSound() {
  // Audio is not configured on this page. Any harmless interaction with the
  // display only primes browser playback; all preferences live in Queue settings.
  enabled = true;
  if (!speechPrimed) speechPrimed = primeSpeechFromGesture();
  const audioReady = unlockAudioContextFromGesture();
  audioUnlocked = speechPrimed;
  if (!speechPrimed) return;
  Promise.resolve(audioReady).then(() => pump());
  // Some browser speech engines do not fire onend for a silent primer.
  setTimeout(() => pump(), 180);
}

function attemptAutomaticAudio() {
  // Try autoplay first (works on kiosk-configured browsers). If blocked, keep
  // the announcement queued and unlock silently on the first display click.
  enabled = true;
  audioUnlocked = !!(window.speechSynthesis && typeof SpeechSynthesisUtterance !== "undefined");
  try { if (window.speechSynthesis) speechSynthesis.resume(); } catch (e) {}
  unlockAudioContextFromGesture();
  setTimeout(() => pump(), 0);
}
async function playAlertChime() {
  if (!audioContext) return false;
  try {
    if (audioContext.state === "suspended") await audioContext.resume();
    if (audioContext.state !== "running") return false;
  } catch (e) { return false; }
  const ctx = audioContext;
  const volume = Math.max(0, Math.min(1, Number(S.volume) || 0));
  if (!volume) return false;
  // A soft, rounded two-note "ding-dong" instead of the sharp ascending beep.
  const notes = [{freq: 783.99, at: 0}, {freq: 659.25, at: .205}];
  for (const note of notes) {
    for (const partial of [{mult: 1, gain: 1}, {mult: 2, gain: .13}]) {
      const osc = ctx.createOscillator(), gain = ctx.createGain();
      const at = ctx.currentTime + note.at;
      osc.type = "sine";
      osc.frequency.setValueAtTime(note.freq * partial.mult, at);
      gain.gain.setValueAtTime(.0001, at);
      gain.gain.exponentialRampToValueAtTime(Math.max(.0002, .075 * volume * partial.gain), at + .018);
      gain.gain.exponentialRampToValueAtTime(.0001, at + .29);
      osc.connect(gain); gain.connect(ctx.destination);
      osc.start(at); osc.stop(at + .31);
    }
  }
  await new Promise(resolve => setTimeout(resolve, 535));
  return true;
}
function browserSpeak(text, lang) {
  return new Promise(resolve => {
    if (!window.speechSynthesis || typeof SpeechSynthesisUtterance === "undefined" || !text) return resolve("unsupported");
    const u = new SpeechSynthesisUtterance(text);
    u.lang = lang === "ru" ? "ru-RU" : "en-GB";
    const v = voiceFor(lang);
    try { if (v) u.voice = v; } catch (e) {}
    u.volume = Math.max(0, Math.min(1, Number(S.volume ?? .78)));
    u.rate = Math.max(0.5, Math.min(2, Number(S.rate) || .94));
    u.pitch = Math.max(0.5, Math.min(1.5, Number(S.pitch) || 1));
    let started = false, settled = false, startTimer, finishTimer;
    const finish = result => {
      if (settled) return;
      settled = true;
      clearTimeout(startTimer); clearTimeout(finishTimer);
      resolve(result);
    };
    u.onstart = () => { started = true; clearTimeout(startTimer); };
    u.onend = () => finish("ok");
    u.onerror = event => finish(event && event.error === "not-allowed" ? "blocked" : "failed");
    try {
      speechSynthesis.resume();
      speechSynthesis.speak(u);
    } catch (e) { finish("blocked"); return; }
    // Do not leave the announcement queue stuck forever if an OS voice hangs.
    if (!settled) {
      startTimer = setTimeout(() => {
        if (!started) {
          try { speechSynthesis.cancel(); } catch (e) {}
          finish("blocked");
        }
      }, 6500);
      finishTimer = setTimeout(() => {
        if (started) {
          try { speechSynthesis.cancel(); } catch (e) {}
          finish("failed");
        }
      }, Math.min(35000, Math.max(12000, text.length * 240 + 6000)));
    }
  });
}
function play(ann) {
  if (!ann || !enabled) return;
  lastAnn = ann;
  queue.push({ann, from: 0});
  pump();
}
async function pump() {
  if (speaking || !queue.length || !enabled || !audioUnlocked) return;
  if (!window.speechSynthesis || typeof SpeechSynthesisUtterance === "undefined") {
    audioUnlocked = false;
    return;
  }
  speaking = true;
  try {
    while (queue.length && enabled && audioUnlocked) {
      const item = queue.shift();
      const a = item.ann, from = item.from || 0;
      const parts = [];
      if (S.sound_ru && a.say_ru) for (let i = 0; i < S.repeat; i++) parts.push(["ru", a.say_ru]);
      if (S.sound_en && a.say_en) for (let i = 0; i < S.repeat; i++) parts.push(["en", a.say_en]);
      if (!parts.length) continue;
      if (from === 0) await playAlertChime();
      let blockedAt = -1;
      for (let i = from; i < parts.length; i++) {
        if (!enabled || !audioUnlocked) break;
        const [lang, text] = parts[i];
        const result = await browserSpeak(text, lang);
        if (result === "blocked" || result === "unsupported") {
          blockedAt = i;
          break;
        }
        if (enabled && i < parts.length - 1) await new Promise(resolve => setTimeout(resolve, 220));
      }
      if (blockedAt >= 0) {
        // Keep the current announcement (from the failed language onward) until
        // a real user gesture unlocks speech; never silently discard the call.
        queue.unshift({ann: a, from: blockedAt});
        audioUnlocked = false;
        speechPrimed = false;
        break;
      }
    }
  } finally {
    speaking = false;
    if (queue.length && enabled && audioUnlocked) setTimeout(pump, 0);
  }
}
window.addEventListener("beforeunload", () => {
  if (window.speechSynthesis) speechSynthesis.cancel();
  if (audioContext && audioContext.state !== "closed") audioContext.close().catch(() => {});
});
function esc(s) { return String(s == null ? "" : s).replace(/[&<>"']/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c])); }
function banner(a) {
  const b = $("banner");
  b.textContent = (a.urgent ? "Срочный номер " : "Номер ") + (a.display_no || a.no) + (a.desk ? " — окно " + a.desk : "");
  b.classList.toggle("u", !!a.urgent); b.classList.add("on");
  clearTimeout(b.__hideTimer); b.__hideTimer = setTimeout(() => b.classList.remove("on"), 6500);
}
const shown = new Set();
// Keep the last few finished/called numbers in a compact strip for ~60s so the
// main "now" cards stay large and readable; oldest drops when a newer one arrives.
const recentHistory = []; // {no, display_no, desk, urgent, name, until}
const RECENT_TTL_MS = 60 * 1000;
const RECENT_MAX = 2;
function pushRecent(t) {
  if (!t || t.no == null) return;
  const nowMs = Date.now();
  // Drop expired and duplicates of the same number.
  for (let i = recentHistory.length - 1; i >= 0; i--) {
    if (recentHistory[i].until < nowMs || recentHistory[i].no === t.no) recentHistory.splice(i, 1);
  }
  recentHistory.unshift({
    no: t.no,
    display_no: t.display_no || t.no,
    desk: t.desk,
    urgent: !!t.urgent,
    name: t.name || "",
    until: nowMs + RECENT_TTL_MS,
  });
  while (recentHistory.length > RECENT_MAX) recentHistory.pop();
}
function renderRecent() {
  const el = $("recent"), list = $("recent-list");
  if (!el || !list) return;
  const nowMs = Date.now();
  for (let i = recentHistory.length - 1; i >= 0; i--) {
    if (recentHistory[i].until < nowMs) recentHistory.splice(i, 1);
  }
  // Do not show numbers that are still in the main "now" area.
  const activeNos = new Set((window.__lastServingNos || []).map(String));
  const visible = recentHistory.filter(r => !activeNos.has(String(r.no)));
  el.hidden = visible.length === 0;
  list.innerHTML = visible.map(r =>
    `<div class="recent-chip${r.urgent ? " urgent" : ""}"><b>${esc(r.display_no)}</b>${r.desk ? `<span>окно ${esc(r.desk)}</span>` : ""}</div>`
  ).join("");
}
let prevServingSig = "";
function render(d, skipAnn) {
  S = Object.assign(S, d.settings || {});
  $("title").textContent = (d.service || "Очередь") + (d.settings && d.settings.display_title ? " · " + d.settings.display_title : "");
  $("sub").textContent = "Кабинет " + (d.office || "") + " · запись по QR у офиса E745";
  const now = new Date(d.now * 1000);
  $("clock").textContent = d.server_time ? d.server_time.slice(0, 5) : now.toLocaleTimeString("ru-RU", {hour:"2-digit", minute:"2-digit"});
  $("day").textContent = new Date(d.date + "T00:00:00").toLocaleDateString("ru-RU", {weekday:"long", day:"numeric", month:"long", year:"numeric"});

  const cur = d.serving || [], box = $("now");
  $("none").hidden = cur.length > 0;
  const sig = JSON.stringify(cur.map(t => [t.no, t.display_no, t.desk, t.status, t.urgent, t.name]));
  // When a ticket leaves the main area, park it in the recent strip for 1 minute.
  if (prevServingSig && prevServingSig !== sig) {
    try {
      const prev = JSON.parse(prevServingSig || "[]");
      const curNos = new Set(cur.map(t => t.no));
      prev.forEach(row => {
        const no = row[0];
        if (!curNos.has(no)) {
          pushRecent({no, display_no: row[1], desk: row[2], urgent: row[4], name: row[5]});
        }
      });
    } catch (e) {}
  }
  prevServingSig = sig;
  window.__lastServingNos = cur.map(t => t.no);
  if (box.dataset.sig !== sig) {
    box.dataset.sig = sig;
    box.innerHTML = cur.map(t => `
      <article class="call-card big${t.urgent ? " urgent" : ""}${t.no === flashNo ? " flash" : ""}" data-no="${esc(t.no)}">
        <div class="ticket-top">
          <span class="call-label">${t.status === "serving" ? "ИДЁТ ПРИЁМ" : "ВАС ВЫЗЫВАЮТ"}</span>
          ${t.urgent ? '<span class="urgent-tag">СРОЧНО</span>' : ""}
        </div>
        <div class="ticket-number no${String(t.display_no || t.no).length > 4 ? " compact" : ""}">${esc(t.display_no || t.no)}</div>
        <div class="ticket-bottom">
          <div class="desk-pill"><span>ОКНО</span><b>${esc(t.desk || "—")}</b></div>
          <div class="person"><span>ПОСЕТИТЕЛЬ</span><b>${esc(t.name || "Имя не указано")}</b></div>
        </div>
      </article>`).join("");
  }
  renderRecent();

  const nx = d.next || [], nxt = $("nxt");
  const s2 = JSON.stringify(nx.map(t => [t.no, t.display_no, t.urgent, t.noshow, t.name]));
  if (nxt.dataset.sig !== s2) {
    nxt.dataset.sig = s2;
    nxt.innerHTML = nx.length ? nx.map(t => `
      <div class="nrow${t.urgent ? " urg" : ""}">
        <span class="nno">${esc(t.display_no || t.no)}</span>
        <span class="nname">${esc(t.name || "Имя не указано")}${t.noshow ? " · повторный вызов" : ""}</span>
        ${t.urgent ? '<span class="nflag">СРОЧНО</span>' : ""}
      </div>`).join("") : '<div class="nrow empty">Очередь пока свободна</div>';
  }
  const c = d.counts || {};
  $("stats").innerHTML = `<div class="stat"><b>${c.waiting ?? 0}</b><span>ожидают</span></div><div class="stat urg"><b>${c.urgent ?? 0}</b><span>срочных</span></div>`;
  $("stats").style.visibility = (d.settings || {}).show_waiting_count === false ? "hidden" : "visible";

  if (!skipAnn) (d.ann || []).forEach(a => {
    if (shown.has(a.id)) return;
    shown.add(a.id); flashNo = a.no;
    setTimeout(() => {
      const card = $("now").querySelector(`.call-card[data-no="${Number(a.no)}"]`);
      if (card) card.classList.add("flash");
    }, 30);
    banner(a); play(a);
    setTimeout(() => { flashNo = 0; }, 6000);
  });
}
let fails = 0, pollBusy = false;
async function poll() {
  if (pollBusy) return;
  pollBusy = true;
  try {
    const r = await fetch("/api/queue/state?after=" + cursor, {cache:"no-store"});
    if (!r.ok) throw new Error(r.status);
    const d = await r.json();
    if (first) { cursor = d.cursor || 0; first = false; render(d, true); }
    else { render(d); if ((d.ann || []).length) cursor = Math.max(cursor, ...d.ann.map(a => a.id)); }
    cursor = Math.max(cursor, d.cursor || 0); fails = 0;
    $("conn").textContent = "онлайн · обновлено " + new Date().toLocaleTimeString("ru-RU");
    $("conn").classList.remove("offline");
  } catch (e) {
    fails++; $("conn").textContent = fails > 2 ? "нет связи с сервером — повторяю…" : "обновляю соединение…";
    $("conn").classList.add("offline");
  } finally { pollBusy = false; }
}
attemptAutomaticAudio();
poll(); setInterval(poll, 2000);
setInterval(renderRecent, 5000);
document.addEventListener("keydown", e => {
  if (e.key.toLowerCase() === "f" && document.documentElement.requestFullscreen) document.documentElement.requestFullscreen();
  activateSound();
});
// No mute/unmute controls or settings on the public display: a click anywhere
// only unlocks the browser audio APIs, without changing queue preferences.
document.addEventListener("pointerdown", activateSound, {capture:true});
