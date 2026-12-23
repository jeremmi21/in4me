const SYSTEM = {
  astro: "Astrology", hd: "Human Design", asteroid: "Asteroids", bazi: "BaZi",
  matrix: "Destiny Matrix", numerology: "Numerology",
};
const ORDER = ["astro", "hd", "asteroid", "bazi", "matrix", "numerology"];
const SIGNS = { Ari: "Aries", Tau: "Taurus", Gem: "Gemini", Can: "Cancer", Leo: "Leo",
  Vir: "Virgo", Lib: "Libra", Sco: "Scorpio", Sag: "Sagittarius", Cap: "Capricorn",
  Aqu: "Aquarius", Pis: "Pisces" };
const HOUSE_NAMES = ["First", "Second", "Third", "Fourth", "Fifth", "Sixth", "Seventh",
  "Eighth", "Ninth", "Tenth", "Eleventh", "Twelfth"];
const HOUSES = ["1st", "2nd", "3rd", "4th", "5th", "6th",
  "7th", "8th", "9th", "10th", "11th", "12th"];
const BODY = { sun: "Sun", earth: "Earth", nnode: "North Node", snode: "South Node",
  moon: "Moon", mercury: "Mercury", venus: "Venus", mars: "Mars", jupiter: "Jupiter",
  saturn: "Saturn", uranus: "Uranus", neptune: "Neptune", pluto: "Pluto" };
const POINTS = { "medium coeli": "Midheaven", "imum coeli": "IC",
  "true north lunar node": "North Node", "true south lunar node": "South Node",
  "mean lilith": "Lilith", "white moon": "Selena", "mean priapus": "Priapus" };
const RENAMES = { "abs pos": "absolute longitude" };

const NAV = {
  key: "in4me-trail",
  read() {
    try { return JSON.parse(sessionStorage.getItem(this.key) || "[]"); } catch { return []; }
  },
  save(trail) { sessionStorage.setItem(this.key, JSON.stringify(trail.slice(-4))); },
  trail() { return this.read(); },
  visit(from, to) {
    let trail = this.read();
    const known = trail.findIndex((step) => step.hash === to);
    if (known >= 0) trail = trail.slice(0, known);
    else if (from && from.hash !== to) trail.push(from);
    this.save(trail);
  },
};

const shorten = (text, max) => (text.length > max ? text.slice(0, max - 1).trimEnd() + "…" : text);

let DATA = null;
let query = "";
let groupBy = "system";

