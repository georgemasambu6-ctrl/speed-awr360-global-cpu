// 50 languages + Mwanza clock. Customer side only.
const LANGUAGES = [
["sw","Kiswahili"],["en","English"],["fr","Français"],["ar","العربية"],["pt","Português"],
["es","Español"],["de","Deutsch"],["it","Italiano"],["nl","Nederlands"],["ru","Русский"],
["zh","中文"],["ja","日本語"],["ko","한국어"],["hi","हिन्दी"],["ur","اردو"],
["bn","বাংলা"],["ta","தமிழ்"],["te","తెలుగు"],["tr","Türkçe"],["fa","فارسی"],
["ha","Hausa"],["yo","Yorùbá"],["ig","Igbo"],["am","አማርኛ"],["so","Soomaali"],
["rw","Kinyarwanda"],["lg","Luganda"],["zu","isiZulu"],["xh","isiXhosa"],["af","Afrikaans"],
["mg","Malagasy"],["ny","Chichewa"],["sn","Shona"],["st","Sesotho"],["tn","Setswana"],
["ln","Lingala"],["kg","Kikongo"],["ak","Akan"],["ee","Eʋegbe"],["wo","Wolof"],
["bm","Bamanankan"],["ff","Fulfulde"],["om","Oromoo"],["ti","ትግርኛ"],["ps","پښتو"],
["id","Bahasa Indonesia"],["ms","Bahasa Melayu"],["vi","Tiếng Việt"],["th","ไทย"],["tl","Filipino"]
];

const WELCOME = {
  sw: "Karibu", en: "Welcome", fr: "Bienvenue", ar: "مرحباً",
  pt: "Bem-vindo", es: "Bienvenido", de: "Willkommen"
};

const languageSelect = document.getElementById("language");
LANGUAGES.forEach(([code, name]) => {
  const option = document.createElement("option");
  option.value = code;
  option.textContent = name;
  languageSelect.appendChild(option);
});

languageSelect.value = localStorage.getItem("language") || "sw";
function applyLanguage() {
  const code = languageSelect.value;
  localStorage.setItem("language", code);
  document.documentElement.lang = code;
  document.getElementById("welcome").textContent = WELCOME[code] || "Welcome";
}
languageSelect.addEventListener("change", applyLanguage);
applyLanguage();

function updateClock() {
  document.getElementById("clock").textContent =
    new Date().toLocaleString("sw-TZ", {
      timeZone: "Africa/Dar_es_Salaam",
      weekday: "long", day: "numeric", month: "long", year: "numeric",
      hour: "2-digit", minute: "2-digit", second: "2-digit"
    });
}
updateClock();
setInterval(updateClock, 1000);
