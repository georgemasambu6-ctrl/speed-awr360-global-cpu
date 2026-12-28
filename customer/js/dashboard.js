// Show dashboard when customer is logged in.
function showDashboard() {
  const token = localStorage.getItem("customerToken");
  const name = localStorage.getItem("customerName") || "";
  document.getElementById("authSection").style.display = token ? "none" : "block";
  document.getElementById("dashboardSection").style.display = token ? "block" : "none";
  if (token) {
    document.getElementById("welcomeCustomer").textContent = "Karibu " + name;
  }
}
window.showDashboard = showDashboard;
showDashboard();

document.getElementById("logoutBtn").addEventListener("click", () => {
  localStorage.removeItem("customerToken");
  localStorage.removeItem("customerName");
  showDashboard();
  alert("Umetoka. Karibu Tena.");
});
