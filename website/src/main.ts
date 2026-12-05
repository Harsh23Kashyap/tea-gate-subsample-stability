import "./base.css";
import "./style.css";
import { loadData, type Dataset, type Draw, type StudyData } from "./data";
import { readPrefs, writePrefs } from "./prefs";
import { downloadJson } from "./export";
import { Playback, reducedMotion } from "./playback";

const PREFS_KEY = "tea-gate-prefs";
const SAVED = { dataset: "kruskal_wallis", draw: 0 };
const EXPORT_CLAIMS = ["C1", "C5", "C6", "C9"];
const PLAY_STEPS = 40;

const $ = <T extends HTMLElement>(sel: string) => document.querySelector<T>(sel)!;
const status = $("#status");
const errorBox = $("#error");
const app = $("#app");

let data: StudyData;
let current = { ...SAVED };
let playback: Playback | undefined;
let playStart = 0;
let wired = false;
let railWidth = 0;
let railUnit = 0;

const rootPx = () => parseFloat(getComputedStyle(document.documentElement).fontSize) || 16;

function el(tag: string, attrs: Record<string, string> = {}, text?: string): HTMLElement {
  const node = document.createElement(tag);
  for (const [k, v] of Object.entries(attrs)) node.setAttribute(k, v);
  if (text !== undefined) node.textContent = text;
  return node;
}

// p-values in the style of the paper's Table 3: leading decimal point, exponent form below .001.
function fmtP(p: number): string {
  if (p >= 0.001) return p.toPrecision(3).replace(/^0\./, ".");
  const [m, e] = p.toExponential(2).split("e");
  return `${m}e-${String(Math.abs(Number(e))).padStart(2, "0")}`;
}

function dataset(key: string): Dataset {
  return data.datasets.find((d) => d.key === key) ?? data.datasets[0];
}

function testFor(ds: Dataset, passes: boolean): string {
  return passes ? ds.parametric_test : ds.rank_test;
}

function gateText(passes: boolean): string {
  return passes ? "passes, every check above .05" : "fails, a check below .05";
}

function checkName(raw: string, ds: Dataset): string {
  if (raw === "levene") return `Levene, ${ds.outcome} across ${ds.group} groups`;
  const m = raw.match(/^shapiro\[(.+?)\|(.+?)=(.+)\]$/);
  return m ? `Shapiro-Wilk, ${m[1]} within ${m[2]} = ${m[3]}` : raw;
}

function num(text: string): HTMLElement {
  return el("span", { class: "num" }, text);
}

function renderClaims(): void {
  const byId = new Map(data.claims.map((c) => [c.id, c]));
  document.querySelectorAll<HTMLElement>("[data-claim]").forEach((node) => {
    const c = byId.get(node.dataset.claim!);
    node.textContent = "";
    if (c) node.append(c.text + " ", el("span", { class: "cid" }, `${c.id}, ${c.label}`));
  });
  const list = $("#claim-list");
  list.textContent = "";
  for (const c of data.claims) {
    const li = el("li");
    li.append(el("p", { class: "claim" }, c.text), el("p", { class: "files" }, `${c.id}, ${c.label}. Files: ${c.evidence.join(", ")}`));
    list.append(li);
  }
}

function renderDatasetOptions(): void {
  const box = $("#dataset-options");
  box.textContent = "";
  for (const ds of data.datasets) {
    const label = el("label");
    const input = el("input", { type: "radio", name: "dataset", value: ds.key, "data-dataset": ds.key }) as HTMLInputElement;
    input.checked = ds.key === current.dataset;
    input.addEventListener("change", () => select(ds.key, current.draw));
    label.append(input, document.createTextNode(ds.label.replace(" tutorial", "")));
    box.append(label);
  }
}

function svgEl(tag: string, attrs: Record<string, string | number>): SVGElement {
  const node = document.createElementNS("http://www.w3.org/2000/svg", tag);
  for (const [k, v] of Object.entries(attrs)) node.setAttribute(k, String(v));
  return node;
}

function svgText(cls: string, x: number, y: number, text: string, anchor = "start"): SVGElement {
  const node = svgEl("text", { class: cls, x, y, "text-anchor": anchor });
  node.textContent = text;
  return node;
}

// Places "parametric side" right of the cut, on two lines when one does not fit. Returns the number of lines used.
function placeParametricLabel(svg: SVGSVGElement, cut: number, W: number, u: number): number {
  const one = svgText("side-label", cut + 0.5 * u, 1.25 * u, "parametric side") as SVGTextElement;
  svg.append(one);
  if (cut + 0.5 * u + one.getComputedTextLength() <= W - 0.25 * u) return 1;
  one.remove();
  const first = svgText("side-label", cut + 0.4 * u, 1.25 * u, "parametric") as SVGTextElement;
  svg.append(first, svgText("side-label", cut + 0.4 * u, 2.35 * u, "side"));
  return 2;
}

