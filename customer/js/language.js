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

document.getElementById("languageSelect")
  .addEventListener("change", (e) => {
    const lang = e.target.value;
    document.getElementById("welcomeText").textContent =
      translations[lang] || translations.sw;
    localStorage.setItem("language", lang);
  });

// Restore saved language.
const savedLanguage = localStorage.getItem("language");
if (savedLanguage && translations[savedLanguage]) {
  document.getElementById("languageSelect").value = savedLanguage;
  document.getElementById("welcomeText").textContent =
    translations[savedLanguage];
}
