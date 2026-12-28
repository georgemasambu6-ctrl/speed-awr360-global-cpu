// One device ID for this browser/phone.
if (!localStorage.getItem("deviceId")) {
  const id = (crypto.randomUUID ? crypto.randomUUID() :
    "device-" + Date.now() + "-" + Math.random().toString(16).slice(2));
  localStorage.setItem("deviceId", id);
}
