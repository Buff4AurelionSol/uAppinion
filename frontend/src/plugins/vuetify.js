import "vuetify/styles";
import { createVuetify } from "vuetify";
import * as components from "vuetify/components";
import * as directives from "vuetify/directives";

const storageKey = "theme";

function getStoredTheme() {
  if (typeof window === "undefined") return "light";
  const stored = window.localStorage.getItem(storageKey);
  return stored === "dark" ? "dark" : "light";
}

const shared = {
  primary: "#0284c7", // sky-600
  secondary: "#475569",
  error: "#dc2626",
  info: "#0284c7",
  success: "#059669",
  warning: "#d97706",
};

export const vuetify = createVuetify({
  components,
  directives,
  theme: {
    defaultTheme: getStoredTheme(),
    themes: {
      light: {
        dark: false,
        colors: {
          ...shared,
          background: "#f3f4f6", // gray-100
          surface: "#ffffff",
          "surface-variant": "#e5e7eb", // gray-200
          "on-background": "#1f2937", // gray-800
          "on-surface": "#1f2937",
        },
      },
      dark: {
        dark: true,
        colors: {
          ...shared,
          primary: "#38bdf8", // sky-400 for contrast on dark
          background: "#0a0a0a", // near-black
          surface: "#1f2937", // gray-800
          "surface-variant": "#374151", // gray-700
          "on-background": "#f3f4f6", // gray-100
          "on-surface": "#f3f4f6",
        },
      },
    },
  },
});
