<script setup>
import { computed } from "vue";
import Modal from "../../../components/Modal.vue";
import { apiBooks } from "../services/apiBook.js";
import { statusesValues } from "../consts/booksConsts.js";

const props = defineProps({
  review: {
    type: Object,
    default: () => ({}),
  },
});

const isOpenModal = defineModel();
const limitedGenres = computed(() => props.review?.book?.genres?.slice(0, 6) || []);

const myStatus = computed(() => {
  if (!props.review?.status) return null;
  return statusesValues.find((item) => item.value === props.review?.status) || null;
});
</script>

<template>
  <Modal v-model="isOpenModal">
    <div class="flex gap-4 pr-6">
      <div class="relative h-40 w-24 shrink-0 overflow-hidden rounded-lg bg-app-surface-muted">
        <img
          v-if="review?.book?.cover_i"
          :src="apiBooks.getImageUrl(review?.book?.cover_i, 'M')"
          :alt="review?.book?.title"
          class="absolute inset-0 h-full w-full rounded-md object-cover"
        />
        <div v-else class="flex h-full w-full items-center justify-center p-2 text-center text-xs text-app-text-subtle">
          Sin portada
        </div>
      </div>

      <div class="flex w-full flex-col gap-3">
        <div class="flex items-start justify-between gap-3">
          <div>
            <h3 class="text-2xl font-bold leading-tight text-app-text">
              {{ review?.book?.title }}
            </h3>
            <p class="mt-1 text-sm font-medium text-sky-600 dark:text-sky-400">
              {{ review?.book?.authors?.map((item) => item.name).join(", ") || "Autor desconocido" }}
            </p>
          </div>
          <div
            v-if="myStatus"
            class="shrink-0 rounded-md px-2 py-1 text-xs font-semibold"
            :class="myStatus?.classes"
          >
            <span>{{ myStatus?.label }}</span>
          </div>
        </div>

        <div v-if="review?.book?.genres?.length" class="flex flex-wrap gap-2">
          <span
            v-for="genre in limitedGenres"
            :key="genre.id"
            class="rounded-md bg-app-surface-muted px-2.5 py-1 text-xs text-app-text-muted"
          >
            {{ genre.name }}
          </span>
        </div>

        <div class="grid grid-cols-2 gap-2 text-center">
          <div class="rounded-lg border border-app-border bg-app-surface-2 p-2">
            <span class="text-xs font-medium text-app-text-subtle">Publicacion</span>
            <p class="text-xs font-semibold text-app-text">{{ review?.book?.first_publish_year || "Desconocida" }}</p>
          </div>
          <div class="rounded-lg border border-app-border bg-app-surface-2 p-2">
            <span class="text-xs font-medium text-app-text-subtle">Paginas</span>
            <p class="text-xs font-semibold text-app-text">{{ review?.num_pages || "-" }}</p>
          </div>
          <div class="rounded-lg border border-app-border bg-app-surface-2 p-2">
            <span class="text-xs font-medium text-app-text-subtle">Inicio de lectura</span>
            <p class="text-xs font-semibold text-app-text">{{ review?.start_date || "Desconocida" }}</p>
          </div>
          <div class="rounded-lg border border-app-border bg-app-surface-2 p-2">
            <span class="text-xs font-medium text-app-text-subtle">Fin de lectura</span>
            <p class="text-xs font-semibold text-app-text">{{ review?.finish_date || "Desconocida" }}</p>
          </div>
        </div>
      </div>
    </div>

    <div
      v-if="review?.text_review?.trim()"
      class="mt-4 rounded-r-lg border border-l-4 border-app-border border-l-sky-500 bg-sky-50/60 p-3 dark:bg-sky-950/20"
    >
      <h3 class="text-xs font-bold uppercase tracking-wide text-sky-700 dark:text-sky-400">Resena</h3>
      <p class="mt-1 whitespace-pre-line text-sm leading-relaxed text-app-text-muted">
        "{{ review?.text_review }}"
      </p>
    </div>
  </Modal>
</template>
