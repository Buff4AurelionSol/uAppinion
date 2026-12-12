<script setup>
import { computed, ref, watch } from "vue";
import Select from "../../../components/Select.vue";
import { useQuery } from "@tanstack/vue-query";
import { apiBooks } from "../services/apiBook.js";
import { MONTH_NAMES, statusesValues } from "../consts/booksConsts.js";
import { useTheme } from "../../../const/useTheme.js";
import BarChart from "../../../components/BarChart.vue";
import TopComponent from "../../../components/TopComponent.vue";

const filters = ref({
  year: "Todos",
  status: "read",
  start_date: "",
  end_date: "",
});

watch(
  () => filters.value.year,
  (newYear) => {
    if (newYear !== "Periodo personalizado") {
      filters.value.start_date = "";
      filters.value.end_date = "";
    }
  },
);

const { theme } = useTheme();
const cleanFiltersParams = computed(() => {
  const params = { status: filters.value.status };

  if (filters.value.year === "Todos") return params;
  if (filters.value.year === "Periodo personalizado") {
    return {
      ...params,
      start_date: filters.value.start_date,
      end_date: filters.value.end_date,
    };
  }

  return { ...params, year: filters.value.year };
});

const isQueryEnabled = computed(() => {
  if (filters.value.year === "Periodo personalizado") {
    return !!(filters.value.start_date && filters.value.end_date);
  }

  return true;
});

const { data: metricsData, isLoading: isLoadingMetrics } = useQuery({
  queryKey: ["myMetricsBooks", cleanFiltersParams],
  queryFn: () => apiBooks.getMyMetrics(cleanFiltersParams.value),
  enabled: isQueryEnabled,
});

const { data: myYearsData, isLoading: isLoadingYearsData } = useQuery({
  queryKey: ["myBooksYear"],
  queryFn: apiBooks.getMyYears,
});

const yearWithAll = computed(() => {
  return ["Todos", ...(myYearsData.value || []), "Periodo personalizado"];
});

const isCustomPeriod = computed(
  () => filters.value.year === "Periodo personalizado",
);

const isSingleYearSelected = computed(() => {
  const { year, start_date, end_date } = filters.value;

  if (year !== "Todos" && year !== "Periodo personalizado") {
    return true;
  }

  if (year === "Periodo personalizado" && start_date && end_date) {
    const auxFirstDate = start_date.slice(0, 4);
    const auxEndDate = end_date.slice(0, 4);
    return auxFirstDate === auxEndDate;
  }

  return false;
});

const subTitlePerPeriod = computed(() => {
  if (
    isCustomPeriod.value &&
    filters.value.start_date &&
    filters.value.end_date
  ) {
    return `${filters.value.start_date} al ${filters.value.end_date}`;
  }
  if (isSingleYearSelected.value) {
    return filters.value.year;
  }

  return "Todos los años";
});

const formatPeriodData = (periodArray, keyValueData = "total") => {
  const data = periodArray ?? [];

  if (isSingleYearSelected.value) {
    const monthData = new Array(12).fill(0);
    data.forEach((item) => {
      const monthIndex = parseInt(item?.period.slice(5, 7), 10);
      if (monthIndex >= 1 && monthIndex <= 12) {
        monthData[monthIndex - 1] = item[keyValueData] ?? 0;
      }
    });

    return {
      categories: MONTH_NAMES,
      seriesData: monthData,
    };
  }

  const sorted = [...data]
    .map((item) => ({
      period:
        item?.period == null || String(item.period).trim() === ""
          ? "Sin fecha"
          : String(item.period).trim(),
      value: Number(item?.[keyValueData] ?? 0),
    }))
    .sort((a, b) => {
      if (a.period === "Sin fecha") return 1;
      if (b.period === "Sin fecha") return -1;
      return a.period.localeCompare(b.period);
    });
  const categories = sorted.map((item) => item.period);
  const seriesData = sorted.map((item) => item.value);
  return { categories, seriesData };
};

const getBaseChartOptions = (categories) => {
  const isDark = theme.value === "dark";
  const textColor = isDark ? "#d1d5db" : "#4b5563";
  const gridColor = isDark ? "#374151" : "#e5e7eb";

  return {
    chart: {
      type: "bar",
      toolbar: { show: false },
      foreColor: textColor,
      background: "transparent",
    },
    theme: { mode: isDark ? "dark" : "light" },
    plotOptions: {
      bar: { borderRadius: 4, horizontal: false },
    },
    dataLabels: { enabled: false },
    xaxis: {
      categories,
      labels: { style: { colors: textColor } },
      axisBorder: { color: gridColor },
      axisTicks: { color: gridColor },
    },
    yaxis: {
      decimalsInFloat: 0,
      labels: {
        formatter: (value) => Math.floor(value),
        style: { colors: textColor },
      },
    },
    grid: { borderColor: gridColor, strokeDashArray: 4 },
    tooltip: { theme: isDark ? "dark" : "light" },
  };
};

//LIBROS POR PERIODO
const processedBooksCharData = computed(() =>
  formatPeriodData(metricsData.value?.books_per_period, "total"),
);

const titlesBookPerPeriod = computed(() =>
  isSingleYearSelected.value ? "Libros por mes" : "Libros por año",
);

