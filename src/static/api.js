// Sunucu istekleri. Hata olursa kullanıcıya gösterilebilecek Türkçe bir mesaj fırlatır.

async function request(path, options = {}) {
  let response;
  try {
    response = await fetch(path, options);
  } catch {
    throw new Error("Sunucuya ulaşılamadı. İnternet bağlantınızı kontrol edin.");
  }
  if (response.status === 204) return null;
  const body = await response.json().catch(() => ({}));
  if (!response.ok) {
    throw new Error(
      typeof body.detail === "string" ? body.detail : "İşlem tamamlanamadı, girilen bilgileri kontrol edin.",
    );
  }
  return body;
}

const post = (path, body) =>
  request(path, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
  });

export const getCampus = () => request("/api/campus");
export const getObstacles = () => request("/api/obstacles");
export const findRoute = (query) => post("/api/routes", query);
export const compareAlgorithms = (query) => post("/api/routes/compare", query);
export const reportObstacle = (report) => post("/api/obstacles", report);
export const resolveObstacle = (id, adminKey) =>
  request(`/api/obstacles/${id}`, { method: "DELETE", headers: { "X-Admin-Key": adminKey } });
