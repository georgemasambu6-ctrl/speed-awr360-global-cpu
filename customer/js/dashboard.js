// Customer dashboard.
window.showDashboard = function () {
  const section = document.getElementById("dashboardSection");
  if (section) section.style.display = "block";

  const nameText = document.getElementById("customerNameText");
  const name = localStorage.getItem("customerName") || "";
  if (nameText && name) nameText.textContent = name;

  if (section) section.scrollIntoView({ behavior: "smooth" });
};

const logoutButton = document.getElementById("logoutButton");
if (logoutButton) {
  logoutButton.addEventListener("click", () => {
    localStorage.removeItem("customerToken");
    localStorage.removeItem("customerName");
    const section = document.getElementById("dashboardSection");
    if (section) section.style.display = "none";
    alert("Umetoka. Karibu Tena wakati mwingine.");
  });
}

// If already logged in, show dashboard.
if (localStorage.getItem("customerToken")) {
  window.showDashboard();
}
