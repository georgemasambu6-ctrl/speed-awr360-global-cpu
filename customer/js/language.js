// Language selector.
const translations = {
  sw: "Karibu Speed AWR360 Global",
  en: "Welcome to Speed AWR360 Global",
  fr: "Bienvenue sur Speed AWR360 Global",
  ar: "مرحبا بكم في Speed AWR360 Global",
  zh: "欢迎来到 Speed AWR360 Global",
  es: "Bienvenido a Speed AWR360 Global",
  pt: "Bem-vindo ao Speed AWR360 Global",
  hi: "Speed AWR360 Global में आपका स्वागत है"
};

const languageSelect = document.getElementById("language");
const welcomeText = document.getElementById("welcome");

function setLanguage(lang) {
  if (!translations[lang]) lang = "sw";
  languageSelect.value = lang;
  welcomeText.textContent = translations[lang];
  localStorage.setItem("language", lang);
}

languageSelect.addEventListener("change", (e) => {
  setLanguage(e.target.value);
});

setLanguage(localStorage.getItem("language") || "sw");
