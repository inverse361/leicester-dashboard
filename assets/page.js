const PITCH_LENGTH = 120;
const PITCH_WIDTH = 80;
const GOAL_DEPTH = 2.4;
const PITCH_LEGEND = 40;
const CAPTION_Y = -4;
const CAPTION_GAP = 18;
const CAPTION_SPACE = 30;
const FLAT_TOP = 36;
const AXIS_GAP = 12;
const AXIS_SPACE = 70;
const LEGEND_SIGN = 48;
const pen = document.createElement("canvas").getContext("2d");
const LABEL_PAD = 5;
const LAST_TICK = 13;
const STORAGE_KEY = "leicester.lang";
const charts = JSON.parse(document.getElementById("charts").textContent);
const screens = [...document.querySelectorAll("[data-screen]")];
const links = [...document.querySelectorAll("nav a")];
const languageButtons = [...document.querySelectorAll("[data-language]")];
const page = document.documentElement;
const marker = document.querySelector(".marker");
const calm = matchMedia("(prefers-reduced-motion: reduce)");
const EASE_OUT = "cubic-bezier(0, 0, .3, 1)";
const SVG = "http://www.w3.org/2000/svg";
const ROUTE_TIME = 2200;
const MAX_HEADS = 60;
let ready = false;

function inLanguage(value, language) {
  if (Array.isArray(value)) return value.map((item) => inLanguage(item, language));
  if (value === null || typeof value !== "object") return value;
  if ("en" in value && "pl" in value) return value[language];
  return Object.fromEntries(Object.entries(value).map(([key, item]) => [key, inLanguage(item, language)]));
}

/* charts: every one fills its column from edge to edge and has no empty space around it */
const small = matchMedia("(max-width: 640px)");
const DRAWN = "text, .shapelayer path, .barlayer path, .legendlines path, .legendpoints path";

function legendEntries(layout, data) {
  pen.font = `${layout.font.size}px ${layout.font.family}`;
  return data.filter((trace) => trace.name).map((trace) => pen.measureText(trace.name).width + LEGEND_SIGN);
}

function inTwoColumns(entries, width) {
  const share = Math.max(Math.max(...entries) / width, 0.4);
  return entries.length === 4 && share < 0.49 && { entrywidth: share, entrywidthmode: "fraction" };
}

function pitchLayout(layout, data, column) {
  const goals = GOAL_DEPTH * (small.matches ? 1 : 0);
  const scale = column / (PITCH_LENGTH + 2 * goals);
  const hang = small.matches ? 0 : GOAL_DEPTH * scale;
  const bottom = data.some((trace) => trace.name) ? PITCH_LEGEND : 1;
  const entries = legendEntries(layout, data);
  const total = entries.reduce((sum, entry) => sum + entry, 0);
  const fits = total <= column;
  const smaller = (total - entries.length * LEGEND_SIGN) * (13 / layout.font.size) + entries.length * LEGEND_SIGN <= column;
  const annotations = layout.annotations.map((note) => (note.y === CAPTION_Y ? { ...note, yshift: CAPTION_GAP + CAPTION_Y * scale } : note));
  return {
    ...layout,
    annotations,
    legend: { ...layout.legend, ...(!fits && (smaller ? { font: { ...layout.legend.font, size: 13 } } : inTwoColumns(entries, column))) },
    width: column + 2 * hang,
    height: PITCH_WIDTH * scale + CAPTION_SPACE + bottom,
    margin: { l: 0, r: 0, t: 0, b: bottom },
    xaxis: { ...layout.xaxis, range: [-GOAL_DEPTH, PITCH_LENGTH + GOAL_DEPTH] },
    yaxis: { ...layout.yaxis, range: [PITCH_WIDTH, -CAPTION_SPACE / scale] },
  };
}

function flatLayout(layout, data, column) {
  return {
    ...layout,
    width: column,
    margin: { ...layout.margin, l: 0, r: 0, t: Math.min(layout.margin.t, FLAT_TOP) },
    legend: { ...layout.legend, ...inTwoColumns(legendEntries(layout, data), column - AXIS_SPACE) },
    yaxis: { ...layout.yaxis, ticklabelstandoff: AXIS_GAP },
  };
}

function isPitch({ layout }) {
  return Boolean(layout.yaxis.scaleanchor);
}

