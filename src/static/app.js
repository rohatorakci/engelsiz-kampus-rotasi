// Ekranın akışı: form, haritadan nokta seçme, rota ve engel bildirimi.

import { findRoute, getCampus, getObstacles, reportObstacle, resolveObstacle } from "./api.js";
import {
  OBSTACLE_TYPES,
  focusMap,
  mapCentre,
  onMapClick,
  showCampus,
  showObstacles,
  showPoint,
  showRoute,
} from "./map.js";

const PICKED = "haritadan";
const PICK_TEXTS = {
  start: "Haritada başlangıç noktasına dokunun",
  end: "Haritada varış noktasına dokunun",
  obstacle: "Haritada engelin olduğu yere dokunun",
};

const $ = (id) => document.getElementById(id);
const points = { start: null, end: null, obstacle: null };
let places = [];
let picking = null;
let pickButton = null;
let resolving = null;

function paragraph(text, className = "") {
  const element = document.createElement("p");
  element.textContent = text;
  element.className = className;
  return element;
}

const showError = (element, error) => element.replaceChildren(paragraph(error.message, "error"));

// Aynı istek iki kez gönderilmesin diye düğme yanıt gelene kadar kapanır.
async function submit(form, action, errorElement) {
  const button = form.querySelector(".primary");
  button.disabled = true;
  try {
    await action();
  } catch (error) {
    showError(errorElement, error);
  } finally {
    button.disabled = false;
  }
}

function fillPlaces(select) {
  select.replaceChildren(new Option("Seçin", ""));
  places.forEach((place, index) => select.add(new Option(place.name, index)));
}

function setPoint(name, point) {
  points[name] = point;
  showPoint(name, point);
  if (name !== "obstacle") clearRoute();
}

function clearRoute() {
  showRoute(null);
  $("result").replaceChildren();
}

function startPicking(name, button) {
  picking = name;
  pickButton = button;
  $("pick-text").textContent = PICK_TEXTS[name];
  if (name === "obstacle") $("report-result").replaceChildren();
  $("pick-bar").hidden = false;
  document.body.classList.add("picking");
  $("map").scrollIntoView({ block: "nearest" });
  focusMap();
}

function stopPicking() {
  picking = null;
  $("pick-bar").hidden = true;
  document.body.classList.remove("picking");
  pickButton.focus();
}

function pick(point) {
  if (!picking) return;
  const select = picking === "obstacle" ? null : $(picking);
  if (select) {
    if (!select.querySelector(`[value="${PICKED}"]`)) {
      select.add(new Option("Haritada seçilen nokta", PICKED));
    }
    select.value = PICKED;
  } else {
    $("report-result").replaceChildren(paragraph("Yer seçildi."));
  }
  setPoint(picking, point);
  stopPicking();
}

async function updateRoute() {
  const profile = document.querySelector("[name=profile]:checked").value;
  clearRoute();
  const route = await findRoute({ start: points.start, end: points.end, profile });
  showRoute(route.points);
  $("result").replaceChildren(...describe(route));
}

function describe(route) {
  const extra = route.length_m - route.shortest_length_m;
  const lines = [
    paragraph(`${route.length_m} m`, "distance"),
    paragraph(
      extra > 0
        ? `En kısa yol ${route.shortest_length_m} m. Bu rota ${extra} m daha uzun ama seçilen profile daha uygun.`
        : "Bu aynı zamanda en kısa yol.",
    ),
    paragraph(route.stairs ? `Yol üzerinde ${route.stairs} merdiven var.` : "Merdiven yok."),
  ];
  if (route.obstacles.length) {
    const names = route.obstacles.map((obstacle) => OBSTACLE_TYPES[obstacle.type].name);
    lines.push(paragraph(`Yol üzerinde bildirilen engel: ${names.join(", ")}.`, "error"));
  }
  if (!route.obstacles_available) {
    lines.push(paragraph("Bildirilen engeller şu anda okunamıyor, rota onları içermiyor.", "error"));
  }
  return lines;
}

async function refreshObstacles() {
  showObstacles(await getObstacles(), (obstacle) => {
    resolving = obstacle;
    $("resolve-result").textContent = "";
    $("resolve-dialog").showModal();
  });
}

// Engeller değişince ekrandaki rota eski kalmasın.
async function afterObstacleChange() {
  await refreshObstacles();
  if ($("result").childElementCount) {
    await updateRoute().catch((error) => showError($("result"), error));
  }
}

for (const name of ["start", "end"]) {
  $(name).addEventListener("change", (event) => {
    const place = places[event.target.value];
    setPoint(name, place ? { lat: place.lat, lon: place.lon } : null);
  });
}

for (const radio of document.querySelectorAll("[name=profile]")) {
  radio.addEventListener("change", clearRoute);
}

for (const button of document.querySelectorAll("[data-pick]")) {
  button.addEventListener("click", () => startPicking(button.dataset.pick, button));
}

onMapClick(pick);
$("pick-centre").addEventListener("click", () => pick(mapCentre()));
$("pick-cancel").addEventListener("click", stopPicking);
document.addEventListener("keydown", (event) => {
  if (event.key === "Escape" && picking) stopPicking();
});

$("route-form").addEventListener("submit", (event) => {
  event.preventDefault();
  submit(event.target, updateRoute, $("result"));
});

$("report-form").addEventListener("submit", (event) => {
  event.preventDefault();
  const result = $("report-result");
  submit(
    event.target,
    async () => {
      if (!points.obstacle) throw new Error("Önce engelin yerini haritadan seçin.");
      await reportObstacle({ type: $("type").value, note: $("note").value, ...points.obstacle });
      event.target.reset();
      setPoint("obstacle", null);
      result.replaceChildren(paragraph("Teşekkürler, engel haritaya eklendi."));
      await afterObstacleChange();
    },
    result,
  );
});

$("resolve-form").addEventListener("submit", (event) => {
  event.preventDefault();
  submit(
    event.target,
    async () => {
      await resolveObstacle(resolving.id, $("admin-key").value);
      $("resolve-dialog").close();
      await afterObstacleChange();
    },
    $("resolve-result"),
  );
});
$("resolve-cancel").addEventListener("click", () => $("resolve-dialog").close());

async function load() {
  for (const [value, { name }] of Object.entries(OBSTACLE_TYPES)) {
    $("type").add(new Option(name, value));
  }
  const campus = await getCampus();
  places = campus.places.sort((a, b) => a.name.localeCompare(b.name, "tr"));
  $("campus-name").textContent = campus.name;
  fillPlaces($("start"));
  fillPlaces($("end"));
  showCampus(campus);
  await refreshObstacles();
}

load().catch((error) => showError($("result"), error));
