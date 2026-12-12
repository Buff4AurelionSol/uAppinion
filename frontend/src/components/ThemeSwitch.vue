<script setup>
import { Moon } from "@lucide/vue";
import { Sun } from "@lucide/vue";
import { useTheme } from "../const/useTheme";

const themeRef = useTheme();
</script>

<template>
  <button
    @click="themeRef.toggleTheme"
    class="group flex h-10 w-10 items-center justify-center rounded-full border border-app-border bg-app-surface-muted text-app-text-muted transition-colors hover:text-app-text"
    :title="themeRef.theme.value === 'light' ? 'Activar modo oscuro' : 'Activar modo claro'"
    aria-label="Cambiar tema"
  >
    <Moon :size="18" v-if="themeRef.theme.value === 'light'" />
    <Sun :size="18" v-else />
  </button>
</template>
