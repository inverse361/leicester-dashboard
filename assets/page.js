const PITCH_RATIO = 0.72;
const STORAGE_KEY = "leicester.lang";
const charts = JSON.parse(document.getElementById("charts").textContent);
const screens = [...document.querySelectorAll("[data-screen]")];
const links = [...document.querySelectorAll("nav a")];
const languageButtons = [...document.querySelectorAll("[data-language]")];
const page = document.documentElement;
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
  return isPitch ? Math.min(layout.height, PITCH_RATIO * width + legendSpace) : layout.height;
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
  await Promise.all(visibleCharts(document).map(drawChart));
  document.querySelectorAll(".pair").forEach((pair) => {
    if (pair.offsetParent) alignPair(pair);
  });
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
  drawVisibleCharts();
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
  drawVisibleCharts();
}

function firstLanguage() {
  const wanted = new URLSearchParams(location.search).get("lang") || localStorage.getItem(STORAGE_KEY);
  return wanted === "pl" ? "pl" : "en";
}

document.querySelectorAll(".choice").forEach((choice) => {
  choice.addEventListener("change", () => {
    showChoice(choice);
    drawVisibleCharts();
  });
});
languageButtons.forEach((button) => {
  button.addEventListener("click", () => {
    localStorage.setItem(STORAGE_KEY, button.dataset.language);
    setLanguage(button.dataset.language);
  });
});
window.addEventListener("hashchange", showScreen);
window.addEventListener("resize", drawVisibleCharts);
setLanguage(firstLanguage());
showScreen();

window.addEventListener("load", async () => {
  if (!window.Plotly) {
    document.querySelector(".problem").hidden = false;
    return;
  }
  await Promise.all(["400", "700"].map((weight) => document.fonts.load(`${weight} 16px Afacad`, "aąśł")));
  ready = true;
  drawVisibleCharts();
});
