<script setup>
import { ChartLine } from "@lucide/vue";
import { Library } from "@lucide/vue";
import { Search } from "@lucide/vue";
import { LayoutList } from "@lucide/vue";
import { LogOut } from "@lucide/vue";
import { Moon } from "@lucide/vue";
import { Sun } from "@lucide/vue";
import { X } from "@lucide/vue";

import { useRoute, useRouter } from "vue-router";
import { computed } from "vue";
import { useQueryClient } from "@tanstack/vue-query";
import { useAuth } from "../stores/auth.js";
import { useTheme } from "../const/useTheme";

const props = defineProps({
  inDrawer: { type: Boolean, default: false },
});

const emit = defineEmits(["close"]);

const route = useRoute();
const router = useRouter();
const queryClient = useQueryClient();
const authStore = useAuth();
const themeRef = useTheme();

const currentMedia = computed(() => route.path.split("/")[1] || "books");
const currentView = computed(() => route.path.split("/")[2] || "catalog");

const isViewActive = (view) => currentView.value === view;

const mediaLabel = computed(() => {
  const labels = { books: "Libros", movies: "Películas", animes: "Animes" };
  return labels[currentMedia.value] || "contenido";
});

const navigationItems = computed(() => [
  {
    view: "catalog",
    label: "Explorar catálogo",
    description: `Descubre ${mediaLabel.value.toLowerCase()} para agregar`,
    icon: Search,
    to: `/${currentMedia.value}/catalog`,
  },
  {
    view: "library",
    label: "Mi biblioteca",
    description: "Lo que ya guardaste y calificaste",
    icon: Library,
    to: `/${currentMedia.value}/library`,
  },
  {
    view: "metrics",
    label: "Métricas",
    description: "Estadísticas de tu actividad",
    icon: ChartLine,
    to: `/${currentMedia.value}/metrics`,
  },
  {
    view: "tierlist",
    label: "Tier lists",
    description: "Organiza y clasifica por niveles",
    icon: LayoutList,
    to: `/${currentMedia.value}/tierlist`,
  },
]);

const close = () => emit("close");

const handleLogout = async () => {
  close();
  await authStore.logout();
  queryClient.clear();
  router.push({ name: "Login" });
};
</script>

<template>
  <div class="flex h-full w-full flex-col bg-app-surface">
    <div
      v-if="inDrawer"
      class="flex h-16 shrink-0 items-center justify-between border-b border-app-border px-4"
    >
      <div>
        <p class="text-sm font-semibold text-app-text">Menú</p>
        <p class="text-xs text-app-text-subtle">Navegación y preferencias</p>
      </div>
      <button
        type="button"
        class="inline-flex h-9 w-9 items-center justify-center rounded-lg text-app-text-muted transition-colors hover:bg-app-surface-muted hover:text-app-text"
        aria-label="Cerrar menú"
        @click="close"
      >
        <X :size="18" />
      </button>
    </div>

    <nav class="flex-1 overflow-y-auto px-3 py-4" aria-label="Navegación principal">
      <p
        class="px-2 pb-2 text-xs font-semibold tracking-wide text-app-text-subtle uppercase"
      >
        {{ mediaLabel }}
      </p>
      <ul class="flex flex-col gap-1">
        <li v-for="item in navigationItems" :key="item.view">
          <RouterLink
            :to="item.to"
            class="flex items-start gap-3 rounded-lg px-3 py-2.5 transition-colors"
            :class="
              isViewActive(item.view)
                ? 'bg-app-primary-soft text-app-primary dark:bg-sky-950/40'
                : 'text-app-text-muted hover:bg-app-surface-muted hover:text-app-text'
            "
            @click="close"
          >
            <component
              :is="item.icon"
              :size="20"
              stroke-width="2"
              class="mt-0.5 shrink-0"
            />
            <span class="min-w-0">
              <span class="block text-sm font-medium">{{ item.label }}</span>
              <span class="block text-xs opacity-80">{{ item.description }}</span>
            </span>
          </RouterLink>
        </li>
      </ul>
    </nav>

    <div class="border-t border-app-border px-3 py-3">
      <div class="mb-2 flex items-center gap-3 rounded-lg bg-app-surface-muted/60 px-3 py-2.5">
        <div
          class="flex h-10 w-10 shrink-0 items-center justify-center rounded-full bg-sky-600 text-sm font-semibold text-white"
          aria-hidden="true"
        >
          {{ authStore.userInitials }}
        </div>
        <div class="min-w-0">
          <p class="truncate text-sm font-semibold text-app-text">
            {{ authStore.userDisplayName || "Usuario" }}
          </p>
          <p class="truncate text-xs text-app-text-subtle">
            {{ authStore.currentUser?.email || "Sesión activa" }}
          </p>
        </div>
      </div>

      <button
        type="button"
        class="flex w-full items-center gap-3 rounded-lg px-3 py-2.5 text-left text-app-text-muted transition-colors hover:bg-app-surface-muted hover:text-app-text"
        @click="themeRef.toggleTheme"
      >
        <Sun
          v-if="themeRef.theme.value === 'dark'"
          :size="20"
          stroke-width="2"
          class="shrink-0"
        />
        <Moon v-else :size="20" stroke-width="2" class="shrink-0" />
        <span class="min-w-0">
          <span class="block text-sm font-medium">
            {{ themeRef.theme.value === "dark" ? "Modo claro" : "Modo oscuro" }}
          </span>
          <span class="block text-xs opacity-80">
            {{
              themeRef.theme.value === "dark"
                ? "Cambiar a apariencia clara"
                : "Cambiar a apariencia oscura"
            }}
          </span>
        </span>
      </button>

      <button
        type="button"
        class="mt-1 flex w-full items-center gap-3 rounded-lg px-3 py-2.5 text-left text-red-600 transition-colors hover:bg-red-50 dark:text-red-400 dark:hover:bg-red-950/30"
        @click="handleLogout"
      >
        <LogOut :size="20" stroke-width="2" class="shrink-0" />
        <span class="min-w-0">
          <span class="block text-sm font-medium">Cerrar sesión</span>
          <span class="block text-xs opacity-80">Salir de tu cuenta</span>
        </span>
      </button>
    </div>
  </div>
</template>
