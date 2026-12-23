const charts = JSON.parse(document.getElementById("charts").textContent);
const screens = [...document.querySelectorAll("[data-screen]")];
const links = [...document.querySelectorAll("nav a")];
const PITCH_RATIO = 0.72;
let ready = false;

function chartHeight(layout, width) {
  const isPitch = Boolean(layout.yaxis.scaleanchor);
  const legendSpace = layout.annotations?.length > 2 ? 10 : 110;
  return isPitch ? Math.min(layout.height, PITCH_RATIO * width + legendSpace) : layout.height;
}

function drawChart(box) {
  const { data, layout } = charts[box.dataset.chart];
  const height = chartHeight(layout, box.clientWidth);
  if (box.classList.contains("js-plotly-plot")) {
    Plotly.relayout(box, { width: box.clientWidth, height });
    return;
  }
  Plotly.newPlot(box, data, { ...layout, width: box.clientWidth, height }, { displayModeBar: false });
}

function drawVisibleCharts() {
  if (!ready) return;
  document.querySelectorAll(".chart").forEach((box) => {
    if (box.offsetParent) drawChart(box);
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
  drawVisibleCharts();
}

document.querySelectorAll(".choice").forEach((choice) => {
  choice.addEventListener("change", () => showChoice(choice));
});
window.addEventListener("hashchange", showScreen);
window.addEventListener("resize", drawVisibleCharts);
showScreen();

window.addEventListener("load", async () => {
  if (!window.Plotly) {
    document.querySelector(".problem").hidden = false;
    return;
  }
  await Promise.all(["400", "700"].map((weight) => document.fonts.load(`${weight} 16px Afacad`, "aąśł")));
  ready = true;
  document.querySelectorAll(".choice").forEach(showChoice);
});