const esc = (s) => String(s).replace(/[&<>"]/g, (c) =>
  ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
const cap = (s) => s.charAt(0).toUpperCase() + s.slice(1);
const pointName = (p) => POINTS[p.replace(/_/g, " ")] || cap(p.replace(/_/g, " "));
const MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"];
const shortDate = (iso) => {
  const [y, m, d] = iso.split("-");
  return `${+d} ${MONTHS[+m - 1]} ${y}`;
};
const signName = (code) => SIGNS[code] || code || "";

function human(k) {
  const parts = k.split(".");
  if (parts[0] === "astro" && parts[1] === "aspect") {
    const [a, b, kind] = parts[2].split("|");
    return `${a} ${kind} ${b}`;
  }
  if (parts[0] === "hd" && parts[1] === "center") return `Center · ${cap(parts[2].replace(/_/g, " "))}`;
  if (parts[0] === "hd" && parts[1] === "gate") {
    return `${parts[2] === "p" ? "Conscious" : "Unconscious"} ${cap(parts[3].replace(/_/g, " "))} gate`;
  }
  const tail = parts.slice(1).map((p) => p.replace(/_/g, " "));
  const label = tail.join(" ");
  if (POINTS[tail[0]]) return POINTS[tail[0]] + (tail[1] ? " " + tail[1] : "");
  return cap(RENAMES[label] || label);
}

function houseNumber(raw) {
  const head = String(raw).split("_")[0];
  const i = HOUSE_NAMES.indexOf(head);
  return i >= 0 ? i + 1 : 0;
}

function formatValue(v) {
  if (v === null || v === undefined) return "";
  if (typeof v === "string" && SIGNS[v]) return SIGNS[v];
  if (typeof v === "string" && /_House$/.test(v)) {
    const n = houseNumber(v);
    return n ? `${HOUSES[n - 1]} house` : v;
  }
  if (typeof v === "object" && v !== null && "orb" in v) return `${v.orb.toFixed(2)}°`;
  if (typeof v === "object" && v !== null && v.stem && v.branch) return `${v.stem}–${v.branch}`;
  if (typeof v === "object" && v !== null && v.pinyin && v.element) return `${v.pinyin} ${v.element}`;
  if (typeof v === "string" || typeof v === "number" || typeof v === "boolean") return String(v);
  if (Array.isArray(v)) return v.join(", ");
  if (typeof v === "object" && v.sign && typeof v.position === "number")
    return `${signName(v.sign)} ${v.position.toFixed(2)}°`;
  if (typeof v === "object") return Object.entries(v).map(([a, b]) =>
    `${a} ${typeof b === "object" ? formatValue(b) : b}`).join(" · ");
  return String(v);
}

const badge = (status) =>
  `<span class="badge${status === "approved" ? " approved" : ""}">${esc(status)}</span>`;
const meaningFor = (item) => (item && item.m.length ? item.m[0] : null);

function footer() {
  const total = DATA.factors.length;
  const meanings = DATA.factors.reduce((a, f) => a + f.m.length, 0);
  return `<footer class="page">
    <span>${total} factors · ${meanings} meanings · <a href="#/factors">audit</a></span>
    <span>generated ${esc(DATA.generated)}</span>
  </footer>`;
}

function crumbs() {
  return `<div class="crumbs" id="crumbs"></div>`;
}

function paintCrumbs() {
  const el = document.getElementById("crumbs");
  if (!el) return;
  const h1 = document.querySelector("#app h1");
  const current = h1 ? h1.innerText : "in4me";
  const here = location.hash || "#/today";
  const trail = NAV.trail().filter((step) => step.hash !== here);
  const parts = [`<a href="#/today">in4me</a>`];
  trail.slice(-2).forEach((step, i, list) => {
    const isParent = i === list.length - 1;
    parts.push(`<a href="${step.hash}" class="crumb-step" title="${esc(step.label)}">${isParent ? "← " : ""}${esc(shorten(step.label, 26))}</a>`);
  });
  parts.push(`<span title="${esc(current)}">${esc(shorten(current, 34))}</span>`);
  el.innerHTML = parts.join('<span class="sep">/</span>');
}

function row({ title, value, note, href }) {
  const tag = href ? "a" : "div";
  const attr = href ? ` href="${href}"` : "";
  return `<${tag} class="row"${attr}>
    <div class="row-main">
      <div class="row-title">${title}</div>
      ${note ? `<div class="row-note">${note}</div>` : ""}
    </div>
    ${value ? `<div class="row-value">${value}</div>` : ""}
  </${tag}>`;
}

function screenToday() {
  const t = DATA.today;
  const byKey = new Map(DATA.factors.map((f) => [f.k, f]));
  const groups = [
    ["standing", "Standing · days to months"],
    ["passing", "Passing · a day or two"],
    ["lunar", "Lunar · hours"],
  ];
  const body = groups.map(([id, label]) => {
    const list = t.groups[id];
    if (!list.length) return "";
    return `<div class="group"><div class="group-label">${label} · ${list.length}</div>
      ${list.map((c) => {
        const src = byKey.get(`astro.${c.natal}.sign`) || byKey.get(`asteroid.${c.natal}`);
        const m = meaningFor(src);
        const when = c.exact
          ? `${c.exactOrb > 0.3 ? "closest" : "exact"} ${esc(shortDate(c.exact))}${c.window ? ` · until ${esc(shortDate(c.window[1]))}` : ""}`
          : "";
        return row({
          title: `${cap(c.transit)}${c.retrograde ? " R" : ""} <span class="accent">${esc(c.aspect)}</span> natal ${esc(pointName(c.natal))}`,
          value: `${c.orb.toFixed(2)}°`,
          note: [when, m ? esc(m.t) : ""].filter(Boolean).join(" — "),
          href: src ? `#/factors/${encodeURIComponent(src.k)}` : "",
        });
      }).join("")}
    </div>`;
  }).join("");

  return `${crumbs([{ label: "in4me", href: "#/today" }, { label: "today" }])}
    <h1>Today</h1>
    <p class="sub">${esc(t.date)} · Sun <span class="mono">${t.sun.pos.toFixed(2)}°</span>
      ${esc(signName(t.sun.sign))} · Moon <span class="mono">${t.moon.pos.toFixed(2)}°</span>
      ${esc(signName(t.moon.sign))}</p>
    ${body || `<p class="empty">No contacts within orb today.</p>`}
    ${footer()}`;
}

const KINDS = [
  ["sign", "Signs"], ["planet", "Planets"], ["house", "Houses"], ["aspect", "Aspects"],
  ["gate", "Gates"], ["centre", "Centres"], ["authority", "Authorities"], ["type", "Types"],
  ["element", "Elements"], ["point", "Points"], ["number", "Numbers"], ["arcana", "Arcana"],
];

let TERM_OF = new Map();

function screenReference() {
  const written = DATA.terms.length;
  const blocks = KINDS.map(([kind, label]) => {
    const list = DATA.terms.filter((t) => t.kind === kind);
    if (!list.length) return "";
    const index = kind === "gate"
      ? `<a class="row" href="#/gates"><div class="row-main">
           <div class="row-title">All 64 gates</div>
           <div class="row-note">King Wen order, classical names, behavioural readings</div>
         </div><div class="row-value">64</div></a>`
      : "";
    return `<div class="group">
      <div class="group-label">${label} · ${list.length}</div>
      ${index}
      ${list.map((t) => `<a class="row" href="#/reference/${t.id}">
        <div class="row-main">
          <div class="row-title">${esc(t.title)}</div>
          <div class="row-note">${esc(t.definition.length > 96 ? t.definition.slice(0, 93) + "…" : t.definition)}</div>
        </div>
        <div class="row-value${t.appearances.length ? "" : " dim"}">${t.appearances.length || "—"}</div>
      </a>`).join("")}
    </div>`;
  }).join("");

  return `${crumbs()}
    <h1>Reference</h1>
    <p class="sub">${written} terms written · the glossary behind every reading</p>
    <input class="search" id="q" type="search" placeholder="search terms" aria-label="Search terms" value="${esc(query)}">
    ${blocks || `<p class="empty">No terms yet. Add them in corpus/terms.json.</p>`}
    ${footer()}`;
}

function screenTerm(id) {
  const term = DATA.terms.find((t) => t.id === id);
  if (!term) return screenReference();
  const byKey = new Map(DATA.factors.map((f) => [f.k, f]));
  const badgeText = term.provenance === "sourced" ? "sourced" : "gloss";

  return `${crumbs()}
    <h1>${esc(term.title)}</h1>
    <p class="sub">${esc(term.kind)} · ${term.appearances.length} appearance${term.appearances.length === 1 ? "" : "s"} in this chart
      <span class="badge${term.provenance === "sourced" ? " approved" : ""}">${badgeText}</span></p>

    <div class="prose"><p>${esc(term.definition)}</p></div>

    <div class="group">
      <div class="group-label">Where it comes from</div>
      <div class="prose"><p>${esc(term.lineage)}</p></div>
    </div>

    <div class="group">
      <div class="group-label">Not this</div>
      <p class="aside">${esc(term.not)}</p>
    </div>

    <div class="group">
      <div class="group-label">In this chart · ${term.appearances.length}</div>
      ${term.appearances.length ? term.appearances.map((k) => {
        const f = byKey.get(k);
        if (!f) return "";
        const m = meaningFor(f);
        return row({
          title: esc(human(f.k)),
          value: esc(formatValue(f.v)),
          note: m ? esc(m.t) : "",
          href: `#/factors/${encodeURIComponent(k)}`,
        });
      }).join("") : `<p class="empty">This term does not appear in the chart.</p>`}
    </div>

    <p class="source-note">${esc(term.source_note)}</p>
    ${footer()}`;
}

function screenGates() {
  const active = DATA.gates.filter((g) => g.active.length).length;
  return `${crumbs([{ label: "in4me", href: "#/today" }, { label: "gates" }])}
    <h1>Gates</h1>
    <p class="sub">64 hexagrams, King Wen order · ${active} carry an activation in this chart</p>
    <div class="group">
      ${DATA.gates.map((g) => `<a class="row gate${g.active.length ? "" : " quiet"}" href="#/gates/${g.n}">
        <div class="row-main">
          <div class="row-title"><span class="gnum">${String(g.n).padStart(2, "0")}</span> ${esc(g.classical)}${g.hd_name && g.hd_name !== g.classical ? ` <span class="hint">${esc(g.hd_name)}</span>` : ""}</div>
          ${g.tags.length ? `<div class="row-note">${esc(g.tags.join(" · "))}</div>` : ""}
        </div>
        <div class="row-value${g.active.length ? "" : " dim"}">${g.active.length ? g.active.length : "—"}</div>
      </a>`).join("")}
    </div>
    ${footer()}`;
}

function screenGate(n) {
  const gate = DATA.gates.find((g) => g.n === Number(n));
  if (!gate) return screenGates();
  const byKey = new Map(DATA.factors.map((f) => [f.k, f]));
  return `${crumbs([
      { label: "in4me", href: "#/today" },
      { label: "gates", href: "#/gates" },
      { label: String(gate.n) },
    ])}
    <h1>${esc(gate.classical)}</h1>
    <p class="sub">Gate ${gate.n} · I Ching hexagram ${gate.n}${gate.hd_name && gate.hd_name !== gate.classical ? ` · Human Design calls it <em>${esc(gate.hd_name)}</em>` : ""} · ${gate.active.length} activation${gate.active.length === 1 ? "" : "s"}</p>
    ${gate.behaviour ? `<p class="kicker"><span class="said">Behavioural reading, unsourced.</span> ${esc(cap(gate.behaviour))}.</p>` : `<p class="kicker">No behavioural reading authored for this gate yet.</p>`}
    ${gate.tags.length ? `<p class="sub">tags · ${esc(gate.tags.join(" · "))}</p>` : ""}
    <div class="group">
      <div class="group-label">Activations</div>
      ${gate.active.length ? gate.active.map((a) => {
        const f = byKey.get(a.key);
        const m = f ? meaningFor(f) : null;
        return row({
          title: `${esc(cap(a.layer))} ${esc(BODY[a.body] || cap(a.body))} <span class="hint">line ${esc(a.line)}</span>`,
          value: f ? esc(String(f.v)) : "",
          note: m ? esc(m.t) : "",
          href: `#/factors/${encodeURIComponent(a.key)}`,
        });
      }).join("") : `<p class="empty">This gate is not activated in the chart. <a href="#/gates">Back to gates.</a></p>`}
    </div>
    ${footer()}`;
}

function screenCalendar() {
  const today = DATA.today.date;
  const events = DATA.calendar.events.filter((e) => e.exact >= today);
  const months = new Map();
  for (const e of events) {
    const key = e.exact.slice(0, 7);
    if (!months.has(key)) months.set(key, []);
    months.get(key).push(e);
  }
  const blocks = [...months.entries()].map(([key, list]) => {
    const [y, m] = key.split("-");
    return `<div class="group">
      <div class="group-label">${MONTHS[+m - 1]} ${y} · ${list.length}</div>
      ${list.map((e) => row({
        title: `${cap(e.transit)} <span class="accent">${esc(e.aspect)}</span> natal ${esc(pointName(e.natal))}`,
        value: shortDate(e.exact).split(" ").slice(0, 2).join(" "),
        note: `${esc(shortDate(e.start))} → ${esc(shortDate(e.end))} · orb ${e.exact_orb.toFixed(2)}°${e.ongoing ? " · open now" : ""}`,
      })).join("")}
    </div>`;
  }).join("");

  return `${crumbs([{ label: "in4me", href: "#/today" }, { label: "calendar" }])}
    <h1>Calendar</h1>
    <p class="sub">${events.length} exact contacts in the next twelve months · Jupiter to Pluto, Mars included</p>
    ${blocks || `<p class="empty">Nothing goes exact in the next year.</p>`}
    ${footer()}`;
}

function screenRead() {
  const essays = DATA.readings;
  return `${crumbs()}
    <h1>Read</h1>
    <p class="sub">${DATA.paths.length} paths · ${essays.length} essays</p>
    <div class="group">
      <div class="group-label">Paths</div>
      ${DATA.paths.map((path) => `<a class="row" href="#/read/${path.id}">
        <div class="row-main">
          <div class="row-title">${esc(path.title)}</div>
          <div class="row-note">${esc(path.subtitle)}</div>
        </div>
        <div class="row-value">${path.steps.length}</div>
      </a>`).join("")}
    </div>
    <div class="group">
      <div class="group-label">Essays</div>
      ${essays.map((r) => `<a class="row" href="#/readings/${r.id}">
        <div class="row-main">
          <div class="row-title">${esc(r.title)}</div>
          <div class="row-note">${esc(r.kicker)}</div>
        </div>
      </a>`).join("")}
    </div>
    ${footer()}`;
}

function screenPath(id) {
  const path = DATA.paths.find((p) => p.id === id);
  if (!path) return screenRead();
  const href = (step) => step.type === "term" ? `#/reference/${step.id}`
    : step.type === "gate" ? `#/gates/${step.id}` : `#/readings/${step.id}`;
  return `${crumbs()}
    <h1>${esc(path.title)}</h1>
    <p class="sub">${esc(path.subtitle)} · ${path.steps.length} steps</p>
    <div class="group">
      ${path.steps.map((step, i) => `<a class="row step" href="${href(step)}">
        <div class="row-main">
          <div class="row-title"><span class="stepnum">${String(i + 1).padStart(2, "0")}</span> ${esc(step.title)}</div>
          <div class="row-note">${esc(step.note)}</div>
        </div>
        <div class="row-value dim">${esc(step.sub)}</div>
      </a>`).join("")}
    </div>
    ${footer()}`;
}