// The viewBox matches the drawn width in CSS pixels and every offset is in rem, so the rail grows with the reader's text size.
// Under 36rem of width every other decade is labelled and the caption takes two lines, which fits down to the 18rem minimum width.
function renderRail(): void {
  const svg = $("#rail") as unknown as SVGSVGElement;
  const desc = svg.querySelector("desc")!;
  svg.replaceChildren(desc);
  const u = rootPx();
  const W = Math.round(svg.getBoundingClientRect().width) || 45 * u;
  railWidth = W;
  railUnit = u;
  const narrow = W < 36 * u;
  const x0 = (narrow ? 1 : 1.5) * u, x1 = W - x0;
  const xOf = (p: number) => x0 + ((Math.log10(Math.max(p, 1e-6)) + 6) / 6) * (x1 - x0);
  const cut = xOf(data.run.alpha);
  svg.append(svgText("side-label", x0 + 0.5 * u, 1.25 * u, "rank-based side"));
  const labelLines = placeParametricLabel(svg, cut, W, u);
  const top = (labelLines === 1 ? 2.5 : 3.6) * u, gap = 4.5 * u, n = data.datasets.length;
  const bottom = top + gap * n;
  desc.after(svgEl("rect", { class: "shade", x: x0, y: top - 0.5 * u, width: cut - x0, height: bottom - top + 0.5 * u }));
  data.datasets.forEach((ds, i) => {
    const y = top + i * gap;
    svg.append(svgText(`rail-name${ds.key === current.dataset ? " is-selected" : ""}`, x0 + 0.5 * u, y + 0.75 * u, ds.label));
    svg.append(svgEl("line", { class: "baseline", x1: x0, x2: x1, y1: y + 2.6 * u, y2: y + 2.6 * u }));
    const d = ds.draws.map((r) => `M${xOf(r.p_min).toFixed(1)} ${(y + 1.5 * u).toFixed(1)}V${(y + 3.7 * u).toFixed(1)}`).join("");
    svg.append(svgEl("path", { class: "ticks", d }));
    const fx = xOf(ds.full_gate.p_min);
    svg.append(svgEl("line", { class: "full", x1: fx, x2: fx, y1: y + 1.1 * u, y2: y + 4.1 * u }));
    if (ds.key === current.dataset) {
      const r = ds.draws[current.draw];
      svg.append(svgEl("rect", { class: "selected", x: xOf(r.p_min) - 0.3 * u, y: y + 1 * u, width: 0.6 * u, height: 3.2 * u, rx: 2 }));
    }
  });
  svg.append(svgEl("line", { class: "cut", x1: cut, x2: cut, y1: top - 0.5 * u, y2: bottom + 0.4 * u }));
  svg.append(svgEl("line", { class: "axis", x1: x0, x2: x1, y1: bottom + 0.4 * u, y2: bottom + 0.4 * u }));
  const labels = ["10⁻⁶", "10⁻⁵", "10⁻⁴", "10⁻³", "10⁻²", "10⁻¹", "1"];
  labels.forEach((t, k) => {
    const x = x0 + (k / (labels.length - 1)) * (x1 - x0);
    svg.append(svgEl("line", { class: "axis", x1: x, x2: x, y1: bottom + 0.4 * u, y2: bottom + 0.8 * u }));
    if (!narrow || k % 2 === 0) svg.append(svgText("axis-label", x, bottom + 2 * u, t, k === 0 ? "start" : k === labels.length - 1 ? "end" : "middle"));
  });
  svg.append(svgText("axis-label cut-label", cut, bottom + 3.4 * u, ".05 cut", "middle"));
  const caption = narrow ? ["smallest assumption-check", "p-value, log scale"] : ["smallest assumption-check p-value, log scale"];
  caption.forEach((line, k) => svg.append(svgText("axis-label", x0, bottom + (4.8 + 1.4 * k) * u, line)));
  const H = Math.round(bottom + (5.6 + 1.4 * (caption.length - 1)) * u);
  svg.setAttribute("viewBox", `0 0 ${W} ${H}`);
  svg.setAttribute("height", String(H));
  const ds = dataset(current.dataset);
  desc.textContent = `Three rails share one log p-value axis with the .05 cut drawn across. Selected: ${ds.label}, draw ${current.draw}, smallest check p ${fmtP(ds.draws[current.draw].p_min)}, full data ${fmtP(ds.full_gate.p_min)}.`;
  const region = svg.parentElement!;
  $("#rail-scroll").hidden = region.scrollWidth <= region.clientWidth + 1;
}

