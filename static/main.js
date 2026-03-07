// main.js – Frontend-Logik (Geolocation, Filter, Modal, Navigation)

function byId(id) {
  return document.getElementById(id);
}

function setValue(id, value) {
  const el = byId(id);
  if (el) el.value = String(value);
}

// ------------------------------
// Geolocation
// ------------------------------
function getGeolocation() {
  return new Promise((resolve, reject) => {
    if (!navigator.geolocation) {
      reject(new Error("Geolocation wird nicht unterstützt."));
      return;
    }

    navigator.geolocation.getCurrentPosition(
      (pos) => resolve(pos.coords),
      (err) => reject(err),
      { enableHighAccuracy: true, timeout: 10000, maximumAge: 0 }
    );
  });
}

function redirectWithCoords(lat, lon) {
  const url = new URL(window.location.href);
  const params = url.searchParams;

  params.set("lat", String(lat));
  params.set("lon", String(lon));

  if (!params.get("radius")) params.set("radius", "3");
  if (!params.get("category")) params.set("category", "all");

  window.location.href = url.toString();
}

async function locateAndSubmitSearch() {
  try {
    const coords = await getGeolocation();

    setValue("search-lat", coords.latitude);
    setValue("search-lon", coords.longitude);
    setValue("device-lat", coords.latitude);
    setValue("device-lon", coords.longitude);

    const form = byId("search-form");
    if (form) form.submit();
  } catch (e) {
    const statusEl = byId("status-message");
    if (statusEl) {
      statusEl.textContent =
        "Standort konnte nicht ermittelt werden. Bitte Browser-Standort erlauben oder Filter ohne Standort nutzen.";
    }
  }
}

// ------------------------------
// Navigation (Route steps Toggle)
// ------------------------------
function setupNavigationToggle() {
  const btn = byId("nav-toggle");
  const panel = byId("nav-steps");
  if (!btn || !panel) return;

  btn.addEventListener("click", () => {
    const hidden = panel.style.display === "none" || panel.style.display === "";
    panel.style.display = hidden ? "block" : "none";
    btn.textContent = hidden ? "Navigation ausblenden" : "Navigation anzeigen";
  });
}

// ------------------------------
// Modal (Add place)
// ------------------------------
function setupAddModal() {
  const openBtn = byId("open-add-modal");
  const closeBtn = byId("close-add-modal");
  const modal = byId("add-modal");
  if (!openBtn || !closeBtn || !modal) return;

  const open = () => (modal.style.display = "flex");
  const close = () => (modal.style.display = "none");

  openBtn.addEventListener("click", open);
  closeBtn.addEventListener("click", close);

  // ESC schließt Modal
  document.addEventListener("keydown", (e) => {
    if (e.key === "Escape") close();
  });

  // Klick auf Overlay schließt Modal
  modal.addEventListener("click", (e) => {
    if (e.target === modal) close();
  });
}

// ------------------------------
// Init
// ------------------------------
document.addEventListener("DOMContentLoaded", () => {
  // Button: Standort aktualisieren
  const refreshBtn = byId("btn-refresh");
  if (refreshBtn) refreshBtn.addEventListener("click", locateAndSubmitSearch);

  setupNavigationToggle();
  setupAddModal();

  // Beim ersten Laden: Koordinaten holen und (falls noch keine lat/lon) redirecten
  const hasLocationEl = byId("has-location-params");
  const hasLocationParams = hasLocationEl && hasLocationEl.value === "1";

  getGeolocation()
    .then((coords) => {
      setValue("device-lat", coords.latitude);
      setValue("device-lon", coords.longitude);

      if (!hasLocationParams) {
        redirectWithCoords(coords.latitude, coords.longitude);
      }
    })
    .catch(() => {
      // kein Fehler-Alert notwendig → App bleibt benutzbar ohne Standort
    });
});