function screenReadings() {
  return `${crumbs([{ label: "in4me", href: "#/today" }, { label: "readings" }])}
    <h1>Readings</h1>
    <p class="sub">${DATA.readings.length} long-form pieces, each built from factors in this knowledge base</p>
    <div class="group">
      ${DATA.readings.map((r) => `<a class="row" href="#/readings/${r.id}">
        <div class="row-main">
          <div class="row-title">${esc(r.title)}</div>
          <div class="row-note">${esc(r.kicker)}</div>
        </div>
        <div class="row-value dim">${r.sources.length}</div>
      </a>`).join("")}
    </div>
    ${footer()}`;
}

function screenReading(id) {
  const r = DATA.readings.find((x) => x.id === id);
  if (!r) return screenReadings();
  const byKey = new Map(DATA.factors.map((f) => [f.k, f]));
  const chips = r.sources.map((k) => {
    const f = byKey.get(k);
    if (!f) return "";
    return `<a class="chip" href="#/factors/${encodeURIComponent(k)}">${esc(f.k)}
      <span class="chip-v">${esc(formatValue(f.v))}</span></a>`;
  }).join("");

  return `${crumbs([
      { label: "in4me", href: "#/today" },
      { label: "readings", href: "#/readings" },
      { label: r.title.toLowerCase() },
    ])}
    <article>
      <h1>${esc(r.title)}</h1>
      <p class="kicker">${esc(r.kicker)}</p>
      <div class="prose">${r.body.map((p) => `<p>${esc(p)}</p>`).join("")}</div>
    </article>
    <div class="group">
      <div class="group-label">Built from</div>
      <div class="chips">${chips}</div>
    </div>
    ${footer()}`;
}

