import { ref, watchEffect } from "vue";
import { vuetify } from "../plugins/vuetify.js";

const STORAGE_KEY = "theme";
const theme = ref(localStorage.getItem(STORAGE_KEY) || "light");

function applyTheme(value) {
  const isDark = value === "dark";
  document.documentElement.classList.toggle("dark", isDark);
  document.documentElement.style.colorScheme = isDark ? "dark" : "light";
  localStorage.setItem(STORAGE_KEY, value);

  // Keep Vuetify's theme in sync so Vuetify components follow the app theme.
  const globalName = vuetify?.theme?.global?.name;
  if (globalName && typeof globalName === "object" && "value" in globalName) {
    globalName.value = value;
  } else if (vuetify?.theme?.global) {
    // Fallback for alternative Vuetify theme APIs.
    vuetify.theme.global.name = value;
  }
}

watchEffect(() => {
  applyTheme(theme.value);
});

export function useTheme() {
  const toggleTheme = () => {
    theme.value = theme.value === "light" ? "dark" : "light";
  };
  const setTheme = (value) => {
    theme.value = value === "dark" ? "dark" : "light";
  };
  return { theme, toggleTheme, setTheme };
}
