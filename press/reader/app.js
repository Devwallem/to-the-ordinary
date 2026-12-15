"use strict";

const {meta, texts, ui, times, refs} = JSON.parse(document.getElementById("book").textContent);
const languages = Object.keys(meta);
const $ = id => document.getElementById(id);
const page = $("page");
const root = document.documentElement;
const mobile = window.matchMedia("(max-width: 760px)");
const desktop = window.matchMedia("(min-width: 1101px)");
const short = lang => lang === "zh" ? "中文" : lang.toUpperCase();
const locale = lang => lang === "zh" ? "zh-Hans" : lang;
const dir = lang => lang === "ar" ? "rtl" : "ltr";
const tag = lang => `lang="${locale(lang)}" dir="${dir(lang)}"`;
const pad = n => String(n).padStart(2, "0");
const esc = s => String(s).replaceAll("&", "&amp;").replaceAll("<", "&lt;")
  .replaceAll(">", "&gt;").replaceAll('"', "&quot;");
const icon = name => `<svg aria-hidden="true" class="icon"><use href="#${name}"/></svg>`;
const name = (n, lang) => n === 11 ? meta[lang][6] : texts[lang][n][0].slice(2);
const label = (n, lang) => n === 0 ? meta[lang][4] : n === 10 ? meta[lang][5] : n === 11 ? "⁂" : pad(n);
const noteButton = n => `<button class="ref" data-note="${n}" aria-haspopup="dialog"
  aria-label="${esc(meta[first][6])} ${n}">[${n}]</button>`;
const inline = s => esc(s).replace(/\*\*(.+?)\*\*/g, "<strong>$1</strong>")
  .replace(/\[(\d+)\]/g, (_, n) => noteButton(n));
const locate = {};
texts.zh.forEach((parts, c) => parts.forEach((block, i) => {
  for (const [, n] of block.matchAll(/\[(\d+)\]/g)) locate[n] ??= `#${c}.${i}`;
}));

const preferred = navigator.languages.map(code => code.split("-")[0]);
let first = preferred.find(code => languages.includes(code)) || "en";
let other = "";
let dark = window.matchMedia("(prefers-color-scheme: dark)").matches;
let size = 0, chapter = 0, rounds = 10, lesson = 0;
let L = ui[first];

function describe(el, words) {
  el.setAttribute("aria-label", words);
  el.title = words;
}

function option(value, words, lang) {
  return `<option value="${value}" ${tag(lang)}>${esc(words)}</option>`;
}

function options() {
  for (const id of ["first", "other"]) {
    const select = $(id);
    const main = id === "first";
    const choices = languages.filter(lang => main || lang !== first);
    select.innerHTML = (main ? "" : option("", L.single, first)) +
      choices.map(lang => option(lang, meta[lang][9], lang)).join("");
    const value = main ? first : other;
    select.value = value;
    const cap = select.previousElementSibling.previousElementSibling;
    cap.textContent = mobile.matches
      ? (value ? short(value) : first === "zh" ? "对读" : "＋")
      : (value ? meta[value][9] : L.compare);
    cap.dir = dir(value || first);
    cap.lang = locale(value || first);
    select.parentNode.title = main ? L.primary : L.compare;
    describe(select, main ? L.primary : L.compare);
  }
  $("flip").disabled = !other;
  for (const [key, text] of Object.entries({
    open:meta[first][3], flip:L.swap, smaller:L.smaller, larger:L.larger
  })) describe($(key), text);
  updateTheme();
  zoom();
}

function updateTheme() {
  root.classList.toggle("dark", dark);
  $("theme").innerHTML = icon(dark ? "day" : "night");
  describe($("theme"), dark ? L.day : L.night);
}

function zoom() {
  root.style.setProperty("--size", 1 + size * .1);
  $("smaller").disabled = size <= -2;
  $("larger").disabled = size >= 5;
}

function closeButton() {
  return `<button class="close" aria-label="${esc(L.close)}" autofocus>${icon("close")}</button>`;
}

