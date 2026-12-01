<script setup>
const props = defineProps({
  tierList: {
    type: Object,
    required: true,
  },
});

const MEDIA_TYPE_LABELS = {
  books: "Libros",
  movies: "Películas",
  animes: "Animes",
  series: "Series",
};

const formatDate = (value) => {
  if (!value) return "Sin fecha";

  return new Intl.DateTimeFormat("es", {
    day: "2-digit",
    month: "short",
    year: "numeric",
  }).format(new Date(value));
};
</script>

<template>
  <article
    class="flex flex-col justify-between gap-4 rounded-lg border border-gray-200 bg-white p-4 shadow-sm transition-colors hover:border-sky-400 dark:border-gray-800 dark:bg-gray-800 dark:hover:border-sky-600"
  >
    <div>
      <div class="flex items-start justify-between gap-3">
        <h3
          class="line-clamp-2 font-semibold leading-tight text-gray-800 dark:text-gray-100"
        >
          {{ props.tierList.title }}
        </h3>
        <span
          class="shrink-0 rounded-md px-2 py-1 text-xs font-medium"
          :class="
            props.tierList.is_public
              ? 'bg-emerald-100 text-emerald-800 dark:bg-emerald-500/20 dark:text-emerald-300'
              : 'bg-gray-200 text-gray-700 dark:bg-gray-700 dark:text-gray-300'
          "
        >
          {{ props.tierList.is_public ? "Pública" : "Privada" }}
        </span>
      </div>

      <p class="mt-2 line-clamp-3 text-sm text-gray-500 dark:text-gray-400">
        {{ props.tierList.description || "Sin descripción." }}
      </p>
    </div>

    <div
      class="flex items-center justify-between gap-3 text-xs text-gray-500 dark:text-gray-400"
    >
      <span class="rounded-md bg-sky-100 px-2 py-1 text-sky-700 dark:bg-sky-500/20 dark:text-sky-300">
        {{
          MEDIA_TYPE_LABELS[props.tierList.media_type] ||
          props.tierList.media_type
        }}
      </span>
      <span>{{ formatDate(props.tierList.created_at) }}</span>
    </div>
  </article>
</template>
