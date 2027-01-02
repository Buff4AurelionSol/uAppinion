import { createApp } from "vue";
import { vuetify } from "./plugins/vuetify.js";
import "./style.css";
import App from "./App.vue";
import router from "./router/index.js";
import { VueQueryPlugin } from "@tanstack/vue-query";
import VueApexCharts from "vue3-apexcharts";
import { createPinia } from "pinia";
import { queryClient } from "./api/queryClient";
import { startAuthChannel } from "./api/authChannel";

const pinia = createPinia();

createApp(App)
  .use(pinia)
  .use(vuetify)
  .use(router)
  .use(VueQueryPlugin, { queryClient })
  .use(VueApexCharts)
  .mount("#app");

startAuthChannel();
