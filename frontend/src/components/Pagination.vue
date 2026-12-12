<template>
  <div class="flex justify-center gap-2">
    <button
      @click="$emit('prev')"
      :disabled="currentPage === 1"
      class="btn-secondary min-w-10 px-3 disabled:opacity-50"
    >
      «
    </button>

    <button
      v-if="visiblePages[0] > 1"
      @click="$emit('setPage', 1)"
      class="inline-flex h-10 min-w-10 items-center justify-center rounded-md border border-app-border bg-app-surface px-2 text-sm font-medium text-app-text transition-colors hover:bg-app-surface-muted"
    >
      1
    </button>

    <span
      v-if="visiblePages[0] > 2"
      class="inline-flex h-10 min-w-10 items-center justify-center rounded-md px-2 text-sm text-app-text-subtle select-none"
    >
      ...
    </span>

    <button
      v-for="p in visiblePages"
      :key="p"
      @click="$emit('setPage', p)"
      class="inline-flex h-10 min-w-10 items-center justify-center rounded-md border px-2 text-sm font-medium transition-colors"
      :class="
        p === currentPage
          ? 'border-sky-600 bg-sky-600 text-white'
          : 'border-app-border bg-app-surface text-app-text hover:bg-app-surface-muted'
      "
    >
      {{ p }}
    </button>

    <span
      v-if="visiblePages[visiblePages.length - 1] < totalPages - 1"
      class="inline-flex h-10 min-w-10 items-center justify-center rounded-md px-2 text-sm text-app-text-subtle select-none"
    >
      ...
    </span>

    <button
      v-if="visiblePages[visiblePages.length - 1] < totalPages"
      @click="$emit('setPage', totalPages)"
      class="inline-flex h-10 min-w-10 items-center justify-center rounded-md border border-app-border bg-app-surface px-2 text-sm font-medium text-app-text transition-colors hover:bg-app-surface-muted"
    >
      {{ totalPages }}
    </button>

    <button
      @click="$emit('next')"
      :disabled="currentPage === totalPages"
      class="btn-secondary min-w-10 px-3 disabled:opacity-50"
    >
      »
    </button>
  </div>
</template>

<script setup>
const props = defineProps({
  currentPage: Number,
  totalPages: Number,
  visiblePages: Array,
});

const emit = defineEmits(["prev", "next", "setPage"]);
</script>
