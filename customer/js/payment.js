// Payment + Special Free request.
async function startPayment(type) {
  const token = localStorage.getItem("customerToken");
  if (!token) return alert("Tafadhali ingia kwanza kwenye Karibu Tena.");

  const months = document.getElementById("months").value;

  try {
    const res = await fetch("/api/payment/start", {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        "Authorization": "Bearer " + token
      },
      body: JSON.stringify({ type, months })
    });
    const result = await res.json();
    if (!res.ok) throw new Error(result.message || "Imeshindikana");
    alert(result.message || "Ombi limepokelewa.");
  } catch (err) {
    alert(err.message);
  }
}

document.getElementById("paidButton")
  .addEventListener("click", () => startPayment("paid"));

document.getElementById("specialFreeButton")
  .addEventListener("click", () => startPayment("special-free"));
