import json, html

D = {k: json.load(open(f"/home/user/site/data/{k}.json")) for k in ["homework", "timetable", "agenda", "football", "resources"]}

KIDS = {
    "Rasheed": dict(color="#0f9d8f", deep="#0a5f57", cls="6B", lvl="6ème", ini="R"),
    "Soleiman": dict(color="#6d5dfc", deep="#3a2f9e", cls="3C", lvl="3ème", ini="S"),
}

TEMPLATE = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>__NAME__'s Life</title>
<meta name="claude:search" content="A phone-friendly personal school planner for one student: homework and tests with due dates, today's lessons, teachers' links, football training days and the school calendar. Colourful cards on a single scrolling page, like a student planner app.">
<meta name="apple-mobile-web-app-title" content="__NAME__'s Life">
<meta name="theme-color" content="__COLOR__">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Outfit:wght@400;600;700&family=Inter:wght@400;500;600&display=swap" rel="stylesheet">
<style>
:root{color-scheme:light dark;--kid:__COLOR__;--deep:__DEEP__;--bg:light-dark(#f5f6fa,#101218);--card:light-dark(#ffffff,#1a1d26);--ink:light-dark(#151821,#eef0f6);--mute:light-dark(#646a7a,#9aa1b2);--line:light-dark(#e6e8ef,#2a2e3a);--red:light-dark(#d93a3a,#ff6b6b);--amber:light-dark(#c27803,#f5b544);--green:light-dark(#1f9d55,#4ade80)}
:root[data-theme=light]{color-scheme:light}:root[data-theme=dark]{color-scheme:dark}
*{box-sizing:border-box;min-width:0}
body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.5 Inter,system-ui,sans-serif;overflow-x:clip}
a{color:inherit}
.wrap{max-width:640px;margin:0 auto;padding:0 16px 40px}
header{background:linear-gradient(150deg,var(--kid),var(--deep));color:#fff;padding:28px 0 26px;border-radius:0 0 28px 28px;padding-top:max(28px,env(safe-area-inset-top))}
header .wrap{padding-bottom:0}
.hi{display:flex;align-items:center;gap:14px}
.av{width:60px;height:60px;border-radius:50%;background:rgba(255,255,255,.2);display:grid;place-items:center;font:700 26px Outfit,sans-serif;flex:none}
h1{font:700 32px/1.05 Outfit,sans-serif;margin:0}
.sub{opacity:.85;font-size:14px;margin-top:2px}
.next{margin-top:18px;background:rgba(255,255,255,.15);border-radius:18px;padding:14px 16px}
.next .k{font-size:12px;opacity:.8;margin-bottom:4px}
.next p{margin:0;font-size:15.5px;font-weight:500}
.next p+p{margin-top:4px;opacity:.9;font-weight:400}
.pro{display:inline-flex;align-items:center;gap:6px;margin-top:14px;padding:10px 16px;border-radius:999px;background:#fff;color:var(--deep);font-weight:600;font-size:14px;text-decoration:none;min-height:44px}
nav{position:sticky;top:0;z-index:5;background:var(--bg);display:flex;gap:8px;overflow-x:auto;padding:12px 16px;max-width:640px;margin:0 auto;scrollbar-width:none}
nav a{flex:none;text-decoration:none;font-size:14px;font-weight:600;padding:9px 14px;border-radius:999px;background:var(--card);border:1px solid var(--line);min-height:40px}
h2{font:600 21px Outfit,sans-serif;margin:22px 2px 10px;display:flex;justify-content:space-between;align-items:baseline;gap:8px}
h2 small{font:400 13px Inter,sans-serif;color:var(--mute)}
.card{background:var(--card);border:1px solid var(--line);border-radius:20px;padding:16px;margin-bottom:10px}
.top{display:flex;align-items:center;gap:12px}
.ico{width:42px;height:42px;border-radius:13px;display:grid;place-items:center;font-size:21px;flex:none;background:color-mix(in srgb,var(--sc) 16%,var(--card))}
.nm{font-weight:600;flex:1}
.due{font-size:12.5px;font-weight:600;padding:4px 11px;border-radius:999px;white-space:nowrap;color:var(--t);background:color-mix(in srgb,var(--t) 14%,var(--card))}
.test{display:inline-block;margin-top:10px;font-size:12px;font-weight:700;color:var(--red);background:color-mix(in srgb,var(--red) 12%,var(--card));padding:3px 10px;border-radius:8px}
.txt{margin:10px 0 0;font-size:15px;overflow-wrap:anywhere}
.files{display:grid;gap:6px;margin-top:12px}
.file{display:flex;align-items:center;gap:8px;padding:10px 12px;border-radius:12px;font-size:14px;text-decoration:none;background:color-mix(in srgb,var(--sc) 9%,var(--card));min-height:44px;overflow-wrap:anywhere}
.file span:last-child{margin-left:auto;color:var(--mute)}
.slot{display:grid;grid-template-columns:52px 42px 1fr;gap:12px;align-items:center;padding:10px 12px;border-radius:16px;background:var(--card);border:1px solid var(--line);margin-bottom:6px}
.slot .t{font-size:13px;color:var(--mute);line-height:1.25;font-variant-numeric:tabular-nums}
.slot b{display:block;font-weight:600}.slot small{color:var(--mute);font-size:13px}
.slot.off{opacity:.55}.slot.off b{text-decoration:line-through}.slot .w{color:var(--amber);font-size:13px;font-weight:600;display:block}
.res{display:flex;align-items:center;gap:12px;text-decoration:none;padding:12px;border-radius:16px;background:var(--card);border:1px solid var(--line);margin-bottom:6px;min-height:56px}
.res .r{flex:1}.res b{display:block;font-weight:600;overflow-wrap:anywhere}.res small{color:var(--mute);font-size:13px}.res .go{color:var(--kid);font-weight:700;font-size:13px;white-space:nowrap}
.week{display:grid;grid-template-columns:repeat(7,minmax(0,1fr));gap:6px;margin-bottom:12px}
.wd{text-align:center;border-radius:14px;padding:8px 0;font-size:12px;color:var(--mute);border:1px dashed var(--line)}
.wd.on{background:var(--kid);color:#fff;border:0;font-weight:700}
.wd.today{outline:2px solid var(--ink);outline-offset:2px}
.fb{display:flex;gap:14px;align-items:center}
.fb .day{width:58px;flex:none;text-align:center;border-radius:14px;padding:8px 0;background:color-mix(in srgb,var(--kid) 14%,var(--card));font:600 15px Outfit,sans-serif}
.fb .day small{display:block;font:400 11px Inter,sans-serif;color:var(--mute)}
.fb b{font-size:17px}.fb .meta{color:var(--mute);font-size:13.5px}
.cal{display:flex;gap:14px;align-items:center}
.pg{width:54px;flex:none;border-radius:12px;overflow:hidden;text-align:center;border:1px solid var(--line)}
.pg .m{background:var(--kid);color:#fff;font-size:11px;padding:2px 0}.pg .d{font:600 22px Outfit,sans-serif;padding:2px 0 4px}
.cal small{display:block;color:var(--mute);font-size:13px}
.empty{color:var(--mute);text-align:center;padding:18px}
footer{color:var(--mute);font-size:13px;text-align:center;margin-top:26px}
.today-badge{font-size:11px;font-weight:700;color:var(--kid)}
@media(prefers-reduced-motion:no-preference){.card,.res,.slot{transition:transform .12s}.res:active,.file:active{transform:scale(.98)}}
</style>
</head>
<body>
<header><div class="wrap">
  <div class="hi"><div class="av">__INI__</div><div><h1>Hi __NAME__</h1><div class="sub" id="today">__LVL__ · class __CLS__</div></div></div>
  <div class="next"><div class="k">Next up</div><div id="next"><p>Loading…</p></div></div>
  <a class="pro" href="https://e020000a.index-education.net/pronote/mobile.eleve.html" target="_blank" rel="noopener">🎓 Open my Pronote ↗</a>
</div></header>
<nav aria-label="Sections"><a href="#homework">📚 Homework</a><a href="#school">🕗 School day</a><a href="#material">📂 Material</a><a href="#football">⚽ Football</a><a href="#calendar">🗓️ Calendar</a></nav>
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

document.getElementById('today').textContent = `__LVL__ · class __CLS__ · ${DN[now.getDay()]} ${now.getDate()} ${MO[now.getMonth()]}`;

// homework
const hw = DATA.homework.filter(h => h.due >= today).sort((a, b) => a.due.localeCompare(b.due));
$('hw').innerHTML = hw.length ? hw.map(h => {
  const [i, n, c] = sj(h.subject), d = days(h.due);
  const t = d <= 1 ? 'var(--red)' : d <= 3 ? 'var(--amber)' : 'var(--mute)';
  const files = (h.files || []).map(f => `<a class="file" href="${PRONOTE}" target="_blank" rel="noopener"><span>${/\.mp3$/i.test(f) ? '🎧' : '📎'}</span><span>${esc(f)}</span><span>↗</span></a>`).join('');
  return `<div class="card" style="--sc:${c}"><div class="top"><div class="ico">${i}</div><div class="nm">${esc(n)}</div><span class="due" style="--t:${t}">${esc(rel(h.due))}</span></div>${h.test ? '<span class="test">⚠ Test</span>' : ''}<p class="txt" dir="${ar(h.text) ? 'rtl' : 'auto'}">${esc(h.text)}</p>${files ? `<div class="files">${files}</div>` : ''}</div>`;
}).join('') : '<div class="card empty">No homework due. Nice! 🎉</div>';

// timetable
const tt = DATA.timetable;
$('ttdate').textContent = tt.length ? fmt(tt[0].date) : '';
$('tt').innerHTML = tt.length ? tt.map(r => {
  const [i, n, c] = sj(r.subject);
  const w = r.status ? `<span class="w">⚠ ${esc(r.status === 'Prof absent' ? 'Teacher absent' : r.status === 'Cours annulé' ? 'Class cancelled' : r.status)}</span>` : '';
  return `<div class="slot${r.status ? ' off' : ''}" style="--sc:${c}"><div class="t">${esc(r.start)}<br>${esc(r.end)}</div><div class="ico">${i}</div><div><b>${esc(n)}</b>${r.teacher || r.room ? `<small>${esc([r.teacher, r.room].filter(Boolean).join(' · '))}</small>` : ''}${w}</div></div>`;
}).join('') : '<div class="card empty">No lessons.</div>';

// resources
$('res').innerHTML = DATA.resources.length ? DATA.resources.map(r => {
  const [i, n, c] = sj(r.subject), ok = r.url && /^https?:\/\//.test(r.url);
  return `<a class="res" style="--sc:${c}" href="${esc(ok ? r.url : PRONOTE)}" target="_blank" rel="noopener"><div class="ico">${i}</div><div class="r"><b>${esc(r.name)}</b><small>${esc(n)} · ${esc(fmt(r.date))}${ok ? '' : ' · in Pronote'}</small></div><span class="go">${ok ? 'Open ↗' : 'Pronote ↗'}</span></a>`;
}).join('') : '<div class="card empty">No new material.</div>';

// football
const fbs = DATA.football.slice().sort((a, b) => ((a.dayNum - now.getDay() + 7) % 7) - ((b.dayNum - now.getDay() + 7) % 7));
$('fweek').innerHTML = ['S','M','T','W','T','F','S'].map((l, i) => `<div class="wd${DATA.football.some(f => f.dayNum === i) ? ' on' : ''}${i === now.getDay() ? ' today' : ''}" aria-label="${DN[i]}">${l}</div>`).join('');
$('fb').innerHTML = fbs.length ? fbs.map(f => {
  const isToday = f.dayNum === now.getDay();
  const time = f.gather ? `Be there ${f.gather} · starts ${f.start}${f.end ? ' · ends ' + f.end : ''}` : `${f.start}${f.end ? ' – ' + f.end : ''}`;
  return `<div class="card fb"><div class="day">${DN[f.dayNum].slice(0,3)}<small>${isToday ? 'today' : ''}</small></div><div><b>${esc(time)}</b><div class="meta">📍 ${esc(f.place)}${f.kit ? ' · 👕 ' + esc(f.kit) : ''}${f.note ? ' · ' + esc(f.note) : ''}</div></div></div>`;
}).join('') : '<div class="card empty">No training saved yet.</div>';

// calendar
const cal = DATA.agenda.filter(a => a.end >= today);
$('cal').innerHTML = cal.length ? cal.map(a => {
  const d = U(a.start);
  const icon = exam(a) ? '📝' : a.start !== a.end ? '🏖️' : '📌';
  return `<div class="card cal"><div class="pg"><div class="m">${MO[d.getUTCMonth()]}</div><div class="d">${d.getUTCDate()}</div></div><div><b>${icon} ${esc(a.title)}</b><small>${a.start !== a.end ? 'until ' + esc(fmt(a.end)) : esc(rel(a.start))}${a.time ? ' · ' + esc(a.time) : ''}</small></div></div>`;
}).join('') : '';

// next up
const nx = [];
hw.filter(h => h.test).forEach(h => nx.push([h.due, 0, `${rel(h.due)}: ${sj(h.subject)[1]} test`]));
DATA.agenda.filter(a => a.start >= today && exam(a)).forEach(a => nx.push([a.start, 0, `${rel(a.start)}: ${a.title}${a.time ? ' · ' + a.time : ''}`]));
hw.filter(h => !h.test).slice(0, 1).forEach(h => nx.push([h.due, 2, `${rel(h.due)}: ${sj(h.subject)[1]} homework`]));
for (let i = 0; i < 7; i++) { const d = add(today, i), f = DATA.football.find(x => x.dayNum === U(d).getUTCDay()); if (f) { nx.push([d, 1, `${rel(d)}: ⚽ ${f.gather ? 'be there ' + f.gather : 'training ' + f.start} at ${f.place}`]); break; } }
nx.sort((a, b) => a[0].localeCompare(b[0]) || a[1] - b[1]);
$('next').innerHTML = nx.length ? nx.slice(0, 2).map(x => `<p>${esc(x[2])}</p>`).join('') : '<p>Nothing planned. Enjoy! 🎉</p>';
}
</script>
</body>
</html>
"""

for name, k in KIDS.items():
    data = {
        "homework": [h for h in D["homework"] if h["kid"] == name],
        "timetable": [t for t in D["timetable"] if t["kid"] == name],
        "football": [f for f in D["football"] if f["kid"] == name],
        "resources": [r for r in D["resources"] if r["kid"] == name],
        "agenda": [a for a in D["agenda"] if a["who"] in (name, "Both")],
    }
    out = (TEMPLATE.replace("__NAME__", name).replace("__COLOR__", k["color"]).replace("__DEEP__", k["deep"])
           .replace("__CLS__", k["cls"]).replace("__LVL__", k["lvl"]).replace("__INI__", k["ini"])
           .replace("__UPDATED__", "Sun 20 Dec 2026, 2 PM")
           .replace("__DATA__", json.dumps(data, ensure_ascii=False).replace("</", "<\\/")))
    open(f"/home/user/fd/kid_{name.lower()}.html", "w").write(out)
    print(name, len(out))
