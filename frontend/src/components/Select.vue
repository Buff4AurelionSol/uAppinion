<script setup>
const props = defineProps({
  labelSelect: {
    type: String,
    default: "",
  },
  values: {
    type: Array,
    default: () => [],
  },
});

const selectModelValue = defineModel();
</script>

<template>
  <label class="flex h-full flex-col" :class="labelSelect ? 'gap-1.5' : ''">
    <span
      v-if="labelSelect"
      class="text-xs font-medium text-app-text-muted"
      >{{ labelSelect }}</span
    >
    <select
      v-model="selectModelValue"
      class="min-h-10 h-full w-full rounded-md border border-app-border bg-app-surface px-2 py-1.5 text-sm text-app-text transition-all focus:border-sky-500 focus:outline-2 focus:outline-offset-2 focus:outline-sky-300/40"
    >
      <option
        v-for="item in values"
        :key="typeof item === 'object' ? item.value : item"
        :value="typeof item === 'object' ? item.value : item"
        class="text-sm"
      >
        {{ typeof item === "object" ? item.label : item }}
      </option>
    </select>
  </label>
</template>
