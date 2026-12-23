// Chart and controls for the PageRank demo. The math is in pagerank.js.
// The chart is based on the bar charts in the paper: same pages, same order.
import { fillDeadEnds, groupShare, rank, topPages } from "./pagerank.js";

const SVG = "http://www.w3.org/2000/svg";
const GROUPS = {
  hub: { page: "hub", label: "hubs" },
  gate: { page: "gate", label: "gate" },
  sink: { page: "trap page (rank sink)", short: "trap", label: "trap", term: "(rank sinks)" },
  dangling: { page: "dead end (dangling)", label: "dead ends", term: "(dangling)" },
  normal: { page: "normal page", label: "normal pages" },
};
const TOP_OF_SCALE = 0.18; // a little above the highest bar at damping 1
const GROUP_GAP = 3; // in bar widths
const ANIMATION_MS = 200;
const ANNOUNCE_AFTER_MS = 700;

const $ = (id) => document.getElementById(id);
const percent = (value) => `${(value * 100).toFixed(1)}%`;
const reducedMotion = matchMedia("(prefers-reduced-motion: reduce)");

function element(name, attributes, parent, text) {
  const node = document.createElementNS(SVG, name);
  for (const [key, value] of Object.entries(attributes)) node.setAttribute(key, value);
  if (text !== undefined) node.textContent = text;
  parent.append(node);
  return node;
}