function index() {
  const m = meta[first];
  const links = Array.from({length:12}, (_, n) => `<a href="#${n}"
    ${n === chapter ? 'aria-current="page"' : ""}><span>${n < 11 ? pad(n) : "⁂"}</span>
    <span>${esc(name(n, first))}</span></a>`).join("");
  const content = `<div class="crest"><svg aria-hidden="true"><use href="#arch"/></svg>
    <h2 dir="auto">${esc(m[0])}</h2><p dir="ltr">Astra6.3</p></div>
    <nav class="toc" aria-label="${esc(m[3])}"><div class="caption">${m[3]}</div>${links}</nav>
    <div class="colophon"><p>${esc(L.disclosure)}</p></div>`;
  $("rail").innerHTML = content;
  $("contents").innerHTML = closeButton() + content;
  $("contents").setAttribute("aria-label", m[3]);
  if (desktop.matches) {
    const active = $("rail").querySelector("[aria-current]");
    const rect = active.getBoundingClientRect();
    if (rect.top < 0 || rect.bottom > innerHeight) {
      $("rail").scrollTop += rect.top - innerHeight * .5;
    }
  }
}

function external(n) {
  const [title, , url] = refs[n];
  return `<a class="external" href="${esc(url)}" target="_blank" rel="noreferrer noopener" dir="auto">${esc(title)} ${icon("link")}</a>`;
}

function sourceDetail(n) {
  return first === "zh" || other === "zh"
    ? `<p lang="zh-Hans" dir="ltr">${esc(refs[n][1])}</p>` : "";
}

function note(n) {
  $("note").innerHTML = `${closeButton()}<h2 id="note-head">${meta[first][6]} · ${n}</h2>
    <div dir="ltr">${external(n)}${sourceDetail(n)}
    <p class="hostname">${esc(new URL(refs[n][2]).hostname)}</p></div>`;
  $("note").showModal();
}

function sources() {
  return `<div class="row opening" id="p0">${columns(lang =>
    `<h1>${meta[lang][6]}</h1><p class="biblio">${meta[lang][8]}</p>`)}</div>` +
    Object.keys(refs).map(n => `<div class="source" id="p${n}">
    <span class="num">${pad(n)}</span><div dir="ltr">${external(n)}${sourceDetail(n)}</div>
    <a href="${locate[n]}" aria-label="${esc(name(+locate[n].split(".")[0].slice(1), first))}"
       title="${esc(name(+locate[n].split(".")[0].slice(1), first))}">${icon(dir(first) === "rtl" ? "forward" : "back")}</a>
    </div>`).join("");
}

function columns(template) {
  return [first, other].filter(Boolean).map(lang =>
    `<div class="cell" ${tag(lang)}>${template(lang)}</div>`).join("");
}

function renderBlock(ch, i) {
  const block = texts.zh[ch][i];
  const type = i === 0 ? "opening" : block.startsWith("## ") ? "sub"
    : block.startsWith("> ") ? "verse" : "body";
  const contents = columns(lang => {
    const raw = texts[lang][ch][i];
    if (!i) return `<div class="mini">${label(ch, lang)}${other ? " · " + meta[lang][9] : ""}
        <small dir="ltr">Astra6.3</small></div><h1>${inline(raw.slice(2))}</h1>`;
    if (type === "sub") return `<h2>${inline(raw.slice(3))}</h2>`;
    if (type === "verse") return `<blockquote>${inline(raw.slice(2))}</blockquote>`;
    if (raw === "Astra6.3") return '<p class="signature" dir="ltr">Astra6.3</p>';
    return `<p>${inline(raw)}</p>`;
  });
  return `<section class="row ${type}" id="p${i}">${contents}</section>`;
}

function leaflet() {
  return [13, 10].map((item, i) => `<div class="row" id="p${34+i}">${columns(lang => {
    const m = meta[lang];
    return `<div class="leaf"><h2>${m[item]}</h2>` +
      (i ? `<p>${m[11]}</p><p>${m[12]}</p>`
         : `<p><strong>${m[14]}</strong>${m[16]}</p><p><strong>${m[15]}</strong>${m[17]}</p>
           <p>${m[18]}<br>${m[19]}<br>${m[20]}</p><p>${m[21]}</p>`) +
      "</div>";
  })}</div>`).join("");
}

function pool() {
  return `<figure id="pool" aria-labelledby="pool-title">
    <h3 id="pool-title">${esc(L.lesson)}</h3>
    <div class="choices">${[L.none,L.groupA,L.groupB].map((text, i) =>
      `<button data-lesson="${i}">${esc(text)}</button>`).join("")}</div>
    <div id="children" aria-live="polite"></div></figure>`;
}

