// Customer dashboard.
window.showDashboard = function () {
  const section = document.getElementById("dashboard");
  if (!section) return;
  section.classList.remove("hidden");
  section.style.display = "block";

  const nameText = document.getElementById("customerName");
  const name = localStorage.getItem("customerName") || "";
  if (nameText && name) nameText.textContent = name;

  section.scrollIntoView({ behavior: "smooth" });
};

const logoutButton = document.getElementById("logoutButton");
if (logoutButton) {
  logoutButton.addEventListener("click", () => {
    localStorage.removeItem("customerToken");
    localStorage.removeItem("customerName");
    const section = document.getElementById("dashboard");
    if (section) {
      section.classList.add("hidden");
      section.style.display = "none";
    }
    alert("Umetoka. Karibu Tena wakati mwingine.");
  });
}

const copyLink = document.getElementById("copyLink");
if (copyLink) {
  copyLink.addEventListener("click", async () => {
    const link = document.getElementById("accessLink").value;
    if (!link) return alert("Hakuna access link bado.");
    await navigator.clipboard.writeText(link);
    alert("Access link imenakiliwa.");
  });
}

if (localStorage.getItem("customerToken")) {
  window.showDashboard();
}
