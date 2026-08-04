/*
 * app.js
 * ------
 * All frontend logic for HealthMate in plain (vanilla) JavaScript.
 *
 * It talks to the Flask REST API using fetch(). The JWT token returned at
 * login is stored in localStorage for this simple local demo, and sent on
 * every protected request as:  Authorization: Bearer <token>
 */

// Base URL of the backend API. Change this if your backend runs elsewhere.
const API_BASE = "http://127.0.0.1:5000/api";

// --- Small helpers for storing the login token and user name ---

function saveToken(token) {
  localStorage.setItem("healthmate_token", token);
}

function getToken() {
  return localStorage.getItem("healthmate_token");
}

function saveUserName(name) {
  localStorage.setItem("healthmate_user", name);
}

function getUserName() {
  return localStorage.getItem("healthmate_user") || "";
}

function clearAuth() {
  localStorage.removeItem("healthmate_token");
  localStorage.removeItem("healthmate_user");
}

// Show a message in an element, styled as success or error.
function showMessage(elementId, text, isError) {
  const element = document.getElementById(elementId);
  if (!element) return;
  element.textContent = text;
  element.className = "message " + (isError ? "error" : "success");
}

// ---------------------------------------------------------------------------
// REGISTER
// ---------------------------------------------------------------------------
async function handleRegister(event) {
  event.preventDefault();

  const name = document.getElementById("name").value.trim();
  const email = document.getElementById("email").value.trim();
  const password = document.getElementById("password").value;

  try {
    const response = await fetch(`${API_BASE}/auth/register`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ name, email, password }),
    });

    const data = await response.json();

    if (response.ok) {
      showMessage("message", "Account created! Redirecting to login...", false);
      setTimeout(() => (window.location.href = "login.html"), 1200);
    } else {
      showMessage("message", data.error || "Registration failed.", true);
    }
  } catch (error) {
    showMessage("message", "Could not reach the server. Is the backend running?", true);
  }
}

// ---------------------------------------------------------------------------
// LOGIN
// ---------------------------------------------------------------------------
async function handleLogin(event) {
  event.preventDefault();

  const email = document.getElementById("email").value.trim();
  const password = document.getElementById("password").value;

  try {
    const response = await fetch(`${API_BASE}/auth/login`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ email, password }),
    });

    const data = await response.json();

    if (response.ok) {
      saveToken(data.access_token);
      saveUserName(data.user.name);
      window.location.href = "dashboard.html";
    } else {
      showMessage("message", data.error || "Login failed.", true);
    }
  } catch (error) {
    showMessage("message", "Could not reach the server. Is the backend running?", true);
  }
}

// ---------------------------------------------------------------------------
// DASHBOARD
// ---------------------------------------------------------------------------
function initDashboard() {
  // If there is no token, the user is not logged in: send them to login.
  if (!getToken()) {
    window.location.href = "login.html";
    return;
  }

  // Show a welcome message.
  document.getElementById("welcome").textContent = "Hello, " + getUserName();

  // Wire up buttons and forms.
  document.getElementById("logout-btn").addEventListener("click", handleLogout);
  document.getElementById("upload-form").addEventListener("submit", handleUpload);
  document.getElementById("modal-close").addEventListener("click", closeModal);

  // Load the user's existing reports.
  loadReports();
}

function handleLogout() {
  clearAuth();
  window.location.href = "login.html";
}

// Upload a file and display the processed result.
async function handleUpload(event) {
  event.preventDefault();

  const fileInput = document.getElementById("file-input");
  if (!fileInput.files.length) {
    showMessage("upload-message", "Please choose a file first.", true);
    return;
  }

  const formData = new FormData();
  formData.append("file", fileInput.files[0]);

  showMessage("upload-message", "Processing document, please wait...", false);

  try {
    const response = await fetch(`${API_BASE}/reports/upload`, {
      method: "POST",
      headers: { Authorization: "Bearer " + getToken() },
      body: formData, // note: do NOT set Content-Type; the browser sets it.
    });

    const data = await response.json();

    if (response.ok) {
      showMessage("upload-message", data.message, false);
      displayResult(data.report);
      fileInput.value = "";
      loadReports(); // refresh the history list.
    } else {
      showMessage("upload-message", data.error || "Upload failed.", true);
    }
  } catch (error) {
    showMessage("upload-message", "Could not reach the server.", true);
  }
}