function swim() {
  document.querySelectorAll("[data-lesson]").forEach((button, i) =>
    button.setAttribute("aria-pressed", String(i === lesson)));
  const counts = [lesson === 1 ? 9 : 8, lesson === 2 ? 7 : 2];
  $("children").innerHTML = counts.map((n, i) => {
    const seats = Array.from({length:10}, (_, j) =>
      `<i class="${j < [8,2][i] ? "base" : j < n ? "added" : ""}"></i>`).join("");
    return `<div class="split"><span>${i ? L.groupB : L.groupA}</span><b dir="ltr">${n} / 10</b></div>
      <div class="seats" aria-hidden="true">${seats}</div>`;
  }).join("") + `<div class="split total"><span>${L.learned}</span>
    <b dir="ltr">${counts[0] + counts[1]} / 20</b></div>`;
}

function chance() {
  // Two different experiments. In both, the event has probability 0.1 per trial.
  const path = f => Array.from({length:30}, (_, j) =>
    `${j ? "L" : "M"}${j*10},${100 - 100*f(Math.pow(.9, j+1))}`).join(" ");
  return `<figure id="chance" aria-labelledby="games">
    <h3 id="games">${esc(texts[first][6][6].slice(3))}</h3>
    <div aria-live="polite">
      <div class="gauge"><span><i></i>${L.win}</span><b id="won"></b></div>
      <div class="gauge"><span><i></i>${L.survive}</span><b id="kept"></b></div>
    </div>
    <svg class="plot" aria-hidden="true" viewBox="0 0 290 100" preserveAspectRatio="none" fill="none">
      <path d="M0 0H290M0 100H290M0 50H290" stroke="var(--line)" stroke-width=".7"/>
      <path d="${path(x => 1-x)}" stroke="var(--sea)" stroke-width="2.6" vector-effect="non-scaling-stroke"/>
      <path d="${path(x => x)}" stroke="var(--warm)" stroke-width="2.6" stroke-dasharray="6 3" vector-effect="non-scaling-stroke"/>
      <line id="pin" y1="0" y2="100" stroke="var(--low)" stroke-width="1.2" vector-effect="non-scaling-stroke"/>
      <ellipse id="up" fill="var(--sea)" rx="2.5" ry="3.1"/>
      <rect id="downPoint" width="5" height="6.2" fill="var(--warm)"/>
    </svg>
    <input type="range" min="1" max="30" step="1" id="rounds" value="${rounds}">
    <label class="split" for="rounds"><span>${L.rounds}</span><b dir="ltr" id="count"></b></label>
  </figure>`;
}

function trial() {
  const p = Math.pow(.9, rounds);
  const fmt = new Intl.NumberFormat(locale(first), {style:"percent", maximumFractionDigits:1});
  $("won").textContent = fmt.format(1-p);
  $("kept").textContent = fmt.format(p);
  $("count").textContent = `${rounds} / 30`;
  const x = 10 * (rounds - 1);
  $("pin").setAttribute("x1", x);
  $("pin").setAttribute("x2", x);
  $("up").setAttribute("cx", x);
  $("up").setAttribute("cy", 100*p);
  $("downPoint").setAttribute("x", x-2.5);
  $("downPoint").setAttribute("y", 100*(1-p)-3.1);
}

function diary() {
  const m = meta[first];
  const maximum = Math.max(...times.map(([a,b]) => a+b));
  const fmt = new Intl.NumberFormat(locale(first), {
    minimumFractionDigits:1,maximumFractionDigits:1
  });
  const bars = times.map(([a,b], i) =>
    `<div class="split"><span>${m[24+i]}</span><b>${m[28]}　${Math.round(a+b)}</b></div>
     <div class="track">${[a,b].map((value, k) =>
       `<span style="width:${value/maximum*100}%" aria-label="${esc(m[26+k])} ${fmt.format(value)}">${fmt.format(value)}</span>`
     ).join("")}</div>`).join("");
  return `<figure id="diary" aria-labelledby="diary-title"><h3 id="diary-title">${m[22]}</h3>
    <p>${m[23]}</p><div class="legend"><span><i></i>${m[26]}</span><span><i></i>${m[27]}</span></div>
    ${bars}<figcaption>${m[29]} ${m[30]} ${[31,32,33].map(noteButton).join("")}</figcaption></figure>`;
}

