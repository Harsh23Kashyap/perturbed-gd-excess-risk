import "./base.css";
import "./site.css";
import { loadData, type StudyData } from "./data";
import { readPrefs, writePrefs } from "./prefs";
import { downloadJson } from "./export";
import { Playback, reducedMotion } from "./playback";

interface Cell {
  id: string; index: number; spectrum: string; mu: string; role: string; draws: string;
  q: string[]; paper: string[] | null; bound_violations: string; decision: string; claim_ids: string[]; evidence: string;
}
type Data = StudyData & { cells: Cell[] };

const PREFS_KEY = "perturbed-gd-prefs";
const status = document.querySelector<HTMLElement>("#status")!;
const errorBox = document.querySelector<HTMLElement>("#error")!;
const app = document.querySelector<HTMLElement>("#app")!;
const $ = <T extends HTMLElement>(sel: string) => document.querySelector<T>(sel)!;
let playback: Playback | undefined;

const label = (c: Cell) => `${c.spectrum === "isotropic" ? "Isotropic features" : "Decaying spectrum"}, μ = ${c.mu}`;
const esc = (s: string) => s.replace(/[&<>"]/g, (ch) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" })[ch]!);

function detail(c: Cell, heading: string): string {
  const paper = c.paper
    ? `${c.paper[0]} <span class="ci">[${c.paper[1]}, ${c.paper[2]}]</span>`
    : `<span class="muted">not part of the sealed control for this setting</span>`;
  return `<h3>${heading}: ${esc(label(c))} <span class="role">${c.role}</span></h3>
  <dl class="pair-list">
    <dt>Measured over second-order term (Q)</dt><dd class="fig accent">${c.q[0]} <span class="ci">[${c.q[1]}, ${c.q[2]}]</span></dd>
    <dt>Measured over the paper's term</dt><dd class="fig">${paper}</dd>
    <dt>Noise draws</dt><dd class="fig">${c.draws}</dd>
    <dt>Datasets above the Theorem 4.10 bound</dt><dd class="fig">${c.bound_violations} of 4</dd>
    <dt>Sealed decision</dt><dd>${c.decision}</dd>
    <dt>Claims</dt><dd class="fig">${c.claim_ids.join(", ")}</dd>
    <dt>Evidence</dt><dd><code>${esc(c.evidence)}</code></dd>
  </dl>`;
}

const X0 = 0.6, X1 = 1.4, TICKS = [0.6, 0.8, 0.9, 1.0, 1.1, 1.2, 1.4];

interface Layout { w: number; left: number; right: number; row: number; top: number; labelAbove: boolean; suffix: string; }
const WIDE: Layout = { w: 720, left: 210, right: 24, row: 44, top: 36, labelAbove: false, suffix: "wide" };
// Phone layout: labels sit above each row so the axis uses the full width.
const NARROW: Layout = { w: 340, left: 14, right: 14, row: 58, top: 30, labelAbove: true, suffix: "narrow" };

function chartSvg(cells: Cell[], selected: string, L: Layout): string {
  const sx = (v: number) => L.left + ((v - X0) / (X1 - X0)) * (L.w - L.left - L.right);
  const h = L.top + cells.length * L.row + 16;
  const tid = `chart-title-${L.suffix}`;
  let s = `<svg class="chart-${L.suffix}" viewBox="0 0 ${L.w} ${h}" width="${L.w}" height="${h}" role="img" aria-labelledby="${tid}"><title id="${tid}">Ratios of measured excess risk to the second-order term and to the paper's term, for 6 settings</title>`;
  s += `<rect class="band" x="${sx(0.9)}" y="${L.top - 8}" width="${sx(1.1) - sx(0.9)}" height="${cells.length * L.row}"/>`;
  for (const t of TICKS) s += `<line class="grid" x1="${sx(t)}" x2="${sx(t)}" y1="${L.top - 8}" y2="${L.top - 8 + cells.length * L.row}"/><text class="tick" x="${sx(t)}" y="${L.top - 14}" text-anchor="middle">${t.toFixed(1)}</text>`;
  cells.forEach((c, i) => {
    const y = L.labelAbove ? L.top + i * L.row + L.row - 18 : L.top + i * L.row + L.row / 2 - 8;
    const [q, lo, hi] = c.q.map(Number);
    const sel = c.id === selected ? " selected" : "";
    s += L.labelAbove
      ? `<text class="rowlabel${sel}" x="${L.left}" y="${y - 18}" text-anchor="start">${esc(label(c))}</text>`
      : `<text class="rowlabel${sel}" x="${L.left - 12}" y="${y + 4}" text-anchor="end">${esc(label(c))}</text>`;
    if (c.paper) {
      const p = Number(c.paper[0]);
      if (q - p > 0.1) s += `<path class="bracket-mark" d="M${sx(p)} ${y - 10} v-3 H${sx(q)} v3"/>`;
      s += `<circle class="paper-dot" cx="${sx(p)}" cy="${y}" r="6"/>`;
    }
    s += `<line class="q-ci" x1="${sx(lo)}" x2="${sx(hi)}" y1="${y}" y2="${y}"/><circle class="q-dot" cx="${sx(q)}" cy="${y}" r="5"/>`;
  });
  return s + "</svg>";
}