function screenChart() {
  return `${crumbs([{ label: "in4me", href: "#/today" }, { label: "chart" }])}
    <h1>Chart</h1>
    <p class="sub">Natal wheel, Placidus houses, ${DATA.counts.astro} factors</p>
    <figure><img src="wheel.svg" alt="Natal chart wheel for ${esc(DATA.person.name)}"></figure>
    <figcaption>${esc(DATA.person.date)} · ${esc(DATA.person.time)} · ${esc(DATA.person.city)}</figcaption>
    <figure><img src="map.svg" alt="Radial map of the knowledge base by system"></figure>
    <figcaption>Every factor by system; dots mark factors with a meaning.</figcaption>
    ${footer()}`;
}

function factorRow(f, inHouse) {
  const m = meaningFor(f);
  const title = inHouse && /\.house$/.test(f.k)
    ? human(f.k).replace(/ house$/, "")
    : human(f.k);
  return row({
    title: esc(title),
    value: inHouse && /\.house$/.test(f.k) ? "" : esc(formatValue(f.v)),
    note: m ? esc(m.t) : "",
    href: `#/factors/${encodeURIComponent(f.k)}`,
  });
}

function matches(f, q) {
  if (!q) return true;
  return f.k.toLowerCase().includes(q) ||
    formatValue(f.v).toLowerCase().includes(q) ||
    f.m.some((m) => m.t.toLowerCase().includes(q));
}