function columnOf(box) {
  return Math.max(box.parentElement.clientWidth, parseFloat(getComputedStyle(box).minWidth) || 0);
}

function sidewaysRange(box) {
  const width = box._fullLayout._size.w;
  const ends = [...box.querySelectorAll(".barlayer .point")].map((point) => [point.__data__.s, point.querySelector("text").getBBox().width + LABEL_PAD]);
  const ticks = box.layout.xaxis.tickvals || [];
  const all = [...ends, ...ticks.slice(-1).map((tick) => [tick, LAST_TICK])];
  return [0, Math.max(...all.map(([value, label]) => (value * width) / (width - label)))];
}

function uprightRange(box) {
  const bars = [...box.querySelectorAll(".barlayer .point path")].map((bar) => bar.getBBox());
  const axis = box._fullLayout.xaxis;
  return [axis.p2l(Math.min(...bars.map((bar) => bar.x))), axis.p2l(Math.max(...bars.map((bar) => bar.x + bar.width)))];
}

function fillColumn(box) {
  if (box.data[0].type !== "bar") return null;
  const sideways = box.data[0].orientation === "h";
  return Plotly.relayout(box, { "xaxis.range": sideways ? sidewaysRange(box) : uprightRange(box) });
}

function trim(box) {
  const legend = box.querySelector(".legend");
  const edge = box.getBoundingClientRect();
  if (legend && !isPitch(box)) {
    legend.style.translate = "";
    const signs = [...legend.querySelectorAll(".legendlines path, .legendpoints path")].map((sign) => sign.getBoundingClientRect());
    legend.style.translate = `${edge.left - Math.min(...signs.filter((sign) => sign.width).map((sign) => sign.left))}px`;
  }
  const drawn = [...box.querySelectorAll(DRAWN)].filter((item) => !item.closest(".hoverlayer")).map((item) => item.getBoundingClientRect()).filter((item) => item.height);
  const above = Math.min(...drawn.map((item) => item.top)) - edge.top;
  const below = edge.bottom - Math.max(...drawn.map((item) => item.bottom));
  const beside = (columnOf(box) - box._fullLayout.width) / 2;
  box.style.margin = `${-above}px ${beside}px ${-below}px`;
}

let drawings = 0;

async function drawChart(box) {
  const source = box.data ? { data: box.data, layout: box.plan } : inLanguage(charts[box.dataset.chart], page.lang);
  box.plan = source.layout;
  const layout = (isPitch(source) ? pitchLayout : flatLayout)(source.layout, source.data, columnOf(box));
  drawings += 1;
  layout.datarevision = drawings;
  // after a change of width Plotly keeps the old place of the legend, so the chart starts anew
  const draw = box._fullLayout?.width === layout.width ? Plotly.react : Plotly.newPlot;
  await draw(box, source.data, layout, { displayModeBar: false });
  const missing = box._fullLayout._size.b - layout.margin.b;
  if (isPitch(source) && missing > 1) {
    await Plotly.relayout(box, { height: layout.height + missing, "margin.b": layout.margin.b + missing });
  }
  await fillColumn(box);
  trim(box);
}

function visibleCharts(parent) {
  return [...parent.querySelectorAll(".chart")].filter((box) => box.offsetParent);
}

async function alignPair(pair) {
  const [first, second] = [...pair.children].filter((variant) => !variant.hidden).map(visibleCharts);
  await Promise.all(first.flatMap((box, index) => {
    const boxes = [box, second[index]];
    const largest = (side) => Math.max(...boxes.map((chart) => chart._fullLayout._size[side]));
    const [top, bottom] = [largest("t"), largest("b")];
    return boxes.map((chart) => {
      const { t, b } = chart._fullLayout._size;
      return Plotly.relayout(chart, { height: chart._fullLayout.height + top - t + bottom - b, "margin.t": top, "margin.b": bottom });
    });
  }));
  [...first, ...second].forEach(trim);
}

function endOf(column) {
  return column.lastElementChild.lastElementChild.getBoundingClientRect().bottom;
}

async function evenColumns(columns) {
  if (columns.children.length !== 2 || columns.children[0].offsetTop !== columns.children[1].offsetTop) return;
  const [shorter, longer] = [...columns.children].sort((first, second) => endOf(first) - endOf(second));
  const box = shorter.lastElementChild.querySelector(".chart");
  if (!box || isPitch(box)) return;
  for (let round = 0; round < 2; round += 1) {
    const missing = endOf(longer) - endOf(shorter);
    if (missing < 1) return;
    await Plotly.relayout(box, { height: box._fullLayout.height + missing });
    trim(box);
  }
}