function compareRow(what: string, full: Node | string | null, draw: Node | string, failSide?: [boolean, boolean]): HTMLElement {
  const row = el("div", { class: "compare-row" });
  const cell = (content: Node | string, tag: string, shaded: boolean, extra = "") => {
    const node = el("div", { class: `val${extra}` });
    node.append(el("span", { class: "tag" }, `${tag}: `));
    const inner = el("span", shaded ? { class: "fail-side" } : {});
    inner.append(content);
    node.append(inner);
    return node;
  };
  row.append(el("div", { class: "what" }, what),
    full === null ? cell("reference", "Full data", false, " ref") : cell(full, "Full data", !!failSide?.[0]),
    cell(draw, "This draw", !!failSide?.[1]));
  return row;
}

function changedText(flag: boolean): string {
  return flag ? "changed" : "unchanged";
}

function renderEvidence(): void {
  const ds = dataset(current.dataset);
  const r = ds.draws[current.draw];
  const box = $("#evidence");
  box.textContent = "";
  const head = el("div", { class: "compare-row head" });
  head.append(el("div", {}, "Property"), el("div", {}, "Full data"), el("div", {}, `This draw (id ${r.draw})`));
  const rows = el("span");
  rows.append(num(`${r.kept} of ${ds.rows}`), document.createTextNode("; removed "), el("span", { class: "rows-list" }, r.removed.join(", ")));
  box.append(
    head,
    compareRow("Rows used", num(`all ${ds.rows}`), rows),
    compareRow("Smallest check p-value", num(fmtP(ds.full_gate.p_min)), num(fmtP(r.p_min))),
    compareRow("Gate", gateText(ds.full_gate.passes), gateText(r.passes), [!ds.full_gate.passes, !r.passes]),
    compareRow("Test the rule picks", testFor(ds, ds.full_gate.passes), `${testFor(ds, r.passes)}, ${r.selection_flip ? "a changed choice" : "the same choice"}`),
    compareRow(".05 conclusion, gated procedure", null, changedText(r.gated_conclusion_flip)),
    compareRow(".05 conclusion, gate-free control", null, changedText(r.rank_conclusion_flip)),
  );
  $("#evidence-context").textContent = `Record: ${ds.source.file}`;
  $("#evidence-title").textContent = `Draw ${r.draw} of the ${ds.label} against the full data`;
  const checks = $("#full-checks");
  checks.textContent = "";
  for (const [name, p] of Object.entries(ds.full_gate.checks)) {
    const li = el("li");
    li.append(document.createTextNode(`${checkName(name, ds)}: `), num(fmtP(p)));
    checks.append(li);
  }
}

function renderSaved(): void {
  const ds = dataset(SAVED.dataset);
  const r = ds.draws[SAVED.draw];
  const box = $("#saved-body");
  box.textContent = "";
  const dl = el("dl", { class: "pair-list" });
  const pair = (k: string, v: Node | string) => { const dd = el("dd"); dd.append(v); dl.append(el("dt", {}, k), dd); };
  pair("Tutorial", `${ds.label}, ${ds.outcome} by ${ds.group}`);
  pair("Draw", num(`id ${r.draw}, ${r.kept} of ${ds.rows} rows`));
  pair("Smallest check p", num(`${fmtP(r.p_min)}, full data ${fmtP(ds.full_gate.p_min)}`));
  pair("Test", r.passes === ds.full_gate.passes
    ? `gate ${r.passes ? "passes" : "fails"} on both, so ${testFor(ds, r.passes)}`
    : `${testFor(ds, r.passes)} on this draw, ${testFor(ds, ds.full_gate.passes)} on the full data`);
  pair(".05 conclusion", `${changedText(r.gated_conclusion_flip)} with the gate, ${changedText(r.rank_conclusion_flip)} without it`);
  box.append(dl);
}

function renderControls(): void {
  const ds = dataset(current.dataset);
  const max = ds.draws.length - 1;
  const input = $("#draw") as HTMLInputElement;
  input.max = String(max);
  input.value = String(current.draw);
  ($("#prev") as HTMLButtonElement).disabled = current.draw <= 0;
  ($("#next") as HTMLButtonElement).disabled = current.draw >= max;
  $("#draw-range").textContent = `Ids run from 0 to ${max}.`;
  const changed = ds.draws.some((r) => r.gated_conclusion_flip || r.rank_conclusion_flip);
  ($("#jump-changed") as HTMLButtonElement).disabled = !changed;
  $("#jump-note").textContent = changed ? "" : "No draw of this tutorial changed its .05 conclusion (C6).";
  document.querySelectorAll<HTMLInputElement>("#dataset-options input").forEach((i) => { i.checked = i.value === current.dataset; });
}