function start({ names, groups, matrix }) {
  const S = fillDeadEnds(matrix);
  const N = names.length;
  const svg = $("bars");
  const slider = $("damping");
  const info = $("page-info");
  const presets = [...document.querySelectorAll("[data-damping]")];

  // Left edge of every bar in bar widths, with a gap between the groups
  const slots = [];
  groups.forEach((group, i) => {
    slots.push(i === 0 ? 0 : slots[i - 1] + 1 + (group === groups[i - 1] ? 0 : GROUP_GAP));
  });
  const slotCount = slots[N - 1] + 1;

  let ranks = [];
  let shown = []; // ranks as currently drawn, differs from `ranks` during an animation
  let plot;
  let animation = 0;
  let announceTimer = 0;
  let hovered = null;
  let focused = null;
  let pinned = null;

  const axisLayer = element("g", { "aria-hidden": "true" }, svg);
  const bars = names.map((name, i) => {
    const g = element("g", { class: `bar ${groups[i]}`, role: "button", tabindex: i === 0 ? "0" : "-1", "aria-pressed": "false" }, svg);
    g.addEventListener("focus", () => { if (g.matches(":focus-visible")) { focused = i; showPage(); } });
    g.addEventListener("blur", () => { focused = null; showPage(); });
    return { g, rect: element("rect", {}, g) };
  });
  const base = element("line", { class: "base", x1: 0, "aria-hidden": "true" }, svg);

  const y = (value) => plot.bottom - (value / TOP_OF_SCALE) * (plot.bottom - plot.top);

  function drawBars() {
    bars.forEach(({ rect }, i) => {
      rect.setAttribute("y", y(shown[i]));
      rect.setAttribute("height", plot.bottom - y(shown[i]));
    });
  }

  function drawChart() {
    const { clientWidth: width, clientHeight: height } = $("chart");
    if (width === 0 || (plot?.width === width && plot.height === height)) return;
    const wide = width >= 560;
    plot = { width, height, left: wide ? 0 : 12, right: width, top: 22, bottom: height - 48 };
    plot.unit = (plot.right - plot.left) / slotCount;
    svg.setAttribute("viewBox", `0 0 ${width} ${height}`);

    axisLayer.replaceChildren();
    for (const value of [0.05, 0.1, 0.15]) {
      element("line", { class: "grid", x1: 0, x2: plot.right, y1: y(value), y2: y(value) }, axisLayer);
      element("text", { class: "end", x: plot.right, y: y(value) - 6 }, axisLayer, `${Math.round(value * 100)}%`);
    }
    base.setAttribute("x2", width);
    base.setAttribute("y1", plot.bottom);
    base.setAttribute("y2", plot.bottom);

    bars.forEach(({ rect }, i) => {
      rect.setAttribute("x", plot.left + (slots[i] + 0.12) * plot.unit);
      rect.setAttribute("width", plot.unit * 0.76);
    });

    // Group names under the bars. In a narrow chart gate and dead ends move to a second row.
    Object.entries(GROUPS).forEach(([group, { label, term }]) => {
      const x0 = plot.left + slots[groups.indexOf(group)] * plot.unit;
      const x1 = plot.left + (slots[groups.lastIndexOf(group)] + 1) * plot.unit;
      const second = !wide && ["gate", "dangling"].includes(group);
      if (second) element("line", { class: "tick", x1: (x0 + x1) / 2, x2: (x0 + x1) / 2, y1: plot.bottom + 5, y2: plot.bottom + 27 }, axisLayer);
      const [anchor, x] = (group === "hub") === wide && ["hub", "dangling"].includes(group) ? ["start", x0] : ["middle", (x0 + x1) / 2];
      element("text", { class: `${anchor} name`, x, y: plot.bottom + (second ? 42 : 21) }, axisLayer, label);
      if (wide && term) element("text", { class: "middle term", x: (x0 + x1) / 2, y: plot.bottom + 39 }, axisLayer, term);
    });
    if (shown.length) drawBars();
  }

  // One line instead of up to 50 arrows: the share of the links per group
  function whereLinksLead(i) {
    const count = matrix[i].filter((p) => p > 0).length;
    if (count === 0) return "No outgoing links.";
    const parts = Object.entries(GROUPS)
      .map(([group, { label }]) => [label, groupShare(matrix[i], groups, group)])
      .filter(([, share]) => share >= 0.005)
      .sort((a, b) => b[1] - a[1])
      .map(([label, share]) => `${Math.round(share * 100)}% ${label}`);
    return `Links to ${count} pages: ${parts.join(", ")}.`;
  }

  function showPage() {
    const active = hovered ?? focused ?? pinned;
    bars.forEach(({ g }, i) => {
      g.classList.toggle("selected", i === active);
      g.setAttribute("aria-pressed", String(i === pinned));
    });
    info.classList.toggle("active", active !== null);
    if (active === null) {
      info.textContent = "Point at a bar or tap it to see the page.";
      return;
    }
    const title = document.createElement("strong");
    title.textContent = names[active];
    const about = `${percent(ranks[active])} of all importance, ${GROUPS[groups[active]].page}.`;
    info.replaceChildren(title, " ", about, " ", whereLinksLead(active));
  }

  function animateTo(target) {
    cancelAnimationFrame(animation);
    if (reducedMotion.matches || shown.length === 0) {
      shown = target.slice();
      drawBars();
      return;
    }
    const from = shown.slice();
    const began = performance.now();
    const step = (now) => {
      const t = Math.min(1, Math.max(0, (now - began) / ANIMATION_MS));
      const eased = 1 - (1 - t) ** 3;
      shown = target.map((value, i) => from[i] + (value - from[i]) * eased);
      drawBars();
      if (t < 1) animation = requestAnimationFrame(step);
    };
    animation = requestAnimationFrame(step);
  }

  function describePages() {
    bars.forEach(({ g }, i) => {
      g.setAttribute("aria-label", `${names[i]}, ${GROUPS[groups[i]].page}, ${percent(ranks[i])}. ${whereLinksLead(i)}`);
    });
  }

  function topRow({ index, place }) {
    const li = document.createElement("li");
    const group = GROUPS[groups[index]];
    const cells = { place: `${place}.`, name: names[index], value: percent(ranks[index]), [`kind ${groups[index]}`]: group.short ?? group.page };
    for (const [className, text] of Object.entries(cells)) {
      const span = document.createElement("span");
      span.className = className;
      span.textContent = text;
      li.append(span, " ");
    }
    return li;
  }

  function showResult(announce) {
    const d = Number(slider.value);
    const { r, iterations } = rank(S, d);
    ranks = r;
    const share = percent(groupShare(r, groups, "sink"));
    const allEqual = Math.max(...r) - Math.min(...r) < 1e-9;
    const top = topPages(r, 3);

    $("share").textContent = share;
    $("damping-value").textContent = d.toFixed(2);
    slider.style.setProperty("--value", d);
    $("iterations").textContent = iterations;
    if (allEqual) {
      const li = document.createElement("li");
      li.className = "all-equal";
      li.textContent = "all pages equal";
      $("top").replaceChildren(li);
    } else {
      $("top").replaceChildren(...top.map(topRow));
    }
    presets.forEach((b) => b.setAttribute("aria-pressed", String(Number(b.dataset.damping) === d)));
    animateTo(r);
    showPage();

    clearTimeout(announceTimer);
    if (!announce) return describePages();
    announceTimer = setTimeout(() => {
      describePages();
      const first = allEqual ? "All pages equal" : `Top 3: ${top.map(({ index }) => names[index]).join(", ")}`;
      $("announce").textContent =
        `Damping factor ${d.toFixed(2)}. The 4 trap pages hold ${share} of all importance. ${first}. ${iterations} iterations.`;
    }, ANNOUNCE_AFTER_MS);
  }

  // The whole column above a bar counts, so thin and short bars are easy to hit
  function pageAt(event) {
    const box = svg.getBoundingClientRect();
    const px = event.clientX - box.left;
    const py = event.clientY - box.top;
    if (px < plot.left || px > plot.right || py < 0 || py > plot.bottom + 8) return null;
    const slot = (px - plot.left) / plot.unit;
    let best = null;
    slots.forEach((s, i) => {
      if (Math.abs(slot - s - 0.5) < Math.abs(slot - (slots[best] ?? Infinity) - 0.5)) best = i;
    });
    return best;
  }

  svg.addEventListener("pointermove", (event) => {
    const page = pageAt(event);
    if (event.pointerType === "touch") {
      if (page !== null && page !== pinned) { pinned = page; showPage(); }
    } else if (page !== hovered) {
      hovered = page;
      showPage();
    }
  });
  svg.addEventListener("pointerleave", () => {
    if (hovered !== null) { hovered = null; showPage(); }
  });
  svg.addEventListener("click", (event) => {
    const page = pageAt(event);
    pinned = page === pinned ? null : page;
    showPage();
  });
  svg.addEventListener("keydown", (event) => {
    const at = bars.findIndex(({ g }) => g === document.activeElement);
    if (at < 0) return;
    const goTo = {
      ArrowRight: (at + 1) % N, ArrowDown: (at + 1) % N,
      ArrowLeft: (at + N - 1) % N, ArrowUp: (at + N - 1) % N,
      Home: 0, End: N - 1,
    }[event.key];
    if (goTo !== undefined) {
      bars[at].g.setAttribute("tabindex", "-1");
      bars[goTo].g.setAttribute("tabindex", "0");
      bars[goTo].g.focus();
    } else if (event.key === "Enter" || event.key === " ") {
      pinned = pinned === at ? null : at;
      showPage();
    } else if (event.key === "Escape") {
      pinned = null;
      focused = null;
      showPage();
    } else {
      return;
    }
    event.preventDefault();
  });

  slider.addEventListener("input", () => showResult(true));
  presets.forEach((button) =>
    button.addEventListener("click", () => {
      slider.value = button.dataset.damping;
      showResult(true);
    })
  );

  slider.value = 0.85;
  drawChart();
  showResult(false);
  new ResizeObserver(drawChart).observe($("chart"));
}

try {
  const response = await fetch(new URL("../data/network.json", import.meta.url));
  if (!response.ok) throw new Error(`network.json: ${response.status}`);
  start(await response.json());
} catch (error) {
  // Show the table instead of a broken demo
  document.documentElement.classList.remove("js");
  console.error(error);
}
