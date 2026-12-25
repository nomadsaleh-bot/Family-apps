import json, html

import os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = {k: json.load(open(os.path.join(ROOT, "data", k + ".json"))) for k in ["homework", "timetable", "agenda", "football", "resources", "football_changes", "football_events"]}

KIDS = {
    "Rasheed": dict(color="#89cff0", deep="#1d4e6b", on="#04121b", cls="6B", lvl="6ème", ini="R"),
    "Soleiman": dict(color="#ff0000", deep="#7a0000", on="#ffffff", cls="3C", lvl="3ème", ini="S"),
}

TEMPLATE = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>__NAME__'s Life</title>
<meta name="claude:search" content="A phone-friendly personal school planner for one student: homework and tests with due dates, today's lessons, teachers' links, football training days and the school calendar. Colourful cards on a single scrolling page, like a student planner app.">
<meta name="apple-mobile-web-app-title" content="__NAME__'s Life">
<meta name="theme-color" content="#000000">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Anton&family=Space+Grotesk:wght@400;500;600;700&display=swap" rel="stylesheet">
<style>
:root{color-scheme:dark;--a:__COLOR__;--on:__ON__;--a2:__DEEP__;--bg:#000;--s1:#0c0c0e;--s2:#141417;--line:#222227;--ink:#f6f6f8;--mute:#8d8d98;--warn:#ffb020;--ok:#3ddc84}
*{box-sizing:border-box;min-width:0}
body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.5 "Space Grotesk",system-ui,sans-serif;overflow-x:clip;-webkit-tap-highlight-color:transparent}
body::before{content:"";position:fixed;inset:-20% -20% auto auto;width:90vw;height:90vw;max-width:700px;max-height:700px;background:radial-gradient(circle,color-mix(in srgb,var(--a) 28%,transparent),transparent 65%);pointer-events:none;z-index:0}
a{color:inherit}
.wrap{max-width:640px;margin:0 auto;padding:0 16px 40px;position:relative;z-index:1}
header{padding-top:max(26px,env(safe-area-inset-top));position:relative;z-index:1}
header .wrap{padding-bottom:6px}
.date{font-size:13px;color:var(--mute);display:flex;align-items:center;gap:8px}
.date::before{content:"";width:8px;height:8px;border-radius:50%;background:var(--a);box-shadow:0 0 12px var(--a)}
h1{font:400 clamp(56px,17vw,92px)/.9 Anton,Impact,sans-serif;text-transform:uppercase;margin:10px 0 0;letter-spacing:.01em}
h1 span{color:var(--a);text-shadow:0 0 28px color-mix(in srgb,var(--a) 55%,transparent)}
.sub{color:var(--mute);font-size:14px;margin-top:8px}
.next{margin-top:20px;border-radius:22px;padding:16px 18px;background:linear-gradient(135deg,color-mix(in srgb,var(--a) 22%,var(--s1)),var(--s1) 70%);border:1px solid color-mix(in srgb,var(--a) 45%,var(--line))}
.next .k{font-size:12px;font-weight:700;color:var(--a);margin-bottom:6px;letter-spacing:.04em}
.next p{margin:0;font-size:17px;font-weight:600}
.next p+p{margin-top:6px;font-size:15px;font-weight:400;color:#cfcfd6}
.pro{display:inline-flex;align-items:center;gap:8px;margin-top:14px;padding:11px 18px;border-radius:14px;background:var(--a);color:var(--on);font-weight:700;font-size:15px;text-decoration:none;min-height:46px;box-shadow:0 8px 24px color-mix(in srgb,var(--a) 40%,transparent)}
nav{position:sticky;top:0;z-index:5;background:rgba(0,0,0,.82);backdrop-filter:blur(12px);-webkit-backdrop-filter:blur(12px);display:flex;gap:8px;overflow-x:auto;padding:12px 16px;padding-top:max(12px,env(safe-area-inset-top));max-width:640px;margin:0 auto;scrollbar-width:none}
nav::-webkit-scrollbar{display:none}
nav a{flex:none;text-decoration:none;font-size:14px;font-weight:600;padding:9px 14px;border-radius:12px;background:var(--s2);border:1px solid var(--line);min-height:40px}
nav a:active{background:var(--a)}
h2{font:700 22px "Space Grotesk",sans-serif;margin:30px 2px 12px;display:flex;justify-content:space-between;align-items:baseline;gap:8px;scroll-margin-top:72px}
h2 small{font:400 13px "Space Grotesk",sans-serif;color:var(--mute)}
.card{background:var(--s1);border:1px solid var(--line);border-radius:20px;padding:16px;margin-bottom:10px;position:relative;overflow:hidden}
.card[style*="--sc"]::before{content:"";position:absolute;left:0;top:0;bottom:0;width:4px;background:var(--sc)}
.top{display:flex;align-items:center;gap:12px}
.ico{width:44px;height:44px;border-radius:14px;display:grid;place-items:center;font-size:21px;flex:none;background:color-mix(in srgb,var(--sc) 24%,var(--s1));border:1px solid color-mix(in srgb,var(--sc) 40%,transparent)}
.nm{font-weight:700;flex:1;font-size:16.5px}
.due{font-size:12.5px;font-weight:700;padding:5px 11px;border-radius:10px;white-space:nowrap;border:1px solid var(--line);color:#d8d8de}
.due.hot{background:var(--a);border-color:var(--a);color:var(--on);box-shadow:0 0 16px color-mix(in srgb,var(--a) 50%,transparent)}
.due.soon{color:var(--warn);border-color:color-mix(in srgb,var(--warn) 50%,transparent)}
.test{display:inline-block;margin-top:10px;font-size:12px;font-weight:700;color:#fff;background:color-mix(in srgb,var(--a) 30%,var(--s2));border:1px solid var(--a);padding:3px 10px;border-radius:8px}
.txt{margin:10px 0 0;font-size:15px;color:#dcdce2;overflow-wrap:anywhere}
.files{display:grid;gap:6px;margin-top:12px}
.file{display:flex;align-items:center;gap:10px;padding:11px 12px;border-radius:12px;font-size:14px;text-decoration:none;background:var(--s2);border:1px solid var(--line);min-height:46px;overflow-wrap:anywhere}
.file span:last-child{margin-left:auto;color:var(--a);font-weight:700}
.slot{display:grid;grid-template-columns:66px 44px 1fr;gap:12px;align-items:center;padding:10px 12px;border-radius:16px;background:var(--s1);border:1px solid var(--line);margin-bottom:6px}
.slot.now{border-color:var(--a);box-shadow:0 0 0 1px var(--a),0 0 22px color-mix(in srgb,var(--a) 30%,transparent)}
.slot .t{font-size:13px;color:var(--mute);line-height:1.25;font-variant-numeric:tabular-nums}
.slot b{display:block;font-weight:700}.slot small{color:var(--mute);font-size:13px}
.slot.off{opacity:.5}.slot.off b{text-decoration:line-through}.slot .w{color:var(--warn);font-size:13px;font-weight:700;display:block}
.res{display:flex;align-items:center;gap:12px;text-decoration:none;padding:12px;border-radius:16px;background:var(--s1);border:1px solid var(--line);margin-bottom:6px;min-height:58px}
.res .r{flex:1}.res b{display:block;font-weight:600;overflow-wrap:anywhere}.res small{color:var(--mute);font-size:13px}.res .go{color:var(--a);font-weight:700;font-size:13px;white-space:nowrap}
.week{display:grid;grid-template-columns:repeat(7,minmax(0,1fr));gap:6px;margin-bottom:12px}
.wd{text-align:center;border-radius:12px;padding:10px 0;font:400 18px Anton,Impact,sans-serif;color:#4a4a52;background:var(--s1);border:1px solid var(--line)}
.wd.on{background:var(--a);color:var(--on);border-color:var(--a);box-shadow:0 0 16px color-mix(in srgb,var(--a) 45%,transparent)}
.wd.today{outline:2px solid #fff;outline-offset:2px}
.fb{display:flex;gap:14px;align-items:center}
.fb .day{width:60px;flex:none;text-align:center;border-radius:14px;padding:8px 0;background:color-mix(in srgb,var(--a) 20%,var(--s1));border:1px solid color-mix(in srgb,var(--a) 45%,transparent);font:400 20px Anton,Impact,sans-serif;text-transform:uppercase}
.fb .day small{display:block;font:700 10px "Space Grotesk",sans-serif;color:var(--a);text-transform:uppercase}
.fb b{font-size:17px}.fb .meta{color:var(--mute);font-size:13.5px}
.cal{display:flex;gap:14px;align-items:center}
.pg{width:56px;flex:none;border-radius:12px;overflow:hidden;text-align:center;border:1px solid var(--line);background:var(--s2)}
.pg .m{background:var(--a);color:var(--on);font-size:11px;font-weight:700;padding:3px 0;text-transform:uppercase}.pg .d{font:400 24px Anton,Impact,sans-serif;padding:3px 0 5px}
.cal small{display:block;color:var(--mute);font-size:13px}
.empty{color:var(--mute);text-align:center;padding:18px}
.calbtns{display:grid;gap:8px}
.cbtn{display:flex;align-items:center;gap:12px;text-decoration:none;padding:14px;border-radius:16px;background:var(--s1);border:1px solid var(--line);min-height:58px}
.cbtn.main{background:var(--a);color:var(--on);border-color:var(--a);box-shadow:0 8px 24px color-mix(in srgb,var(--a) 35%,transparent)}
.cbtn b{display:block}.cbtn small{display:block;font-size:13px;opacity:.75}
.pill{margin-top:10px;border-radius:16px;padding:12px 14px;border:1px dashed color-mix(in srgb,var(--a) 60%,transparent);font-size:14px;color:#dcdce2}
.pill b{color:var(--a)}
footer{color:#5c5c66;font-size:13px;text-align:center;margin-top:30px}
@media(prefers-reduced-motion:no-preference){.res,.file,.pro,nav a{transition:transform .12s,background .15s}.res:active,.file:active,.pro:active{transform:scale(.97)}}
.upd{display:inline-flex;align-items:center;gap:8px;font-size:12.5px;font-weight:600;color:#cfcfd6;background:var(--s1);border:1px solid var(--line);border-radius:999px;padding:5px 12px 5px 10px;margin:0 0 10px}
.upd i{width:8px;height:8px;border-radius:50%;background:var(--ok);box-shadow:0 0 8px var(--ok);flex:none}
.upd.old i{background:var(--warn);box-shadow:0 0 8px var(--warn)}.upd.old{color:var(--warn)}
</style>
</head>
<body>
<header><div class="wrap">
  <div class="upd" id="upd"></div>
  <div class="date" id="today">__LVL__ · class __CLS__</div>
  <h1>__NAME__<span>.</span></h1>
  <div class="sub">__LVL__ · class __CLS__ · MLS Section Française</div>
  <div class="next"><div class="k">NEXT UP</div><div id="next"><p>Loading…</p></div></div>
  <a class="pro" href="https://e020000a.index-education.net/pronote/mobile.eleve.html" target="_blank" rel="noopener">🎓 Open my Pronote ↗</a>
</div></header>
<nav aria-label="Sections"><a href="#homework">📚 Homework</a><a href="#school">🕗 School day</a><a href="#material">📂 Material</a><a href="#football">⚽ Football</a><a href="#mycal">📅 My calendar</a><a href="#calendar">🗓️ Calendar</a></nav>
<main class="wrap">
  <h2 id="homework">📚 Homework &amp; tests <small>from Pronote</small></h2>
  <div id="hw"></div>
  <h2 id="school">🕗 School day <small id="ttdate"></small></h2>
  <div id="tt"></div>
  <h2 id="material">📂 Teachers' material <small>tap to open</small></h2>
  <div id="res"></div>
  <h2 id="football">⚽ Football <small>weekly training</small></h2>
  <div class="week" id="fweek"></div>
  <div id="fb"></div>
  <h2 id="mycal">📅 My calendar <small>you + Dad see it</small></h2>
  <div class="calbtns">
    <a class="cbtn main" href="https://calendar.google.com/calendar/" target="_blank" rel="noopener"><span style="font-size:24px">📅</span><span><b>Open my calendar</b><small>Add your own plans in "__NAME__'s Life"</small></span></a>
    <a class="cbtn" href="https://calendar.google.com/calendar/render?cid=webcal%3A%2F%2Fnomadsaleh-bot.github.io%2FFamily-apps%2F__LOW__%2Fcalendar.ics" target="_blank" rel="noopener"><span style="font-size:24px">🔄</span><span><b>Add school &amp; football</b><small>Updates by itself: homework, tests, training</small></span></a>
  </div>
  <div class="pill">💊 <b>Medicine tip:</b> start an event's name with 💊 (like "💊 Vitamin D") and your phone rings a real alarm at that time.</div>
  <h2 id="calendar">🗓️ School calendar <small>exams &amp; holidays</small></h2>
  <div id="cal"></div>
  <footer>School info from Pronote, updated __UPDATED__. Files open in Pronote: log in with your own account.</footer>
</main>
<script>
{
const KID = "__NAME__";
const DATA = __DATA__;
const PRONOTE = "https://e020000a.index-education.net/pronote/mobile.eleve.html";
const SUBJ = {MATHEMATIQUES:['📐','Maths','#3b82f6'],FRANCAIS:['📖','Français','#ef4444'],ANGLAIS:['💬','English','#0ea5e9'],ESPAGNOL:['💃','Espagnol','#f97316'],'HISTOIRE-GEOGRAPHIE':['🌍','Histoire-Géo','#a16207'],'PHYSIQUE-CHIMIE':['🧪','Physique-Chimie','#8b5cf6'],SVT:['🧬','SVT','#16a34a'],TECHNOLOGIE:['⚙️','Technologie','#64748b'],EPS:['🏃','Sport (EPS)','#22c55e'],'ARTS PLASTIQUES':['🎨','Arts plastiques','#ec4899'],'EDUCATION MUSICALE':['🎵','Musique','#d946ef'],'ARABE PN':['✍️','Arabe','#059669'],'RELIGION PN':['🕌','Religion','#0d9488'],'MATIERE SOCIALE PN':['🏛️','Études sociales','#b45309']};
const sj = s => SUBJ[s] || ['📘', s, '#64748b'];
const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const pad = n => String(n).padStart(2, '0');
const T = s => String(s ?? '').replace(/\b(\d{1,2}):(\d{2})\b/g, (m, h, mi) => { h = +h; return `${h % 12 || 12}:${mi} ${h < 12 ? 'AM' : 'PM'}`; });
const now = new Date();
const today = `${now.getFullYear()}-${pad(now.getMonth()+1)}-${pad(now.getDate())}`;
const U = s => new Date(s + 'T00:00:00Z');
const add = (s, n) => { const d = U(s); d.setUTCDate(d.getUTCDate() + n); return d.toISOString().slice(0, 10); };
const days = s => Math.round((U(s) - U(today)) / 864e5);
const DN = ['Sunday','Monday','Tuesday','Wednesday','Thursday','Friday','Saturday'];
const MO = ['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec'];
const fmt = s => { const d = U(s); return `${DN[d.getUTCDay()].slice(0,3)} ${d.getUTCDate()} ${MO[d.getUTCMonth()]}`; };
const rel = s => { const n = days(s); return n === 0 ? 'Today' : n === 1 ? 'Tomorrow' : n > 1 && n < 7 ? DN[U(s).getUTCDay()] : fmt(s); };
const ar = t => /[\u0600-\u06FF]/.test(t || '');
const exam = a => /preuve|xamen/i.test(a.title);
const $ = id => document.getElementById(id);

document.getElementById('today').textContent = `${DN[now.getDay()]} ${now.getDate()} ${MO[now.getMonth()]} · ${now.getHours() < 12 ? 'Good morning' : now.getHours() < 18 ? 'Good afternoon' : 'Good evening'}`;

// homework
const hw = DATA.homework.filter(h => h.due >= today).sort((a, b) => a.due.localeCompare(b.due));
$('hw').innerHTML = hw.length ? hw.map(h => {
  const [i, n, c] = sj(h.subject), d = days(h.due);
  const dc = d <= 1 ? ' hot' : d <= 3 ? ' soon' : '';
  const files = (h.files || []).map(f => `<a class="file" href="${PRONOTE}" target="_blank" rel="noopener"><span>${/\.mp3$/i.test(f) ? '🎧' : '📎'}</span><span>${esc(f)}</span><span>↗</span></a>`).join('');
  return `<div class="card" style="--sc:${c}"><div class="top"><div class="ico">${i}</div><div class="nm">${esc(n)}</div><span class="due${dc}">${esc(rel(h.due))}</span></div>${h.test ? '<span class="test">⚠ Test</span>' : ''}<p class="txt" dir="${ar(h.text) ? 'rtl' : 'auto'}">${esc(h.text)}</p>${files ? `<div class="files">${files}</div>` : ''}</div>`;
}).join('') : '<div class="card empty">No homework due. Nice! 🎉</div>';

// timetable
const tt = DATA.timetable;
$('ttdate').textContent = tt.length ? fmt(tt[0].date) : '';
$('tt').innerHTML = tt.length ? tt.map(r => {
  const [i, n, c] = sj(r.subject);
  const w = r.status ? `<span class="w">⚠ ${esc(r.status === 'Prof absent' ? 'Teacher absent' : r.status === 'Cours annulé' ? 'Class cancelled' : r.status)}</span>` : '';
  const hm = `${pad(now.getHours())}:${pad(now.getMinutes())}`, isNow = r.date === today && hm >= r.start && hm < r.end && !r.status;
  return `<div class="slot${r.status ? ' off' : ''}${isNow ? ' now' : ''}" style="--sc:${c}"><div class="t">${esc(T(r.start))}<br>${esc(T(r.end))}</div><div class="ico">${i}</div><div><b>${esc(n)}</b>${r.teacher || r.room ? `<small>${esc([r.teacher, r.room].filter(Boolean).join(' · '))}</small>` : ''}${w}</div></div>`;
}).join('') : '<div class="card empty">No lessons.</div>';

// resources
$('res').innerHTML = DATA.resources.length ? DATA.resources.map(r => {
  const [i, n, c] = sj(r.subject), ok = r.url && /^https?:\/\//.test(r.url);
  return `<a class="res" style="--sc:${c}" href="${esc(ok ? r.url : PRONOTE)}" target="_blank" rel="noopener"><div class="ico">${i}</div><div class="r"><b>${esc(r.name)}</b><small>${esc(n)} · ${esc(fmt(r.date))}${ok ? '' : ' · in Pronote'}</small></div><span class="go">${ok ? 'Open ↗' : 'Pronote ↗'}</span></a>`;
}).join('') : '<div class="card empty">No new material.</div>';

const updLine = (el, label, iso) => { if (!el) return; const t = iso ? new Date(iso) : null, h = t && !isNaN(t) ? (Date.now() - t) / 36e5 : null;
  const ago = h == null ? '' : h < 1 ? ' · ' + Math.max(1, Math.round(h * 60)) + ' min ago' : h < 48 ? ' · ' + Math.round(h) + ' h ago' : ' · ' + Math.round(h / 24) + ' days ago';
  el.innerHTML = '<i></i>'; el.append('Updated from Pronote · ' + (h != null && h < 144 ? label.replace(/ \d+ \w+,/, '') : label) + ago); el.classList.toggle('old', h != null && h > 24); };
updLine(document.getElementById('upd'), "__UPDATED__", "__UPDATED_ISO__");
// football
const fbs = DATA.football.slice().sort((a, b) => ((a.dayNum - now.getDay() + 7) % 7) - ((b.dayNum - now.getDay() + 7) % 7));
$('fweek').innerHTML = ['S','M','T','W','T','F','S'].map((l, i) => `<div class="wd${DATA.football.some(f => f.dayNum === i) ? ' on' : ''}${i === now.getDay() ? ' today' : ''}" aria-label="${DN[i]}">${l}</div>`).join('');
// one-date changes sent by the club replace that day's usual training
// club events: matches are added; matches and "off" ranges cancel the usual training on those days
const evs = DATA.fbEvents || [];
// a match day or a club break means no usual training that day (parent's rule)
const offOn = d => evs.some(e => (e.type === 'off' || e.type === 'match') && e.from <= d && e.to >= d);
const fbFor = d => { const c = (DATA.fbChanges || []).find(x => x.date === d); return c || (offOn(d) ? null : DATA.football.find(x => x.dayNum === U(d).getUTCDay())); };
const dspan = e => e.from === e.to ? fmt(e.from) : `${fmt(e.from)} – ${fmt(e.to)}`;
const chg = (DATA.fbChanges || []).filter(c => c.date >= today).sort((a, b) => a.date.localeCompare(b.date));
$('fb').innerHTML = evs.filter(e => e.to >= today).sort((a, b) => a.from.localeCompare(b.from)).map(e => `<div class="card fb" style="border-color:var(--a);box-shadow:0 0 0 1px var(--a)"><div class="day">${DN[U(e.from).getUTCDay()].slice(0,3)}<small>${U(e.from).getUTCDate()} ${MO[U(e.from).getUTCMonth()]}</small></div><div><b>${e.type === 'match' ? '🏆 ' : '🚫 '}${esc(e.title)}</b><div class="meta">${esc(dspan(e))}${e.type === 'match' ? ' · ' + esc(e.when || 'time not given yet') : ''}</div></div></div>`).join('') + chg.map(f => {
  const time = T(f.gather ? `Be there ${f.gather} · starts ${f.start}${f.end ? ' · ends ' + f.end : ''}` : `${f.start}${f.end ? ' – ' + f.end : ''}`);
  return `<div class="card fb" style="border-color:var(--a);box-shadow:0 0 0 1px var(--a)"><div class="day">${DN[U(f.date).getUTCDay()].slice(0,3)}<small>${U(f.date).getUTCDate()} ${MO[U(f.date).getUTCMonth()]}</small></div><div><b>⚠️ Changed · ${esc(time)}</b><div class="meta">📍 ${esc(f.place)}${f.kit ? ' · 👕 ' + esc(f.kit) : ''}${f.note ? ' · ' + esc(f.note) : ''}</div></div></div>`;
}).join('') + (fbs.length ? fbs.map(f => {
  const isToday = f.dayNum === now.getDay();
  const time = T(f.gather ? `Be there ${f.gather} · starts ${f.start}${f.end ? ' · ends ' + f.end : ''}` : `${f.start}${f.end ? ' – ' + f.end : ''}`);
  return `<div class="card fb"><div class="day">${DN[f.dayNum].slice(0,3)}<small>${isToday ? 'today' : ''}</small></div><div><b>${esc(time)}</b><div class="meta">📍 ${esc(f.place)}${f.kit ? ' · 👕 ' + esc(f.kit) : ''}${f.note ? ' · ' + esc(f.note) : ''}</div></div></div>`;
}).join('') : '<div class="card empty">No training saved yet.</div>');

// calendar
const cal = DATA.agenda.filter(a => a.end >= today);
$('cal').innerHTML = cal.length ? cal.map(a => {
  const d = U(a.start);
  const icon = exam(a) ? '📝' : a.start !== a.end ? '🏖️' : '📌';
  return `<div class="card cal"><div class="pg"><div class="m">${MO[d.getUTCMonth()]}</div><div class="d">${d.getUTCDate()}</div></div><div><b>${icon} ${esc(a.title)}</b><small>${a.start !== a.end ? 'until ' + esc(fmt(a.end)) : esc(rel(a.start))}${a.time ? ' · ' + esc(T(a.time)) : ''}</small></div></div>`;
}).join('') : '';

// next up
const nx = [];
hw.filter(h => h.test).forEach(h => nx.push([h.due, 0, `${rel(h.due)}: ${sj(h.subject)[1]} test`]));
DATA.agenda.filter(a => a.start >= today && exam(a)).forEach(a => nx.push([a.start, 0, `${rel(a.start)}: ${a.title}${a.time ? ' · ' + a.time : ''}`]));
hw.filter(h => !h.test).slice(0, 1).forEach(h => nx.push([h.due, 2, `${rel(h.due)}: ${sj(h.subject)[1]} homework`]));
evs.filter(e => e.type === 'match' && e.from >= today).forEach(e => nx.push([e.from, 0, `${rel(e.from)}: 🏆 ${e.title}${e.when ? ' (' + e.when + ')' : ''}`]));
for (let i = 0; i < 7; i++) { const d = add(today, i), f = fbFor(d); if (f) { nx.push([d, 1, `${rel(d)}: ⚽ ${f.gather ? 'be there ' + f.gather : 'training ' + f.start} at ${f.place}`]); break; } }
nx.sort((a, b) => a[0].localeCompare(b[0]) || a[1] - b[1]);
$('next').innerHTML = nx.length ? nx.slice(0, 2).map(x => `<p>${esc(T(x[2]))}</p>`).join('') : '<p>Nothing planned. Enjoy! 🎉</p>';
}
</script>
</body>
</html>
"""

PWA = """<link rel="manifest" href="manifest.webmanifest">
<link rel="apple-touch-icon" href="icon-180.png">
<link rel="icon" type="image/png" sizes="192x192" href="icon-192.png">
<link rel="apple-touch-icon" sizes="180x180" href="icon-180.png">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">
<meta name="robots" content="noindex">
"""

for name, k in KIDS.items():
    data = {
        "homework": [h for h in D["homework"] if h["kid"] == name],
        "timetable": [t for t in D["timetable"] if t["kid"] == name],
        "football": [f for f in D["football"] if f["kid"] == name],
        "fbChanges": [f for f in D["football_changes"] if f["kid"] == name],
        "fbEvents": [e for e in D["football_events"] if e["kid"] == name],
        "resources": [r for r in D["resources"] if r["kid"] == name],
        "agenda": [a for a in D["agenda"] if a["who"] in (name, "Both")],
    }
    out = (TEMPLATE.replace("__NAME__", name).replace("__COLOR__", k["color"]).replace("__DEEP__", k["deep"]).replace("__ON__", k["on"]).replace("__LOW__", name.lower())
           .replace("__CLS__", k["cls"]).replace("__LVL__", k["lvl"]).replace("__INI__", k["ini"])
           .replace("__UPDATED_ISO__", os.environ.get("FAMILY_APP_UPDATED_ISO", "")).replace("__UPDATED__", os.environ.get("FAMILY_APP_UPDATED", "Sun 20 Dec 2026, 2 PM"))
           .replace("__DATA__", json.dumps(data, ensure_ascii=False).replace("</", "<\\/")))
    os.makedirs(os.path.join(ROOT, "build"), exist_ok=True)
    SW = "<script>if ('serviceWorker' in navigator) navigator.serviceWorker.register('sw.js').catch(() => {});</script>\n</body>"
    open(os.path.join(ROOT, "build", f"kid_{name.lower()}.html"), "w").write(out)
    site = out.replace('<meta name="theme-color"', PWA + '<meta name="theme-color"', 1).replace('initial-scale=1"', 'initial-scale=1, viewport-fit=cover"', 1).replace('</body>', SW, 1)
    open(os.path.join(ROOT, name.lower(), "index.html"), "w").write(site)
    print(name, len(out))
