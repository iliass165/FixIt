// FixIt - Client API (fetch) vers le backend Django
// L'API tourne sur http://127.0.0.1:8000 (voir README backend)
const API_BASE = "http://127.0.0.1:8000/api";

function getToken() {
  return localStorage.getItem("fixit_access");
}
function getRefresh() {
  return localStorage.getItem("fixit_refresh");
}
function getUser() {
  try {
    return JSON.parse(localStorage.getItem("fixit_user") || "null");
  } catch (e) {
    return null;
  }
}
function saveUser(user) {
  localStorage.setItem("fixit_user", JSON.stringify(user));
}
function saveTokens(data) {
  if (data.access) localStorage.setItem("fixit_access", data.access);
  if (data.refresh) localStorage.setItem("fixit_refresh", data.refresh);
}
function logout() {
  localStorage.removeItem("fixit_access");
  localStorage.removeItem("fixit_refresh");
  localStorage.removeItem("fixit_user");
  window.location.href = "index.html";
}

async function api(path, options = {}) {
  const headers = Object.assign({ "Content-Type": "application/json" }, options.headers || {});
  const token = getToken();
  if (token) headers["Authorization"] = "Bearer " + token;

  let res;
  try {
    res = await fetch(API_BASE + path, Object.assign({}, options, { headers }));
  } catch (e) {
    throw new Error("Backend Django injoignable. Lance : .\\.venv\\Scripts\\python.exe backend\\manage.py runserver 127.0.0.1:8000");
  }

  const text = await res.text();
  let data = {};
  try { data = text ? JSON.parse(text) : {}; } catch (e) { data = { detail: text }; }

  if (res.status === 401 && token && !path.includes("/auth/")) {
    // Token expire : on tente un refresh simple via /me/ (sinon deconnexion)
    logout();
    throw new Error("Session expiree, reconnecte-toi.");
  }
  if (!res.ok) {
    const msg = data.detail || JSON.stringify(data);
    throw new Error(msg);
  }
  return data;
}

function esc(s) {
  return String(s == null ? "" : s)
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;");
}

function starsHTML(note) {
  const n = Math.round(Number(note || 0));
  return "★".repeat(n) + "☆".repeat(Math.max(0, 5 - n));
}

function statusBadge(statut) {
  const map = {
    en_attente: "orange",
    acceptee: "violet",
    refusee: "red",
    en_cours: "violet",
    terminee: "green",
    annulee: "red",
  };
  const label = {
    en_attente: "En attente",
    acceptee: "Acceptée",
    refusee: "Refusée",
    en_cours: "En cours",
    terminee: "Terminée",
    annulee: "Annulée",
  };
  return `<span class="badge ${map[statut] || ""}">${label[statut] || esc(statut)}</span>`;
}

function showAlert(container, message, type) {
  container.innerHTML = message
    ? `<div class="alert ${type || "error"}">${esc(message)}</div>`
    : "";
}

function renderHeader() {
  const user = getUser();
  const box = document.getElementById("auth-box");
  if (!box) return;
  if (user) {
    box.innerHTML = `
      <span class="user-chip">${esc(user.nom)} (${esc(user.role)})</span>
      <a href="dashboard.html">Mon espace</a>
      <a href="#" id="logout-link">Déconnexion</a>`;
    const link = document.getElementById("logout-link");
    if (link) link.addEventListener("click", (e) => { e.preventDefault(); logout(); });
  } else {
    box.innerHTML = `
      <a href="login.html">Connexion</a>
      <a href="register.html">Inscription</a>`;
  }
}

document.addEventListener("DOMContentLoaded", renderHeader);
