<script setup>
import { Trash } from "@lucide/vue";
import { apiBooks } from "../services/apiBook";

defineProps({
  book: { type: Object, required: true },
  showRemove: { type: Boolean, default: false },
});

defineEmits(["remove"]);
</script>

<template>
  <article
    class="group/card relative flex cursor-grab gap-3 rounded-xl border border-gray-300 bg-white p-3 active:cursor-grabbing dark:border-gray-700 dark:bg-gray-900"
  >
    <div
      class="flex h-24 w-16 shrink-0 items-center justify-center overflow-hidden rounded-md bg-gray-200 text-sm text-gray-500 dark:bg-gray-800 dark:text-gray-400"
    >
      <img
        v-if="book.cover_i"
        :src="apiBooks.getImageUrl(book.cover_i, 'M')"
        :alt="book.title"
        loading="lazy"
        class="h-full w-full rounded-md object-cover"
      />
      <span v-else class="px-1 text-center"> Sin portada </span>
    </div>
    <div class="min-w-0 flex-1 pr-6" :title="book.title">
      <p
        class="line-clamp-2 text-sm font-semibold text-gray-800 dark:text-gray-100"
      >
        {{ book.title }}
      </p>
      <p class="mt-1 truncate text-xs text-gray-600 dark:text-gray-400">
        {{
          book.authors?.length
            ? book.authors.join(", ")
            : "Autor desconocido"
        }}
      </p>
      <p class="mt-1 text-xs text-gray-500">
        {{ book.first_publish_year || "Año desconocido" }}
      </p>
    </div>
    <button
      v-if="showRemove"
      type="button"
      class="no-drag absolute top-2 right-2 flex h-6 w-6 cursor-pointer items-center justify-center rounded-full text-gray-500 hover:bg-red-50 hover:text-red-600 dark:text-gray-400 dark:hover:bg-red-950/50 dark:hover:text-red-400"
      title="Quitar libro"
      @click.stop="$emit('remove')"
    >
      <Trash :size="16" />
    </button>
  </article>
</template>