async function drawAll() {
  const boxes = visibleCharts(document);
  const fresh = boxes.filter((box) => !box.classList.contains("js-plotly-plot"));
  await Promise.all(boxes.map(drawChart));
  await Promise.all([...document.querySelectorAll(".pair")].filter((pair) => pair.offsetParent).map(alignPair));
  await Promise.all([...document.querySelectorAll(".columns.small")].filter((columns) => columns.offsetParent && columns.querySelector(".chart")).map(evenColumns));
  fresh.forEach(prepareEntrance);
}

let drawing = Promise.resolve();
let waitingToDraw = false;

function drawVisibleCharts() {
  if (!ready || waitingToDraw) return drawing;
  waitingToDraw = true;
  const draw = () => {
    waitingToDraw = false;
    return drawAll();
  };
  // a failed drawing, for example in a window a few pixels wide, must not stop the next ones
  drawing = drawing.then(draw, draw);
  return drawing;
}

/* chart entrances */
const watcher = new IntersectionObserver((entries) => {
  entries.filter((entry) => entry.isIntersecting).forEach(({ target }) => {
    watcher.unobserve(target);
    target.startEntrance?.();
  });
}, { threshold: 0.3 });

function subpaths(path) {
  return path.getAttribute("d").split(/(?=M)/).filter((part) => /[LHVCQ]/.test(part)).map((part) => {
    const piece = document.createElementNS(SVG, "path");
    piece.setAttribute("d", part);
    return { piece, length: piece.getTotalLength() };
  });
}

function preparedLine(path, radius) {
  const parts = subpaths(path);
  const longest = Math.max(...parts.map((part) => part.length));
  const heads = parts.length > 1 && parts.length <= MAX_HEADS ? parts.map(() => document.createElementNS(SVG, "circle")) : [];
  heads.forEach((head) => {
    head.setAttribute("class", "head");
    head.setAttribute("r", radius);
    head.setAttribute("fill", "#ffffff");
  });
  const before = path.style.strokeDasharray;
  path.style.strokeDasharray = `${longest} ${longest}`;
  path.style.strokeDashoffset = longest;
  return () => {
    path.after(...heads);
    const start = performance.now();
    const step = (now) => {
      const time = Math.min(Math.max(now - start, 0) / ROUTE_TIME, 1);
      const travelled = longest * (1 - (1 - time) ** 2);
      path.style.strokeDashoffset = longest - travelled;
      heads.forEach((head, index) => {
        const { piece, length } = parts[index];
        const point = piece.getPointAtLength(Math.min(travelled, length));
        head.setAttribute("cx", point.x);
        head.setAttribute("cy", point.y);
        if (travelled >= length) head.setAttribute("opacity", 0);
      });
      if (time < 1) return requestAnimationFrame(step);
      heads.forEach((head) => head.remove());
      path.style.strokeDasharray = before;
      path.style.strokeDashoffset = "";
    };
    requestAnimationFrame(step);
  };
}

function waiting(element, frames, duration, delay = 0) {
  const animation = element.animate(frames, { duration, delay, easing: EASE_OUT, fill: "backwards" });
  animation.pause();
  return () => animation.play();
}

function barEntrances(box) {
  return [...box.querySelectorAll(".barlayer .trace")].flatMap((trace) =>
    [...trace.querySelectorAll(".point")].flatMap((point, index) => {
      const bar = point.querySelector("path");
      const label = point.querySelector("text");
      const sideways = box.data.some((item) => item.orientation === "h");
      const below = point.__data__?.s < 0;
      const delay = Math.min(index * 22, 480);
      const frames = sideways ? { scale: ["0 1", "1 1"] } : { scale: ["1 0", "1 1"] };
      if (bar) {
        bar.style.transformBox = "fill-box";
        bar.style.transformOrigin = sideways ? "0% 50%" : `50% ${below ? 0 : 100}%`;
      }
      return [
        ...(bar ? [waiting(bar, frames, 700, delay)] : []),
        ...(label ? [waiting(label, { opacity: [0, 1] }, 300, delay + 420)] : []),
      ];
    }));
}

