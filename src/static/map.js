// Leaflet haritası: noktalar, rota çizgisi ve engel işaretleri.

/* global L */

export const OBSTACLE_TYPES = {
  construction: { name: "Yol çalışması", icon: "🚧" },
  pothole: { name: "Çukur", icon: "🕳️" },
  rough_surface: { name: "Bozuk zemin", icon: "🪨" },
  parked_vehicle: { name: "Kaldırımı kapatan araç", icon: "🚗" },
};

const map = L.map("map");
const routeLayer = L.layerGroup().addTo(map);
const obstacleLayer = L.layerGroup().addTo(map);
const visitedLayer = L.layerGroup().addTo(map);
// Gezilen noktalar rota çizgisinin altında kalır. Yüzlerce nokta olduğu için canvas'a çizilir.
map.createPane("visited").style.zIndex = 350;
const visitedRenderer = L.canvas({ pane: "visited" });
const pointMarkers = {};

L.tileLayer("https://tile.openstreetmap.org/{z}/{x}/{y}.png", {
  maxZoom: 19,
  attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> katkıcıları',
}).addTo(map);

const badge = (text, className, size) =>
  L.divIcon({ html: text, className: `marker ${className}`, iconSize: [size, size] });

const POINTS = {
  start: { title: "Başlangıç", icon: badge("A", "start", 30) },
  end: { title: "Varış", icon: badge("B", "end", 30) },
  obstacle: { title: "Bildirilecek yer", icon: badge("!", "obstacle", 30) },
};

export function showCampus(campus) {
  map.fitBounds([
    [campus.south_west.lat, campus.south_west.lon],
    [campus.north_east.lat, campus.north_east.lon],
  ]);
}

export function showPoint(name, point) {
  pointMarkers[name]?.remove();
  delete pointMarkers[name];
  if (!point) return;
  const { title, icon } = POINTS[name];
  pointMarkers[name] = L.marker([point.lat, point.lon], { icon, title, zIndexOffset: 500 }).addTo(map);
}

export function showRoute(points) {
  routeLayer.clearLayers();
  if (!points) return;
  L.polyline(points, { color: "#fff", weight: 10 }).addTo(routeLayer);
  const line = L.polyline(points, { color: "#0a4fa8", weight: 6 }).addTo(routeLayer);
  map.fitBounds(line.getBounds(), { padding: [40, 40] });
}

export function showVisited(points) {
  visitedLayer.clearLayers();
  for (const point of points) {
    L.circleMarker(point, {
      renderer: visitedRenderer,
      pane: "visited",
      interactive: false,
      radius: 4,
      stroke: false,
      fillColor: "#c2410c",
      fillOpacity: 0.75,
    }).addTo(visitedLayer);
  }
}

export function showObstacles(obstacles, onResolve) {
  obstacleLayer.clearLayers();
  for (const obstacle of obstacles) {
    const { name, icon } = OBSTACLE_TYPES[obstacle.type];
    L.marker([obstacle.lat, obstacle.lon], { icon: badge(icon, "obstacle", 34), title: name })
      .bindPopup(() => obstaclePopup(obstacle, name, onResolve))
      .addTo(obstacleLayer);
  }
}

// Notu kullanıcı yazdığı için HTML olarak değil, düz metin olarak eklenir.
function obstaclePopup(obstacle, name, onResolve) {
  const popup = document.createElement("div");
  const date = new Date(obstacle.created_at).toLocaleDateString("tr-TR");
  for (const text of [name, obstacle.note, `${date} tarihinde bildirildi`].filter(Boolean)) {
    const line = document.createElement("p");
    line.textContent = text;
    popup.append(line);
  }
  const button = document.createElement("button");
  button.type = "button";
  button.textContent = "Giderildi";
  button.addEventListener("click", () => {
    map.closePopup();
    onResolve(obstacle);
  });
  popup.append(button);
  return popup;
}

export function onMapClick(handler) {
  map.on("click", (event) => handler({ lat: event.latlng.lat, lon: event.latlng.lng }));
}

export function mapCentre() {
  const { lat, lng } = map.getCenter();
  return { lat, lon: lng };
}

export function focusMap() {
  map.getContainer().focus();
}
