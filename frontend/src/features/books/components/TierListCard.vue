<script setup>
const props = defineProps({
  tierList: {
    type: Object,
    required: true,
  },
});

import { computed } from "vue";
import { Globe, Lock } from "@lucide/vue";

const formattedDate = computed(() => {
  if (!props.tierList.created_at) return "";

  return new Intl.DateTimeFormat("es-MX", {
    day: "2-digit",
    month: "short",
    year: "numeric",
  }).format(new Date(props.tierList.created_at));
});
</script>

<template>
  <article
    class="surface-card flex h-full flex-col justify-between gap-4 p-4 transition-colors hover:border-sky-400 dark:hover:border-sky-500"
  >
    <div>
      <div class="flex items-start justify-between gap-3">
        <h3
          class="line-clamp-2 font-semibold leading-tight text-app-text"
          :title="tierList.title"
        >
          {{ tierList.title }}
        </h3>
        <span
          class="inline-flex shrink-0 items-center gap-1 rounded-full px-2 py-1 text-xs font-medium"
          :class="
            tierList.is_public
              ? 'bg-emerald-100 text-emerald-800 dark:bg-emerald-500/20 dark:text-emerald-300'
              : 'bg-app-surface-muted text-app-text-muted'
          "
        >
          <Globe v-if="tierList.is_public" :size="14" />
          <Lock v-else :size="14" />
          {{ tierList.is_public ? "Publica" : "Privada" }}
        </span>
      </div>

      <p class="mt-2 line-clamp-3 text-sm text-app-text-muted">
        {{ tierList.description || "Sin descripcion." }}
      </p>
    </div>

    <div class="flex items-center justify-end gap-3 text-xs text-app-text-subtle">
      <span>{{ formattedDate }}</span>
    </div>
  </article>
</template>
