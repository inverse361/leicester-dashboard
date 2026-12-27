const PITCH_RATIO = 0.72;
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

function chartHeight(layout, width) {
  const isPitch = Boolean(layout.yaxis.scaleanchor);
  const legendSpace = layout.annotations?.length > 2 ? 10 : 110;
  return isPitch ? Math.min(layout.height, PITCH_RATIO * width + legendSpace, Math.max(380, 0.66 * window.innerHeight)) : layout.height;
}

function drawChart(box) {
  const { data, layout } = charts[box.dataset.chart];
  const height = chartHeight(layout, box.clientWidth);
  if (box.classList.contains("js-plotly-plot")) {
    return Plotly.relayout(box, { width: box.clientWidth, height, "margin.t": layout.margin.t, "margin.b": layout.margin.b });
  }
  const translated = inLanguage({ data, layout }, page.lang);
  return Plotly.newPlot(box, translated.data, { ...translated.layout, width: box.clientWidth, height }, { displayModeBar: false });
}

function visibleCharts(parent) {
  return [...parent.querySelectorAll(".chart")].filter((box) => box.offsetParent);
}

function alignPair(pair) {
  const [first, second] = [...pair.children].filter((variant) => !variant.hidden).map(visibleCharts);
  first.forEach((box, index) => {
    const boxes = [box, second[index]];
    const largest = (side) => Math.max(...boxes.map((chart) => chart._fullLayout._size[side]));
    const margins = { "margin.t": largest("t"), "margin.b": largest("b") };
    boxes.forEach((chart) => Plotly.relayout(chart, margins));
  });
}

async function drawVisibleCharts() {
  if (!ready) return;
  const boxes = visibleCharts(document);
  const fresh = boxes.filter((box) => !box.classList.contains("js-plotly-plot"));
  await Promise.all(boxes.map(drawChart));
  document.querySelectorAll(".pair").forEach((pair) => {
    if (pair.offsetParent) alignPair(pair);
  });
  fresh.forEach(prepareEntrance);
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
const ART = { style: "routes", opponent: "entry_zones", players: "player_recoveries", season: "matches", match: "shots_" };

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

const DRAW = {
  style: ({ data }) => `<path class="route" d="${routesPath(data[0])}"/>`,
  opponent: ({ layout }) => layout.shapes.filter((shape) => shape.fillcolor).map((zone) =>
    `<rect class="rival" x="${zone.x0}" y="${zone.y0}" width="${zone.x1 - zone.x0}" height="${zone.y1 - zone.y0}" opacity="${zone.opacity * 1.9}"/>`).join(""),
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
  art.querySelectorAll(".spot, .rival, .other").forEach((spot) => {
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