function chart(cells: Cell[], selected: string): string {
  return chartSvg(cells, selected, WIDE) + chartSvg(cells, selected, NARROW);
}

function table(cells: Cell[]): string {
  const rows = cells.map((c) => `<tr><th scope="row">${esc(label(c))}</th><td>${c.role}</td><td class="fig">${c.q[0]} [${c.q[1]}, ${c.q[2]}]</td><td class="fig">${c.paper ? `${c.paper[0]} [${c.paper[1]}, ${c.paper[2]}]` : "not reported"}</td></tr>`).join("");
  return `<caption>Measured over predicted, point and 95 percent interval</caption><thead><tr><th scope="col">Setting</th><th scope="col">Role</th><th scope="col">Q</th><th scope="col">Over the paper's term</th></tr></thead><tbody>${rows}</tbody>`;
}

function render(data: Data): void {
  const cells = data.cells;
  const prefs = readPrefs(PREFS_KEY, { selected: "isotropic-mu-0.01", compare: "decaying-mu-0.01" });
  const valid = (id: string, fb: string) => (cells.some((c) => c.id === id) ? id : fb);
  let selected = valid(String(prefs.selected), "isotropic-mu-0.01");
  let compare = valid(String(prefs.compare), "decaying-mu-0.01");
  const byId = (id: string) => cells.find((c) => c.id === id)!;

  $("#case-list").innerHTML = cells.map((c) => `<label class="case"><input type="radio" name="case" value="${c.id}" data-case="${c.id}"><span>${esc(label(c))}</span><span class="role">${c.role}</span></label>`).join("");
  const select = $<HTMLSelectElement>("#compare");
  select.innerHTML = cells.map((c) => `<option value="${c.id}">${esc(label(c))}</option>`).join("");
  $("#chart-table").innerHTML = table(cells);

  const update = () => {
    document.querySelectorAll<HTMLInputElement>("input[name=case]").forEach((r) => (r.checked = r.value === selected));
    select.value = compare;
    $("#case-detail").innerHTML = detail(byId(selected), "Selected");
    $("#compare-detail").innerHTML = compare === selected ? `<p class="muted">Pick a different setting to compare.</p>` : detail(byId(compare), "Compared");
    $("#chart").innerHTML = chart(cells, selected);
    writePrefs(PREFS_KEY, { selected, compare });
  };
  $("#case-list").addEventListener("change", (e) => { selected = (e.target as HTMLInputElement).value; update(); });
  select.addEventListener("change", () => { compare = select.value; update(); });

  $("#export").addEventListener("click", () => {
    const a = byId(selected), b = byId(compare);
    const ids = [...new Set(["C1", "C6", ...a.claim_ids, ...b.claim_ids])].sort();
    downloadJson(`perturbed-gd-comparison-${a.id}-vs-${b.id}.json`, { kind: "setting-comparison", selected: a, compared: b }, data, ids);
  });

  const play = $<HTMLButtonElement>("#play"), pause = $<HTMLButtonElement>("#pause"), state = $("#playstate");
  const syncMotion = () => { play.hidden = reducedMotion.matches; pause.hidden = reducedMotion.matches; state.hidden = reducedMotion.matches; };
  syncMotion();
  reducedMotion.addEventListener("change", syncMotion);
  playback = new Playback(cells.length, 1200, (i) => { selected = cells[i].id; update(); }, (s) => {
    state.textContent = s === "playing" ? "playing" : s === "paused" ? "paused" : "finished";
    pause.disabled = s !== "playing";
  });
  play.addEventListener("click", () => { playback!.jump(0); playback!.play(); });
  pause.addEventListener("click", () => playback!.pause());
  update();
}

async function start(): Promise<void> {
  status.setAttribute("aria-busy", "true");
  status.textContent = "Loading saved results";
  errorBox.hidden = true;
  try {
    const data = (await loadData()) as Data;
    if (!Array.isArray(data.cells) || data.cells.length === 0) throw new Error("no cells");
    render(data);
    app.setAttribute("data-ready", "");
    status.setAttribute("aria-busy", "false");
    status.textContent = "Saved results loaded";
  } catch {
    status.setAttribute("aria-busy", "false");
    status.textContent = "";
    errorBox.hidden = false;
  }
}

$("#retry").addEventListener("click", () => void start());
void start();