function pointEntrances(box, hasRoutes) {
  const width = box.clientWidth;
  return [...box.querySelectorAll(".scatterlayer .trace")].flatMap((trace, order) =>
    [...trace.querySelectorAll(".points path")].flatMap((point) => {
      const place = /translate\(([-\d.]+)[ ,]+([-\d.]+)\)/.exec(point.getAttribute("transform") || "");
      if (!place) return [];
      const [, x, y] = place;
      const wait = hasRoutes && order > 1 ? ROUTE_TIME * 0.7 : 0;
      const at = (size) => `translate(${x}px, ${y}px) scale(${size})`;
      return [waiting(point, { transform: [at(0), at(1)] }, 420, wait + (500 * Math.max(x, 0)) / width)];
    }));
}

function imageEntrances(box, hasLines) {
  return [...box.querySelectorAll(".imagelayer image")].map((image, index) => {
    image.style.transformBox = "fill-box";
    image.style.transformOrigin = "50% 50%";
    return waiting(image, { scale: [0, 1.25, 1] }, 460, (hasLines ? ROUTE_TIME * 0.7 : 450) + Math.min(index * 25, 500));
  });
}

function zoneEntrances(box) {
  const zones = [...box.querySelectorAll(".shapelayer path")].filter((shape) => shape.style.strokeWidth === "0px");
  const labels = zones.length ? [...box.querySelectorAll(".annotation")].slice(1) : [];
  return [...zones, ...labels].map((item, index) =>
    waiting(item, [{ opacity: 0, offset: 0 }], 420, 500 * ((index % (zones.length || 1)) / (zones.length || 1))));
}

function prepareEntrance(box) {
  if (calm.matches || document.hidden) return;
  const lines = [...box.querySelectorAll(".scatterlayer path.js-line")].filter((line) => line.getAttribute("d"));
  const hasRoutes = box.dataset.name === "routes";
  const starts = [
    ...barEntrances(box),
    ...pointEntrances(box, hasRoutes),
    ...imageEntrances(box, lines.length > 0),
    ...zoneEntrances(box),
    ...lines.map((line) => preparedLine(line, 3.5)),
  ];
  box.startEntrance = () => {
    starts.forEach((start) => start());
    box.startEntrance = null;
  };
  watcher.observe(box);
}

/* picture behind the title, drawn from the data of the screen */
const PITCH_LINES = "M60 0V80M0 18H18V62H0M120 18H102V62H120M0 30H6V50H0M120 30H114V50H120M50 40a10 10 0 1 0 20 0a10 10 0 1 0-20 0";
const ART = { style: "routes", tempo: "speed_zones", opponent: "entry_zones", players: "player_recoveries", season: "matches", match: "shots_" };

function routesPath({ x, y }) {
  let isNew = true;
  return x.map((value, index) => {
    const command = value === null ? "" : `${isNew ? "M" : "L"}${value} ${y[index]}`;
    isNew = value === null;
    return command;
  }).join("");
}

function spots(data, size) {
  return data.filter((trace) => trace.x?.[0] != null).flatMap((trace) =>
    trace.x.map((x, index) => `<circle class="${size.kind(trace)}" cx="${x}" cy="${trace.y[index]}" r="${size.radius(trace, index)}" opacity="${size.opacity(trace)}"/>`)).join("");
}

function zonesArt({ layout }) {
  return layout.shapes.filter((shape) => shape.fillcolor).map((zone) =>
    `<rect class="zone" fill="${zone.fillcolor}" x="${zone.x0}" y="${zone.y0}" width="${zone.x1 - zone.x0}" height="${zone.y1 - zone.y0}" opacity="${zone.opacity * 1.9}"/>`).join("");
}

const DRAW = {
  style: ({ data }) => `<path class="route" d="${routesPath(data[0])}"/>`,
  tempo: zonesArt,
  opponent: zonesArt,
  players: ({ data }) => spots(data, {
    kind: (trace) => (trace.marker.symbol ? "spot" : "other"),
    radius: (trace) => (trace.marker.symbol ? 1.1 : 0.55),
    opacity: (trace) => (trace.marker.symbol ? 1 : 0.45),
  }),
  season: ({ data }) => data.map((trace, side) => trace.y.map((value, index) =>
    `<rect class="${side ? "rival" : "spot"}" x="${(index * 120) / trace.y.length}" y="${42 - Math.max(value, 0) * 6.2}" width="${76 / trace.y.length}" height="${Math.abs(value) * 6.2}" opacity="${side ? 0.7 : 1}"/>`).join("")).join(""),
  match: ({ data }) => spots(data, {
    kind: (trace) => (data.indexOf(trace) < data.length / 2 ? "spot" : "rival"),
    radius: (trace, index) => (Array.isArray(trace.marker.size) ? trace.marker.size[index] / 12 : 1.7),
    opacity: (trace) => (trace.marker.opacity ? 0.5 : 1),
  }),
};