const bookChartSeries = computed(() => [
  {
    name: filters.value.status === "read" ? "Libros Leidos" : "Libros",
    data: processedBooksCharData.value.seriesData,
  },
]);

const bookChartOptions = computed(() =>
  getBaseChartOptions(processedBooksCharData.value.categories),
);

//PÁGINAS POR PERIODO
const processedPagesCharData = computed(() =>
  formatPeriodData(metricsData.value?.pages_per_period, "total_pages"),
);

const titlesPagesPerPeriod = computed(() =>
  isSingleYearSelected.value ? "Páginas por mes" : "Páginas por año",
);

const pagesChartSeries = computed(() => [
  {
    name: filters.value.status === "read" ? "Paginas Leidos" : "Páginas",
    data: processedPagesCharData.value.seriesData,
  },
]);

const pagesChartOptions = computed(() =>
  getBaseChartOptions(processedPagesCharData.value.categories),
);

const topAuthors = computed(() => metricsData.value?.top_authors ?? []);
const topGenres = computed(() => metricsData.value?.top_genres ?? []);
</script>

<template>
  <div class="page-container">
    <div class="flex flex-col gap-5">
      <header>
        <h2 class="page-title">Métricas de mis libros</h2>
        <p class="page-subtitle">
          Analiza tus hábitos de consumo a lo largo del tiempo
        </p>
      </header>
      <div class="flex flex-col gap-6">
        <section class="surface-card flex w-full flex-wrap items-end gap-4 p-4">
          <div class="w-48 min-w-45">
            <Select
              labelSelect="Año"
              v-model="filters.year"
              :values="yearWithAll"
            />
          </div>
          <div class="w-48 min-w-45">
            <Select
              labelSelect="Estado"
              v-model="filters.status"
              :values="statusesValues"
            />
          </div>
          <div class="flex min-w-42.5 flex-col gap-1.5">
            <label
              class="text-xs font-medium"
              :class="
                isCustomPeriod ? 'text-app-text-muted' : 'text-app-text-subtle'
              "
              >Desde</label
            >
            <input
              type="date"
              v-model="filters.start_date"
              :disabled="!isCustomPeriod"
              class="input-base"
            />
          </div>
          <div class="flex min-w-42.5 flex-col gap-1.5">
            <label
              class="text-xs font-medium"
              :class="
                isCustomPeriod ? 'text-app-text-muted' : 'text-app-text-subtle'
              "
              >Hasta</label
            >
            <input
              type="date"
              v-model="filters.end_date"
              :disabled="!isCustomPeriod"
              class="input-base"
            />
          </div>
        </section>
        <section class="flex w-full gap-2 items-center">
          <div class="grid w-full grid-cols-1 gap-3 md:grid-cols-3">
            <article class="surface-card p-5">
              <p class="text-2xl font-bold text-app-text">
                {{ metricsData?.total_books }}
              </p>
              <p class="mt-1 text-sm text-app-text-muted">Libros</p>
            </article>
            <article class="surface-card p-5">
              <p class="text-2xl font-bold text-app-text">
                {{ metricsData?.total_pages_read }}
              </p>
              <p class="mt-1 text-sm text-app-text-muted">Páginas</p>
            </article>
            <article class="surface-card p-5">
              <p class="text-2xl font-bold text-app-text">
                {{ metricsData?.average_pages_read }}
              </p>
              <p class="mt-1 text-sm text-app-text-muted">
                Promedio de páginas
              </p>
            </article>
          </div>
        </section>
        <div class="flex gap-4 flex-col md:flex-row">
          <BarChart
            :mainTitle="titlesBookPerPeriod"
            :subTitle="subTitlePerPeriod"
            :series="bookChartSeries"
            :options="bookChartOptions"
            :isLoading="isLoadingMetrics"
          />
          <BarChart
            :mainTitle="titlesPagesPerPeriod"
            :subTitle="subTitlePerPeriod"
            :series="pagesChartSeries"
            :options="pagesChartOptions"
            :isLoading="isLoadingMetrics"
          />
        </div>
        <div class="flex gap-4 flex-col md:flex-row">
          <TopComponent
            title="Autores más leídos"
            :subTitle="subTitlePerPeriod"
            :topData="topAuthors"
            valueKey="total_books"
          >
            <template #valuesTop="{ item }">
              <span class="text-sm font-semibold text-app-text">{{
                item?.name
              }}</span>
              <span class="text-xs text-app-text-muted">
                {{ item?.total_books }}
                {{ Number(item?.total_books) > 1 ? "libros" : "libro" }} .
                {{ item?.total_pages }}
                {{ Number(item?.total_pages) === 1 ? "página" : "páginas" }}
              </span>
            </template>
          </TopComponent>
          <TopComponent
            title="Géneros más leídos"
            :subTitle="subTitlePerPeriod"
            :topData="topGenres"
            valueKey="total_books"
          >
            <template #valuesTop="{ item }">
              <span class="text-sm font-semibold capitalize text-app-text">{{
                item?.name
              }}</span>
              <span class="text-xs text-app-text-muted">
                {{ item?.total_books }}
                {{ Number(item?.total_books) > 1 ? "libros" : "libro" }} .
                {{ Number(item?.total_pages) }}
              </span>
            </template>
          </TopComponent>
        </div>
      </div>
    </div>
  </div>
</template>
