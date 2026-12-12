import { createApp } from "vue";
import { vuetify } from "./plugins/vuetify.js";
import "./style.css";
import App from "./App.vue";
import router from "./router/index.js";
import { VueQueryPlugin } from "@tanstack/vue-query";
import VueApexCharts from "vue3-apexcharts";
import { createPinia } from "pinia";

const pinia = createPinia();

createApp(App)
  .use(pinia)
  .use(vuetify)
  .use(router)
  .use(VueQueryPlugin)
  .use(VueApexCharts)
  .mount("#app");