function screenFactors(by) {
  const q = query.trim().toLowerCase();
  const mode = by || "system";
  const toggle = `<div class="seg">
      <a href="#/factors" class="${mode === "system" ? "on" : ""}">by system</a>
      <a href="#/factors?by=house" class="${mode === "house" ? "on" : ""}">by house</a>
    </div>`;

  let blocks = "";
  let total = 0;

  if (mode === "house") {
    for (let n = 1; n <= 12; n++) {
      const cusp = DATA.factors.find((f) => f.k === `astro.house.${n}.cusp`);
      const members = DATA.factors.filter((f) => {
        if (!/\.house$/.test(f.k) || typeof f.v !== "string" || !/_House$/.test(f.v)) return false;
        return houseNumber(f.v) === n && matches(f, q);
      });
      if (!members.length && !(cusp && matches(cusp, q))) continue;
      total += members.length;
      blocks += `<details class="acc"${q ? " open" : ""}>
        <summary>
          <div class="row-main"><div class="row-title">${HOUSES[n - 1]} house
            ${cusp ? `<span class="hint">${esc(signName(cusp.v.sign))} on the cusp</span>` : ""}</div></div>
          <div class="row-value dim">${members.length}</div>
          <span class="chev"></span>
        </summary>
        <div class="acc-body">
          ${cusp && matches(cusp, q) ? factorRow(cusp) : ""}
          ${members.map((f) => factorRow(f, true)).join("")}
        </div>
      </details>`;
    }
  } else {
    for (const s of ORDER.filter((x) => DATA.counts[x])) {
      const list = DATA.factors.filter((f) => f.s === s && matches(f, q));
      if (!list.length) continue;
      total += list.length;
      blocks += `<details class="acc"${q ? " open" : ""}>
        <summary>
          <div class="row-main"><div class="row-title">${SYSTEM[s] || s}</div></div>
          <div class="row-value dim">${list.length}</div>
          <span class="chev"></span>
        </summary>
        <div class="acc-body">${list.map(factorRow).join("")}</div>
      </details>`;
    }
  }

  const emptyState = mode === "house"
    ? `<p class="empty">Nothing in the houses matches “${esc(query)}”. <a href="#/factors?by=house" id="clear">Clear the search.</a></p>`
    : `<p class="empty">Nothing matches “${esc(query)}”. <a href="#/factors" id="clear">Clear the search.</a></p>`;

  return `${crumbs([{ label: "in4me", href: "#/today" }, { label: "factors", href: "#/factors" }])}
    <h1>Factors</h1>
    <p class="sub">${mode === "house"
      ? `${total} placements in 12 houses · ${DATA.factors.length} factors`
      : `${total} of ${DATA.factors.length} · search keys, values and meanings`}</p>
    <input class="search" id="q" type="search" placeholder="search factors" aria-label="Search factors" value="${esc(query)}">
    ${toggle}
    ${blocks || emptyState}
    ${footer()}`;
}