function reading() {
  let html = texts[first][chapter].map((_, i) => {
    let block = renderBlock(chapter, i);
    if (chapter === 4 && i === 21) block += pool();
    if (chapter === 6 && i === 10) block += chance();
    if (chapter === 8 && i === 24) block += diary();
    return block;
  }).join("");
  if (chapter === 10) html += leaflet();
  page.innerHTML = html + '<div class="endmark" aria-hidden="true">— ✧ —</div>';
  if ($("children")) swim();
  if ($("rounds")) {
    trial();
    $("rounds").addEventListener("input", e => {
      rounds = Number(e.target.value);
      trial();
    });
  }
}

function footer() {
  const prev = chapter - 1, next = chapter === 11 ? 0 : chapter + 1;
  document.querySelector("footer").innerHTML =
    (prev < 0 ? "" : `<a href="#${prev}"><span>${icon("back")} ${L.previous}</span>${esc(name(prev, first))}</a>`)
    + `<a href="#${next}"><span>${next ? L.next : meta[first][4]} ${icon("forward")}</span>${esc(name(next, first))}</a>`;
}

function progress() {
  const span = root.scrollHeight - innerHeight;
  $("progress").style.width = (span > 0 ? Math.max(0, Math.min(1, scrollY/span)) : 1) * 100 + "%";
}

function printChapter() {
  L = ui[first];
  root.lang = locale(first);
  root.dir = dir(first);
  root.classList.toggle("dual", Boolean(other));
  document.title = name(chapter, first) + " · " + meta[first][0] + " · Astra6.3";
  options();
  index();
  if (chapter === 11) page.innerHTML = sources();
  else reading();
  footer();
}

function changeAtSamePlace(action) {
  const y = document.querySelector("header").offsetHeight + 25;
  const block = Array.from(page.children).find(el => el.id && el.getBoundingClientRect().bottom > y);
  const box = block?.getBoundingClientRect();
  const position = box ? (y - box.top) / box.height : 0;
  action();
  if (block && $(block.id) && scrollY > 5) {
    const after = $(block.id).getBoundingClientRect();
    scrollBy(0, after.top + position * after.height - y);
  }
  progress();
}

function navigate(focus) {
  const match = /^#(\d{1,2})(?:\.(\d{1,2}))?$/.exec(location.hash);
  chapter = match && +match[1] <= 11 ? +match[1] : 0;
  printChapter();
  const target = match?.[2] && $("p" + Number(match[2]));
  if (target) target.scrollIntoView({block:"start"});
  else window.scrollTo(0, 0);
  if (focus) page.focus({preventScroll:true});
  progress();
}

$("theme").onclick = () => { dark = !dark; updateTheme(); };
$("smaller").onclick = () => changeAtSamePlace(() => { size--; zoom(); });
$("larger").onclick = () => changeAtSamePlace(() => { size++; zoom(); });
$("first").onchange = e => changeAtSamePlace(() => {
  if (e.target.value === other) other = first;
  first = e.target.value;
  printChapter();
});
$("other").onchange = e => changeAtSamePlace(() => {
  other = e.target.value;
  printChapter();
});
$("flip").onclick = () => changeAtSamePlace(() => {
  [first, other] = [other, first];
  printChapter();
});
$("open").onclick = () => {
  $("contents").showModal();
  const active = $("contents").querySelector("[aria-current]");
  if (active.getBoundingClientRect().bottom > innerHeight) active.scrollIntoView({block:"center"});
};
document.addEventListener("click", event => {
  const link = event.target.closest("a");
  const button = event.target.closest("button");
  if (link && link.getAttribute("href").startsWith("#")) {
    $("contents").close();
    if (link.hash === location.hash) {
      event.preventDefault();
      navigate(true);
    }
  } else if (button?.dataset.note) {
    note(button.dataset.note);
  } else if (button?.dataset.lesson) {
    lesson = +button.dataset.lesson;
    swim();
  } else if (button?.classList.contains("close")) {
    button.closest("dialog").close();
  } else if (event.target.nodeName === "DIALOG") {
    const rect = event.target.getBoundingClientRect();
    if (event.clientX < rect.left || event.clientX > rect.right ||
        event.clientY < rect.top || event.clientY > rect.bottom) event.target.close();
  }
});
mobile.addEventListener("change", options);
desktop.addEventListener("change", () => { if (desktop.matches) $("contents").close(); });
window.addEventListener("hashchange", () => navigate(true));
window.addEventListener("scroll", progress, {passive:true});
window.addEventListener("resize", progress, {passive:true});
history.scrollRestoration = "manual";
navigate(false);
