const healthElement = document.getElementById("health");

async function showHealth() {
  try {
    const response = await fetch("/health");
    const body = await response.json();
    healthElement.textContent =
      body.database === "ok" ? "çalışıyor" : "çalışıyor, veritabanına ulaşılamıyor";
  } catch {
    healthElement.textContent = "sunucuya ulaşılamıyor";
  }
}

showHealth();
