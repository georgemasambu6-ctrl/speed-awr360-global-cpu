// Customer registration. Sends data to the secure backend only.
document.getElementById("registerForm").addEventListener("submit", async (e) => {
  e.preventDefault();

  const data = {
    name: document.getElementById("regName").value.trim(),
    email: document.getElementById("regEmail").value.trim(),
    phone: document.getElementById("regPhone").value.trim(),
    accountType: document.getElementById("accountType").value,
    password: document.getElementById("regPassword").value
  };

  try {
    const res = await fetch("/api/auth/register", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(data)
    });
    const result = await res.json();
    if (!res.ok) throw new Error(result.message || "Imeshindikana kujisajili");

    if (data.accountType === "special-free") {
      alert("Ombi lako la Special Free Access limepokelewa. Litasubiri kukaguliwa na kuidhinishwa.");
    } else {
      alert("Umejisajili vizuri. Sasa ingia kwenye Karibu Tena.");
    }
    e.target.reset();
  } catch (err) {
    alert(err.message);
  }
});