function screenFactor(key) {
  const f = DATA.factors.find((x) => x.k === key);
  if (!f) return `${crumbs([{ label: "in4me", href: "#/today" }, { label: "factors", href: "#/factors" }, { label: "missing" }])}
    <h1>Not found</h1><p class="sub">No factor with that key.</p>
    <p><a href="#/factors">Back to factors.</a></p>`;

  const meanings = f.m.map((m) => `<div class="row">
      <div class="row-main">
        <div class="row-title">${esc(m.t)}${badge(m.st)}</div>
        <div class="row-note">${esc(m.a)}</div>
      </div></div>`).join("");

  return `${crumbs([
      { label: "in4me", href: "#/today" },
      { label: "factors", href: "#/factors" },
      { label: f.s },
      { label: human(f.k).toLowerCase() },
    ])}
    <h1>${esc(human(f.k))}</h1>
    <p class="sub">${SYSTEM[f.s] || f.s} · ${esc(f.c)}
      ${f.m.length ? "· " + f.m.length + " meaning" + (f.m.length > 1 ? "s" : "") : ""}</p>
    <div class="group">
      <div class="group-label">Value</div>
      ${row({ title: `<span class="mono">${esc(f.k)}</span>`, value: esc(formatValue(f.v)) })}
    </div>
    ${TERM_OF.has(f.k) ? `<p class="sub"><a href="#/reference/${TERM_OF.get(f.k).id}">Read the term: ${esc(TERM_OF.get(f.k).title)} →</a></p>` : ""}
    <div class="group">
      <div class="group-label">Meanings</div>
      ${meanings || `<p class="empty">No meaning yet. Add one in corpus/meanings.jsonl.</p>`}
    </div>
    ${footer()}`;
}

