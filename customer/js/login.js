// Customer login: Karibu Tena.
document.getElementById("loginForm").addEventListener("submit", async (e) => {
  e.preventDefault();

  const data = {
    emailOrPhone: document.getElementById("loginEmail").value.trim(),
    password: document.getElementById("loginPassword").value
  };

  try {
    const res = await fetch("/api/auth/login", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(data)
    });
    const result = await res.json();
    if (!res.ok) throw new Error(result.message || "Imeshindikana kuingia");

    localStorage.setItem("customerToken", result.token);
    localStorage.setItem("customerName", result.name || "");
    alert("Karibu Tena " + (result.name || ""));
    e.target.reset();
    if (window.showDashboard) window.showDashboard();
  } catch (err) {
    alert(err.message);
  }
});
