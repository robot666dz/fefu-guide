"use strict";
const $ = id => document.getElementById(id);
const esc = s => String(s == null ? "" : s).replace(/[&<>"']/g, c => ({"&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;"}[c]));
let CSRF = "", date = new Date().toISOString().slice(0, 10), desk = 1, data = null, sig = "", busy = false, tt;
function toast(m) { const e = $("toast"); e.textContent = m; e.classList.add("on"); clearTimeout(tt); tt = setTimeout(() => e.classList.remove("on"), 2600); }
async function call(p, method, body) {
  const h = {"Content-Type": "application/json"}; if (CSRF) h["x-csrf"] = CSRF;
  const r = await fetch(p, {method: method || "GET", headers: h, body: body !== undefined ? JSON.stringify(body) : undefined, credentials: "same-origin"});
  if (r.status === 401) { showLogin(); throw new Error("auth"); }
  let j = {}; try { j = await r.json(); } catch (e) {}
  if (!r.ok) { toast(typeof j.detail === "string" ? j.detail : "Ошибка " + r.status); throw new Error("http"); }
  return j;
}
function showLogin() { $("app").hidden = true; $("login").hidden = false; }
$("lf").addEventListener("submit", async e => {
  e.preventDefault(); $("lerr").textContent = ""; $("lb").disabled = true;
  try {
    const r = await fetch("/api/queue/login", {method: "POST", headers: {"Content-Type": "application/json"}, body: JSON.stringify({password: $("pw").value}), credentials: "same-origin"});
    const j = await r.json().catch(() => ({}));
    if (!r.ok) { $("lerr").textContent = r.status === 429 ? (j.detail || "Слишком много попыток.") : "Неверный пароль"; return; }
    CSRF = j.csrf; $("pw").value = ""; $("login").hidden = true; $("app").hidden = false; load(); clearInterval(window.__t); window.__t = setInterval(tick, 5000);
  } finally { $("lb").disabled = false; }
});
$("out").onclick = async () => { try { await call("/api/logout", "POST", {}); } catch (e) {} CSRF = ""; showLogin(); };
document.querySelectorAll("[data-d]").forEach(b => b.onclick = () => { const d = new Date(date + "T00:00:00Z"); if (+b.dataset.d === 0) d.setTime(Date.now()); else d.setUTCDate(d.getUTCDate() + +b.dataset.d); date = d.toISOString().slice(0, 10); load(); });
$("date").onchange = () => { date = $("date").value || date; load(); };
$("desk").onchange = () => { desk = +$("desk").value; };
$("next").onclick = async () => {
  if (busy) return; busy = true;
  try { const r = await call("/admin/api/queue/call_next", "POST", {desk: desk}); await load(); toast(r.ok ? `Вызван ${r.ticket.display_no || r.ticket.no} к окну ${r.ticket.desk || desk}` : "В очереди никого нет"); } catch (e) {} finally { busy = false; }
};
async function tick() { if (document.hidden) return; try { await load(true); } catch (e) {} }
async function load(soft) {
  const d = await call("/admin/api/queue?date=" + encodeURIComponent(date));
  const s = JSON.stringify([d.counts, d.tickets.map(t => [t.id, t.status, t.priority, t.desk, t.name, t.fields, t.phone, t.version, t.ahead])]);
  data = d; date = d.date;
  if (!soft || s !== sig) { sig = s; render(); }
  $("sync").textContent = "обновлено " + new Date().toLocaleTimeString();
}
function render() {
  const d = data; $("date").value = d.date; $("code").textContent = d.code;
  $("dlabel").textContent = new Date(d.date + "T00:00:00").toLocaleDateString("ru-RU", {weekday: "long", day: "numeric", month: "long"});
  const c = d.counts; $("cards").innerHTML = `<div class="c"><b>${c.total || 0}</b><span>записано</span></div><div class="c"><b>${c.waiting || 0}</b><span>ожидают</span></div><div class="c u"><b>${c.urgent || 0}</b><span>срочные</span></div><div class="c"><b>${c.called || 0}</b><span>вызваны</span></div><div class="c"><b>${c.done || 0}</b><span>обслужены</span></div><div class="c"><b>${c.noshow || 0}</b><span>не пришли</span></div>`;
  const n = Math.max(1, d.settings.desks || 1); desk = Math.min(desk || 1, n);
  $("desk").innerHTML = Array.from({length: n}, (_, i) => `<option value="${i + 1}"${i + 1 === desk ? " selected" : ""}>${i + 1}</option>`).join("");
  const T = d.tickets;
  $("rows").innerHTML = T.length ? T.map(t => {
    const f = t.fields || {}, tags = f.tags || [];
    const info = [f.country, f.passport ? "паспорт " + f.passport : "", f.purpose, f.group].filter(Boolean).join(" · ");
    let a = `<button data-act="open" data-id="${t.id}" type="button">Подробно</button>`;
    if (t.status === "waiting") a += `<button class="p" data-act="call" data-id="${t.id}" type="button">Вызвать</button><button data-act="up" data-id="${t.id}" type="button" title="Выше">↑</button><button data-act="down" data-id="${t.id}" type="button" title="Ниже">↓</button>`;
    if (t.status === "called") a += `<button class="p" data-act="serve" data-id="${t.id}" type="button">Приём</button>`;
    if (t.status === "called" || t.status === "serving") a += `<button data-act="finish" data-id="${t.id}" type="button">Завершить</button><button class="x" data-act="noshow" data-id="${t.id}" type="button">Не пришёл</button>`;
    a += `<button data-act="say" data-id="${t.id}" type="button">✉</button>`;
    return `<tr class="${t.priority === "urgent" ? "urg" : ""} ${["done", "cancelled", "no_show", "reissued"].includes(t.status) ? "dim" : ""}"><td class="no">${t.display_no || t.no}</td>
      <td><div class="nm">${esc(t.name)}</div><div class="muted" style="font-size:12px">${esc(info)}</div>${tags.map(x => `<span class="tg">${esc(x)}</span>`).join("")}${t.note ? `<div class="muted" style="font-size:12px">✎ ${esc(t.note.slice(0, 70))}</div>` : ""}</td>
      <td><span class="st ${esc(t.status)}">${esc(t.status_ru)}</span>${t.status === "waiting" && t.ahead != null ? `<div class="muted" style="font-size:11.5px">впереди ${t.ahead}</div>` : ""}${t.desk && (t.status === "called" || t.status === "serving") ? `<div class="muted" style="font-size:11.5px">окно ${t.desk}</div>` : ""}</td>
      <td>${t.priority === "urgent" ? '<span class="pr u">срочно</span>' : '<span class="pr">обычная</span>'}</td>
      <td class="hide-m" style="font-size:12.5px">${esc([t.phone, t.email].filter(Boolean).join(" · ") || "—")}</td><td><div class="acts">${a}</div></td></tr>`;
  }).join("") : `<tr><td colspan="6" class="muted" style="padding:24px;text-align:center">На этот день нет записей</td></tr>`;
  document.querySelectorAll("#rows [data-act]").forEach(b => b.onclick = () => act(b.dataset.act, +b.dataset.id));
}
async function act(a, id) {
  if (busy) return;
  if (a === "open") { const t = data.tickets.find(x => x.id === id); alert([`${t.display_no || t.no} · ${t.name}`, `Статус: ${t.status_ru}${t.priority === "urgent" ? " · срочно" : ""}`, t.phone ? "Тел: " + t.phone : "", t.email ? "E-mail: " + t.email : "", ...Object.entries(t.fields || {}).filter(([k, v]) => v && k !== "tags").map(([k, v]) => `${data.fields[k] || k}: ${v}`)].filter(Boolean).join("\n")); return; }
  let body = {id: id, action: a, desk: desk};
  if (a === "say") { const txt = prompt("Сообщение студенту:"); if (!txt) return; body.text = txt; }
  if (a === "noshow" && !confirm("Отметить «не пришёл»? Студенту придёт сообщение.")) return;
  busy = true;
  try { await call("/admin/api/queue/action", "POST", body); await load(); toast("Готово"); } catch (e) {} finally { busy = false; }
}
(async function boot() {
  try { const m = await fetch("/api/me", {credentials: "same-origin"}); if (!m.ok) return showLogin(); const j = await m.json(); CSRF = j.csrf || ""; $("login").hidden = true; $("app").hidden = false; load(); window.__t = setInterval(tick, 5000); } catch (e) { showLogin(); }
})();
