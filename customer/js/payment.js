// Payment request. Real verification happens in the backend.
document.getElementById("payBtn").addEventListener("click", async () => {
  const amount = document.getElementById("amount").value.trim();
  const phone = document.getElementById("payPhone").value.trim();
  const token = localStorage.getItem("customerToken");

  if (!token) {
    alert("Tafadhali ingia kwanza kwenye Karibu Tena.");
    return;
  }
  if (!amount || !phone) {
    alert("Weka kiasi na namba ya simu.");
    return;
  }

  try {
    const res = await fetch("/api/payment/start", {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        "Authorization": "Bearer " + token
      },
      body: JSON.stringify({ amount, phone })
    });
    const result = await res.json();
    if (!res.ok) throw new Error(result.message || "Malipo yameshindikana kuanza");

    alert(result.message || "Ombi la malipo limetumwa. Thibitisha kwenye simu yako.");
  } catch (err) {
    alert(err.message);
  }
});