// Show the just-processed report in the "Processed Result" box.
function displayResult(report) {
  document.getElementById("result").classList.remove("hidden");
  document.getElementById("result-filename").textContent = report.filename;
  document.getElementById("result-text").textContent =
    report.extracted_text || "(no text detected)";
  document.getElementById("result-summary").textContent = report.summary || "";
}

// Load all of the user's reports and display them as cards.
async function loadReports() {
  const listElement = document.getElementById("reports-list");

  try {
    const response = await fetch(`${API_BASE}/reports`, {
      headers: { Authorization: "Bearer " + getToken() },
    });

    if (response.status === 401) {
      // Token expired or invalid: log out.
      handleLogout();
      return;
    }

    const data = await response.json();
    const reports = data.reports || [];

    if (reports.length === 0) {
      listElement.innerHTML = '<p class="hint">No reports yet. Upload one above.</p>';
      return;
    }

    // Build a card for each report.
    listElement.innerHTML = "";
    reports.forEach((report) => {
      const card = document.createElement("div");
      card.className = "report-card";

      const date = new Date(report.uploaded_at).toLocaleString();
      // Show a short preview of the summary.
      const shortSummary = (report.summary || "").slice(0, 120);

      card.innerHTML = `
        <div class="report-info">
          <strong>${escapeHtml(report.filename)}</strong>
          <span class="report-date">${date}</span>
          <p class="report-summary">${escapeHtml(shortSummary)}...</p>
        </div>
        <div class="report-actions">
          <button class="btn btn-secondary small-btn" data-view="${report.id}">View</button>
          <button class="btn btn-danger small-btn" data-delete="${report.id}">Delete</button>
        </div>
      `;
      listElement.appendChild(card);
    });

    // Attach click handlers to the new buttons.
    listElement.querySelectorAll("[data-view]").forEach((btn) => {
      btn.addEventListener("click", () => viewReport(btn.dataset.view));
    });
    listElement.querySelectorAll("[data-delete]").forEach((btn) => {
      btn.addEventListener("click", () => deleteReport(btn.dataset.delete));
    });
  } catch (error) {
    listElement.innerHTML =
      '<p class="hint error">Could not load reports.</p>';
  }
}

// Fetch and show a single report in the modal.
async function viewReport(reportId) {
  try {
    const response = await fetch(`${API_BASE}/reports/${reportId}`, {
      headers: { Authorization: "Bearer " + getToken() },
    });
    const data = await response.json();

    if (!response.ok) {
      alert(data.error || "Could not load report.");
      return;
    }

    const report = data.report;
    document.getElementById("modal-filename").textContent = report.filename;
    document.getElementById("modal-date").textContent =
      new Date(report.uploaded_at).toLocaleString();
    document.getElementById("modal-text").textContent =
      report.extracted_text || "(no text detected)";
    document.getElementById("modal-summary").textContent = report.summary || "";
    document.getElementById("report-modal").classList.remove("hidden");
  } catch (error) {
    alert("Could not reach the server.");
  }
}

function closeModal() {
  document.getElementById("report-modal").classList.add("hidden");
}

// Delete a report after confirming with the user.
async function deleteReport(reportId) {
  if (!confirm("Are you sure you want to delete this report?")) {
    return;
  }

  try {
    const response = await fetch(`${API_BASE}/reports/${reportId}`, {
      method: "DELETE",
      headers: { Authorization: "Bearer " + getToken() },
    });
    const data = await response.json();

    if (response.ok) {
      loadReports(); // refresh the list.
    } else {
      alert(data.error || "Could not delete report.");
    }
  } catch (error) {
    alert("Could not reach the server.");
  }
}

// Basic protection against HTML injection when showing user content.
function escapeHtml(text) {
  const div = document.createElement("div");
  div.textContent = text;
  return div.innerHTML;
}