function drawArt(screen) {
  const name = screen.dataset.screen;
  const root = screen.querySelector(`:scope > [lang="${page.lang}"]`);
  const sources = [...root.querySelectorAll(`.chart[data-name^="${ART[name]}"]`)];
  const source = name === "style" ? sources[0] : sources.find((box) => box.offsetParent) || sources[0];
  const art = root.querySelector(".art");
  if (!source) {
    art.replaceChildren();
    art.dataset.source = "";
    return;
  }
  if (art.dataset.source === source.dataset.chart) return;
  art.dataset.source = source.dataset.chart;
  const flat = name === "season";
  const pitch = `<rect class="ground" width="120" height="80"/><path class="lines" d="${PITCH_LINES}"/>`;
  art.innerHTML = `<svg viewBox="0 0 120 80"${flat ? ' class="flat" preserveAspectRatio="none"' : ""}>${flat ? "" : pitch}${DRAW[name](charts[source.dataset.chart])}</svg>`;
  if (calm.matches || document.hidden) return;
  art.querySelectorAll(".route").forEach((route) => preparedLine(route, 0.75)());
  art.querySelectorAll(".spot, .rival, .other, .zone").forEach((spot) => {
    spot.style.transformBox = "fill-box";
    spot.style.transformOrigin = flat ? (spot.matches(".rival") ? "50% 0%" : "50% 100%") : "50% 50%";
    const place = Number(spot.getAttribute("cx") || spot.getAttribute("x"));
    spot.animate({ scale: flat ? ["1 0", "1 1"] : ["0", "1"] }, { duration: 600, delay: 150 + place * 5, easing: EASE_OUT, fill: "backwards" });
  });
}

/* titles and key numbers */
document.querySelectorAll(".hero h1").forEach((title) => {
  title.innerHTML = title.innerHTML.replace(/\S+/g, '<span class="word"><span>$&</span></span>');
});
document.querySelectorAll(".players .score").forEach((score) => {
  score.dataset.share = parseFloat(score.querySelector("b").textContent) / 100;
});
const meterWatcher = new IntersectionObserver((entries) => {
  entries.filter((entry) => entry.isIntersecting).forEach(({ target }) => {
    target.style.setProperty("--share", target.dataset.share);
    meterWatcher.unobserve(target);
  });
});
document.querySelectorAll(".players .score").forEach((score) => meterWatcher.observe(score));

function countUp(element) {
  const text = element.dataset.text || element.textContent;
  element.dataset.text = text;
  const start = performance.now();
  const step = (now) => {
    const time = Math.min(Math.max(now - start, 0) / 900, 1);
    const share = 1 - (1 - time) ** 3;
    element.textContent = time === 1 ? text : text.replace(/\d+(?:[.,]\d+)?/g, (number) => {
      const digits = number.split(/[.,]/)[1]?.length || 0;
      const value = (parseFloat(number.replace(",", ".")) * share).toFixed(digits);
      return number.includes(",") ? value.replace(".", ",") : value;
    });
    if (time < 1) requestAnimationFrame(step);
  };
  requestAnimationFrame(step);
}

function enterNumbers(parent) {
  if (calm.matches || document.hidden) return;
  [...parent.querySelectorAll(".numbers strong")].filter((item) => item.offsetParent && item.parentElement.parentElement.matches(".numbers")).forEach(countUp);
  [...parent.querySelectorAll(".strip")].filter((strip) => strip.offsetParent).forEach((strip) => {
    const middle = strip.querySelector(".average").style.left;
    strip.querySelectorAll("span:not(.average)").forEach((dot) => {
      dot.animate({ left: [middle, dot.style.left] }, { duration: 1000, easing: EASE_OUT });
    });
  });
}

function enterTitle(screen) {
  if (calm.matches || document.hidden) return;
  [...screen.querySelectorAll(".word > span")].filter((word) => word.offsetParent).forEach((word, index) => {
    word.animate({ transform: ["translateY(115%)", "none"] }, { duration: 800, delay: index * 60, easing: EASE_OUT, fill: "backwards" });
  });
}

