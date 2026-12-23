import { reactive } from "vue";

export const store = reactive({ ready: false, data: null });

const SIGNS = { Ari: "Aries", Tau: "Taurus", Gem: "Gemini", Can: "Cancer", Leo: "Leo",
  Vir: "Virgo", Lib: "Libra", Sco: "Scorpio", Sag: "Sagittarius", Cap: "Capricorn",
  Aqu: "Aquarius", Pis: "Pisces" };

const HOUSE_NAMES = ["First", "Second", "Third", "Fourth", "Fifth", "Sixth", "Seventh",
  "Eighth", "Ninth", "Tenth", "Eleventh", "Twelfth"];
const HOUSES = ["1st", "2nd", "3rd", "4th", "5th", "6th", "7th", "8th", "9th", "10th", "11th", "12th"];

export const POINTS = { "medium coeli": "Midheaven", "imum coeli": "IC",
  "true north lunar node": "North Node", "true south lunar node": "South Node",
  "mean lilith": "Lilith", "white moon": "Selena", "mean priapus": "Priapus" };

export const BODY = { sun: "Sun", earth: "Earth", nnode: "North Node", snode: "South Node",
  moon: "Moon", mercury: "Mercury", venus: "Venus", mars: "Mars", jupiter: "Jupiter",
  saturn: "Saturn", uranus: "Uranus", neptune: "Neptune", pluto: "Pluto" };

export const SYSTEM = { astro: "Astrology", hd: "Human Design", asteroid: "Asteroids",
  bazi: "BaZi", matrix: "Destiny Matrix", numerology: "Numerology" };

export const ORDER = ["astro", "hd", "asteroid", "bazi", "matrix", "numerology"];

export const KINDS = [
  ["sign", "Signs"], ["planet", "Planets"], ["house", "Houses"], ["aspect", "Aspects"],
  ["gate", "Gates"], ["centre", "Centres"], ["authority", "Authorities"], ["type", "Types"],
  ["element", "Elements"], ["point", "Points"], ["number", "Numbers"], ["arcana", "Arcana"],
];

const MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"];

export const cap = (text) => (text ? text.charAt(0).toUpperCase() + text.slice(1) : "");
export const signName = (code) => SIGNS[code] || code || "";
export const pointName = (key) => POINTS[key.replace(/_/g, " ")] || cap(key.replace(/_/g, " "));
export const shorten = (text, max) =>
  text && text.length > max ? text.slice(0, max - 1).trimEnd() + "…" : text || "";

export const shortDate = (iso) => {
  if (!iso) return "";
  const [y, m, d] = iso.split("-");
  return `${+d} ${MONTHS[+m - 1]} ${y}`;
};

export function houseNumber(raw) {
  const head = String(raw).split("_")[0];
  const i = HOUSE_NAMES.indexOf(head);
  return i >= 0 ? i + 1 : 0;
}

export function human(key) {
  const parts = key.split(".");
  if (parts[0] === "astro" && parts[1] === "aspect") {
    const [a, b, kind] = parts[2].split("|");
    return `${a} ${kind} ${b}`;
  }
  if (parts[0] === "hd" && parts[1] === "center") return `Center · ${cap(parts[2].replace(/_/g, " "))}`;
  if (parts[0] === "hd" && parts[1] === "gate")
    return `${parts[2] === "p" ? "Conscious" : "Unconscious"} ${cap(parts[3].replace(/_/g, " "))} gate`;
  const tail = parts.slice(1).map((p) => p.replace(/_/g, " "));
  const label = tail.join(" ");
  if (POINTS[tail[0]]) return POINTS[tail[0]] + (tail[1] ? " " + tail[1] : "");
  return cap(label);
}

export function formatValue(v) {
  if (v === null || v === undefined) return "";
  if (typeof v === "string" && SIGNS[v]) return SIGNS[v];
  if (typeof v === "string" && /_House$/.test(v)) {
    const n = houseNumber(v);
    return n ? `${HOUSES[n - 1]} house` : v;
  }
  if (typeof v === "object" && "orb" in v) return `${v.orb.toFixed(2)}°`;
  if (typeof v === "object" && v.stem && v.branch) return `${v.stem}–${v.branch}`;
  if (typeof v === "object" && v.pinyin && v.element) return `${v.pinyin} ${v.element}`;
  if (typeof v === "string" || typeof v === "number" || typeof v === "boolean") return String(v);
  if (Array.isArray(v)) return v.join(", ");
  if (typeof v === "object" && v.sign && typeof v.position === "number")
    return `${signName(v.sign)} ${v.position.toFixed(2)}°`;
  if (typeof v === "object") return Object.entries(v).map(([a, b]) =>
    `${a} ${typeof b === "object" ? formatValue(b) : b}`).join(" · ");
  return String(v);
}

export const meaningOf = (factor) => (factor && factor.m.length ? factor.m[0] : null);

export async function load() {
  if (store.ready) return store.data;
  const data = await fetch("data.json").then((r) => r.json());
  store.data = data;
  store.ready = true;
  return data;
}