function screenThemes() {
  return `${crumbs([{ label: "in4me", href: "#/today" }, { label: "themes" }])}
    <h1>Themes</h1>
    <p class="sub">One life question, answered by every system at once</p>
    <div class="group">
      ${DATA.themes.map((t) => row({
        title: esc(t.title),
        value: String(t.keys.length),
        note: esc(t.note),
        href: `#/themes/${t.id}`,
      })).join("")}
    </div>
    ${footer()}`;
}

function screenTheme(id) {
  const t = DATA.themes.find((x) => x.id === id);
  if (!t) return screenThemes();
  const byKey = new Map(DATA.factors.map((f) => [f.k, f]));
  const reading = DATA.readings.find((r) => r.id === id);
  return `${crumbs([
      { label: "in4me", href: "#/today" },
      { label: "themes", href: "#/themes" },
      { label: t.title.toLowerCase() },
    ])}
    <h1>${esc(t.title)}</h1>
    <p class="sub">${esc(t.note)}</p>
    ${reading ? `<p class="sub"><a href="#/readings/${reading.id}">Read the long form →</a></p>` : ""}
    <div class="group">
      ${t.keys.map((k) => {
        const f = byKey.get(k);
        if (!f) return "";
        const m = meaningFor(f);
        return row({
          title: `${esc(human(f.k))} <span class="badge">${esc(SYSTEM[f.s] || f.s)}</span>`,
          value: esc(formatValue(f.v)),
          note: m ? esc(m.t) : "",
          href: `#/factors/${encodeURIComponent(k)}`,
        });
      }).join("")}
    </div>
    ${footer()}`;
}

function render(fromStep, isBack) {
  const app = document.getElementById("app");
  const raw = location.hash.replace(/^#\/?/, "");
  const [path, qs] = raw.split("?");
  const parts = path.split("/");
  const route = parts[0] || "reference";
  const param = parts.length > 1 ? decodeURIComponent(parts.slice(1).join("/")) : "";
  const params = new URLSearchParams(qs || "");

  let html;
  if (route === "read" && param) html = screenPath(param);
  else if (route === "read") html = screenRead();
  else if (route === "readings" && param) html = screenReading(param);
  else if (route === "readings") html = screenRead();
  else if (route === "reference" && param) html = screenTerm(param);
  else if (route === "reference") html = screenReference();
  else if (route === "gates" && param) html = screenGate(param);
  else if (route === "gates") html = screenGates();
  else if (route === "calendar") html = screenCalendar();

  else if (route === "chart") html = screenChart();
  else if (route === "factors" && param) html = screenFactor(param);
  else if (route === "factors") html = screenFactors(params.get("by"));
  else if (route === "themes" && param) html = screenTheme(param);
  else if (route === "themes") html = screenThemes();
  else if (route === "today") html = screenToday();
  else html = screenReference();

  app.innerHTML = html;
  paintCrumbs();

  for (const a of document.querySelectorAll("nav.top a")) {
    if (a.getAttribute("href").replace("#/", "") === route) a.setAttribute("aria-current", "page");
    else a.removeAttribute("aria-current");
  }

  const q = document.getElementById("q");
  if (q) {
    q.addEventListener("input", (e) => {
      query = e.target.value;
      const pos = e.target.selectionStart;
      const target = location.hash;
      render();
      const next = document.getElementById("q");
      if (next) { next.focus(); next.setSelectionRange(pos, pos); }
    });
  }
  const clear = document.getElementById("clear");
  if (clear) clear.addEventListener("click", () => { query = ""; });
}

function cursorMode() {
  const q = new URLSearchParams(location.search).get("dot");
  if (q) return q;
  return localStorage.getItem("in4me-dot") || "native";
}

function cursor() {
  if (!window.matchMedia("(pointer: fine)").matches) return;
  if (cursorMode() === "native") { document.body.classList.add("native"); return; }
  document.body.classList.add("canvas-dot");

  // The pointer is drawn on a canvas that never moves: only its pixels change.
  // A moving DOM element gets re-rasterised every frame, which is what flickers.
  const dpr = window.devicePixelRatio || 1;
  const layer = document.createElement("canvas");
  layer.className = "cursor-layer";
  document.body.appendChild(layer);
  document.body.classList.add("nocursor");
  const ctx = layer.getContext("2d");

  const calm = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  const RADIUS = 3;          // 6px across
  const PRESSED = 4 / 3;     // 8px across
  const EASE_MS = 180;
  const PINK = "#ff4a8d";

  let x = innerWidth / 2, y = innerHeight / 2, tx = x, ty = y, raf = 0;
  let scale = 1, from = 1, to = 1, t0 = 0;
  let lastX = -99, lastY = -99, lastR = 0;

  const resize = () => {
    layer.width = Math.max(1, Math.round(innerWidth * dpr));
    layer.height = Math.max(1, Math.round(innerHeight * dpr));
    layer.style.width = innerWidth + "px";
    layer.style.height = innerHeight + "px";
    lastX = lastY = -99;
  };
  resize();
  addEventListener("resize", resize);

  const easeOut = (p) => 1 - Math.pow(1 - p, 3);

  const draw = (now) => {
    if (to !== from) {
      const p = Math.min(1, (now - t0) / EASE_MS);
      scale = from + (to - from) * easeOut(p);
      if (p === 1) { from = to; scale = to; }
    }
    const r = RADIUS * scale;
    const dx = x * dpr, dy = y * dpr, dr = r * dpr;
    const pad = Math.ceil(Math.max(dr, lastR * dpr) + 2);
    ctx.clearRect(lastX * dpr - pad, lastY * dpr - pad, pad * 2, pad * 2);
    ctx.beginPath();
    ctx.arc(dx, dy, dr, 0, Math.PI * 2);
    ctx.fillStyle = PINK;
    ctx.fill();
    lastX = x; lastY = y; lastR = r;
  };

  const loop = (now) => {
    x += (tx - x) * 0.4;
    y += (ty - y) * 0.4;
    draw(now);
    const settled = Math.abs(tx - x) < 0.2 && Math.abs(ty - y) < 0.2 && from === to;
    if (settled) { x = tx; y = ty; draw(now); raf = 0; return; }
    raf = requestAnimationFrame(loop);
  };

  const kick = () => { if (!raf) raf = requestAnimationFrame(loop); };
  const move = (e) => { tx = e.clientX; ty = e.clientY; kick(); };

  addEventListener("pointermove", move, { passive: true });
  addEventListener("pointerrawupdate", move, { passive: true });
  const grow = (target) => {
    if (calm) { from = to = scale = target; kick(); return; }
    from = scale; to = target; t0 = performance.now(); kick();
  };
  document.addEventListener("pointerdown", () => grow(PRESSED));
  document.addEventListener("pointerup", () => grow(1));
  addEventListener("pointerleave", () => { ctx.clearRect(0, 0, layer.width, layer.height); lastX = lastY = -99; });
  addEventListener("blur", () => { ctx.clearRect(0, 0, layer.width, layer.height); lastX = lastY = -99; });

  draw(performance.now());
}

function boot() {
  document.getElementById("nav").innerHTML = [
    ["reference", "Reference"], ["read", "Read"], ["today", "Today"],
    ["calendar", "Calendar"], ["chart", "Chart"],
  ].map(([id, label]) => `<a href="#/${id}">${label}</a>`).join("") +
    '<a href="/app/#/profile">Profile</a>';

  sessionStorage.removeItem("in4me-trail");
  fetch("data.json").then((r) => r.json()).then((data) => {
    DATA = data;
    for (const term of DATA.terms) for (const key of term.appearances) TERM_OF.set(key, term);
    let lastStep = location.hash || "#/today";
    window.addEventListener("hashchange", () => {
      const target = location.hash || "#/today";
      // the DOM still holds the page being left: read its title before repainting
      const from = { hash: lastStep, label: document.querySelector("#app h1")?.innerText || "in4me" };
      NAV.visit(from, target);
      render();
      lastStep = target;
    });
    render();
    cursor();
  }).catch(() => {
    document.getElementById("app").innerHTML =
      '<p class="empty">data.json is missing. Run <span class="mono">python export_web.py</span>.</p>';
  });
}

boot();
