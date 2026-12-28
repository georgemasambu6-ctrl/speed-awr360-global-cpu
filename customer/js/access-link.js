// One-device access link from backend.
document.getElementById("getLinkBtn").addEventListener("click", async () => {
  const token = localStorage.getItem("customerToken");
  if (!token) return alert("Ingia kwanza.");

  try {
    const res = await fetch("/api/access/link", {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        "Authorization": "Bearer " + token
      },
      body: JSON.stringify({ deviceId: localStorage.getItem("deviceId") })
    });
    const result = await res.json();
    if (!res.ok) throw new Error(result.message || "Imeshindikana kupata link");
    document.getElementById("accessLink").value = result.link;
  } catch (err) {
    alert(err.message);
  }
});

document.getElementById("copyLinkBtn").addEventListener("click", async () => {
  const link = document.getElementById("accessLink").value;
  if (!link) return alert("Bado hakuna link.");
  await navigator.clipboard.writeText(link);
  alert("Link imekopiwa.");
});