function enterScreen() {
  const screen = screens.find((item) => !item.hidden);
  enterTitle(screen);
  enterNumbers(screen);
  drawArt(screen);
}

function placeMarker() {
  const link = links.find((item) => item.hasAttribute("aria-current"));
  if (link) marker.style.transform = `translateX(${link.offsetLeft}px) scaleX(${link.offsetWidth})`;
}

let transition = null;

function changing(update) {
  transition?.skipTransition();
  if (!document.startViewTransition || calm.matches) return update();
  transition = document.startViewTransition(update);
  [transition.ready, transition.finished].forEach((step) => step.catch(() => {}));
}

function showScreen() {
  const chosen = screens.find((screen) => `#${screen.dataset.screen}` === location.hash) || screens[0];
  screens.forEach((screen) => { screen.hidden = screen !== chosen; });
  links.forEach((link) => {
    if (link.hash === `#${chosen.dataset.screen}`) {
      link.setAttribute("aria-current", "page");
      link.scrollIntoView({ block: "nearest", inline: "center" });
    } else {
      link.removeAttribute("aria-current");
    }
  });
  window.scrollTo(0, 0);
  placeMarker();
  enterScreen();
  return drawVisibleCharts();
}

function chosenKeys(choice) {
  const fields = [...choice.querySelectorAll("select, input:checked")];
  return [...new Set(fields.map((field) => field.value).filter(Boolean))];
}

function showChoice(choice) {
  const keys = chosenKeys(choice);
  const variants = choice.querySelector(".variants");
  variants.classList.toggle("pair", keys.length === 2);
  [...variants.children].forEach((variant) => {
    const place = keys.indexOf(variant.dataset.key);
    variant.hidden = place === -1;
    variant.style.order = place;
  });
}

function fieldsIn(language) {
  return [...document.querySelectorAll(`main [lang="${language}"] :is(select, input)`)];
}

function copyChoices(from, to) {
  const targets = fieldsIn(to);
  fieldsIn(from).forEach((field, index) => {
    if (field.type === "radio") targets[index].checked = field.checked;
    else targets[index].value = field.value;
  });
}

function markLanguage() {
  languageButtons.forEach((button) => {
    button.setAttribute("aria-pressed", String(button.dataset.language === page.lang));
  });
}

function setLanguage(language) {
  if (language !== page.lang) copyChoices(page.lang, language);
  page.lang = language;
  markLanguage();
  document.querySelectorAll(".choice").forEach(showChoice);
  const screen = screens.find((item) => !item.hidden);
  placeMarker();
  drawArt(screen);
  return drawVisibleCharts();
}

function firstLanguage() {
  const wanted = new URLSearchParams(location.search).get("lang") || localStorage.getItem(STORAGE_KEY);
  return wanted === "pl" ? "pl" : "en";
}

document.querySelectorAll(".choice").forEach((choice) => {
  choice.addEventListener("change", () => {
    showChoice(choice);
    enterNumbers(choice);
    drawArt(choice.closest("[data-screen]"));
    drawVisibleCharts();
  });
});
languageButtons.forEach((button) => {
  button.addEventListener("click", () => {
    localStorage.setItem(STORAGE_KEY, button.dataset.language);
    changing(() => setLanguage(button.dataset.language));
  });
});
window.addEventListener("hashchange", () => changing(showScreen));
window.addEventListener("resize", () => {
  placeMarker();
  drawVisibleCharts();
});
document.fonts.addEventListener("loadingdone", placeMarker);
window.addEventListener("beforeprint", () => {
  document.querySelectorAll(".chart").forEach((box) => box.startEntrance?.());
  document.querySelectorAll(".players .score").forEach((score) => score.style.setProperty("--share", score.dataset.share));
});

setLanguage(firstLanguage());
showScreen();
window.addEventListener("load", async () => {
  if (!window.Plotly) {
    document.querySelector(".problem").hidden = false;
    return;
  }
  await Promise.allSettled(["400", "700"].map((weight) => document.fonts.load(`${weight} 16px Archivo`, "aąśł")));
  ready = true;
  placeMarker();
  await drawVisibleCharts();
  requestAnimationFrame(() => marker.classList.add("moving"));
});