function select(key: string, draw: number): void {
  const ds = dataset(key);
  current = { dataset: ds.key, draw: Math.max(0, Math.min(Number.isInteger(draw) ? draw : 0, ds.draws.length - 1)) };
  writePrefs(PREFS_KEY, current);
  renderControls();
  renderRail();
  renderEvidence();
}

function nextChanged(): void {
  const ds = dataset(current.dataset);
  const n = ds.draws.length;
  for (let k = 1; k <= n; k++) {
    const r: Draw = ds.draws[(current.draw + k) % n];
    if (r.gated_conclusion_flip || r.rank_conclusion_flip) { select(ds.key, r.draw); return; }
  }
}

function exportCard(): void {
  const ds = dataset(current.dataset);
  const r = ds.draws[current.draw];
  downloadJson(`tea-gate-draw-${ds.key}-${r.draw}.json`, {
    kind: "tea-gate-draw-card",
    dataset: ds.key,
    draw: r.draw,
    rows_total: ds.rows,
    rows_kept: r.kept,
    removed_rows: r.removed,
    draw_p_min: r.p_min,
    draw_gate_passes: r.passes,
    full_p_min: ds.full_gate.p_min,
    full_gate_passes: ds.full_gate.passes,
    test_full: testFor(ds, ds.full_gate.passes),
    test_draw: testFor(ds, r.passes),
    selection_flip: r.selection_flip,
    gated_conclusion_flip: r.gated_conclusion_flip,
    rank_conclusion_flip: r.rank_conclusion_flip,
    source: ds.source,
  }, data, EXPORT_CLAIMS);
}

function setupPlayback(): void {
  const playBtn = $("#play") as HTMLButtonElement;
  const state = $("#playstate");
  const showReduced = () => {
    playBtn.hidden = reducedMotion.matches;
    $("#reduced-note").hidden = !reducedMotion.matches;
  };
  showReduced();
  reducedMotion.addEventListener("change", showReduced);
  playback = new Playback(PLAY_STEPS, 250, (i) => {
    const ds = dataset(current.dataset);
    select(ds.key, Math.min(playStart + i, ds.draws.length - 1));
  }, (s) => { state.textContent = s; });
  playBtn.addEventListener("click", () => {
    if (reducedMotion.matches) return;
    playStart = current.draw;
    playback!.reset();
    playback!.play();
  });
  $("#pause").addEventListener("click", () => playback!.pause());
}

function wire(): void {
  if (wired) return;
  wired = true;
  $("#prev").addEventListener("click", () => select(current.dataset, current.draw - 1));
  $("#next").addEventListener("click", () => select(current.dataset, current.draw + 1));
  $("#draw").addEventListener("change", (e) => select(current.dataset, Number((e.target as HTMLInputElement).value)));
  $("#jump-changed").addEventListener("click", nextChanged);
  $("#export").addEventListener("click", exportCard);
  $("#open-saved").addEventListener("click", (e) => {
    e.preventDefault();
    select(SAVED.dataset, SAVED.draw);
    const target = $("#inspect-title");
    target.scrollIntoView({ block: "start" });
    target.focus({ preventScroll: true });
  });
  // The rail title is observed too: a text-size change alters its height even when the rail keeps its width.
  const rail = $("#rail") as unknown as SVGSVGElement;
  const ro = new ResizeObserver(() => {
    const w = Math.round(rail.getBoundingClientRect().width);
    if (w && (w !== railWidth || rootPx() !== railUnit)) renderRail();
  });
  ro.observe(rail);
  ro.observe($("#rail-title"));
  setupPlayback();
}

function render(d: StudyData): void {
  data = d;
  const saved = readPrefs<{ dataset: unknown; draw: unknown }>(PREFS_KEY, SAVED);
  const key = typeof saved.dataset === "string" && d.datasets.some((x) => x.key === saved.dataset) ? saved.dataset : SAVED.dataset;
  const draw = typeof saved.draw === "number" ? saved.draw : SAVED.draw;
  renderClaims();
  renderSaved();
  current = { dataset: key, draw };
  renderDatasetOptions();
  wire();
  select(key, draw);
}

async function start(): Promise<void> {
  status.setAttribute("aria-busy", "true");
  status.textContent = "Loading saved results";
  errorBox.hidden = true;
  try {
    const d = await loadData();
    app.hidden = false;
    render(d);
    app.setAttribute("data-ready", "");
    status.setAttribute("aria-busy", "false");
    status.textContent = "Loaded";
  } catch {
    app.hidden = true;
    status.setAttribute("aria-busy", "false");
    status.textContent = "";
    errorBox.hidden = false;
  }
}

$("#retry").addEventListener("click", () => void start());
void start();
