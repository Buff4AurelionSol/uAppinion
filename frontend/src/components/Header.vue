<script setup>
import { BookOpen } from "@lucide/vue";
import { Clapperboard } from "@lucide/vue";
import { Tv } from "@lucide/vue";
import { ChartLine } from "@lucide/vue";
import { Library } from "@lucide/vue";
import { Search } from "@lucide/vue";
import { LayoutList } from "@lucide/vue";
import { LogOut } from "@lucide/vue";
import { Menu } from "@lucide/vue";
import { X } from "@lucide/vue";
import { Moon } from "@lucide/vue";
import { Sun } from "@lucide/vue";

import { useRoute, useRouter } from "vue-router";
import { computed, onBeforeUnmount, onMounted, ref, watch } from "vue";
import { useQueryClient } from "@tanstack/vue-query";
import { useAuth } from "../stores/auth.js";
import { useTheme } from "../const/useTheme";

const route = useRoute();
const router = useRouter();
const queryClient = useQueryClient();
const authStore = useAuth();
const themeRef = useTheme();

const isMenuOpen = ref(false);

const currentMedia = computed(() => route.path.split("/")[1] || "books");
const currentView = computed(() => route.path.split("/")[2] || "catalog");

const isMediaActive = (media) => currentMedia.value === media;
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

const closeMenu = () => {
  isMenuOpen.value = false;
};

const toggleMenu = () => {
  isMenuOpen.value = !isMenuOpen.value;
};

const handleLogout = async () => {
  closeMenu();
  await authStore.logout();
  queryClient.clear();
  router.push({ name: "Login" });
};

const handleToggleTheme = () => {
  themeRef.toggleTheme();
};

watch(
  () => route.fullPath,
  () => {
    closeMenu();
  },
);

const handleGlobalKeydown = (event) => {
  if (event.key === "Escape") closeMenu();
};

onMounted(() => {
  window.addEventListener("keydown", handleGlobalKeydown);
});

onBeforeUnmount(() => {
  window.removeEventListener("keydown", handleGlobalKeydown);
});
</script>

<template>
  <header
    class="relative flex h-16 w-full items-center gap-3 border-b border-app-border bg-app-surface/95 px-4 backdrop-blur sm:px-6"
  >
    <div class="flex items-center gap-3">
      <button
        type="button"
        class="inline-flex h-10 w-10 items-center justify-center rounded-lg border border-app-border bg-app-surface-muted text-app-text-muted transition-colors hover:text-app-text"
        :aria-expanded="isMenuOpen"
        aria-controls="app-navigation-menu"
        aria-label="Abrir menú de navegación"
        title="Menú"
        @click="toggleMenu"
      >
        <Menu v-if="!isMenuOpen" :size="20" stroke-width="2" />
        <X v-else :size="20" stroke-width="2" />
      </button>

      <h2 class="text-2xl font-semibold tracking-tight text-app-text">
        uAppinnion
      </h2>
    </div>

    <nav class="flex flex-1 items-center justify-center">
      <ul
        class="flex items-center gap-1 rounded-lg border border-app-border bg-app-surface-muted p-1"
      >
        <li class="flex items-center">
          <router-link
            class="flex items-center gap-2 rounded-md px-2.5 py-1.5 text-sm font-medium transition-colors"
            :class="[
              isMediaActive('books')
                ? 'bg-app-surface text-app-text shadow-sm'
                : 'text-app-text-subtle hover:text-app-text',
            ]"
            :to="`/books/${currentView}`"
          >
            <BookOpen :size="18" stroke-width="2" />
            <span class="hidden sm:inline">Libros</span>
          </router-link>
        </li>
        <li class="flex items-center">
          <router-link
            class="flex items-center gap-2 rounded-md px-2.5 py-1.5 text-sm font-medium transition-colors"
            :class="[
              isMediaActive('movies')
                ? 'bg-app-surface text-app-text shadow-sm'
                : 'text-app-text-subtle hover:text-app-text',
            ]"
            :to="`/movies/${currentView}`"
          >
            <Clapperboard :size="18" stroke-width="2" />
            <span class="hidden sm:inline">Películas</span>
          </router-link>
        </li>
        <li class="flex items-center">
          <router-link
            class="flex items-center gap-2 rounded-md px-2.5 py-1.5 text-sm font-medium transition-colors"
            :class="[
              isMediaActive('animes')
                ? 'bg-app-surface text-app-text shadow-sm'
                : 'text-app-text-subtle hover:text-app-text',
            ]"
            :to="`/animes/${currentView}`"
          >
            <Tv :size="18" stroke-width="2" />
            <span class="hidden sm:inline">Animes</span>
          </router-link>
        </li>
      </ul>
    </nav>

    <div class="flex items-center gap-2">
      <div
        class="hidden items-center gap-2 rounded-lg border border-app-border bg-app-surface-muted px-2 py-1.5 sm:flex"
        :title="authStore.currentUser?.email || ''"
      >
        <div
          class="flex h-8 w-8 items-center justify-center rounded-full bg-sky-600 text-xs font-semibold text-white"
          aria-hidden="true"
        >
          {{ authStore.userInitials }}
        </div>
        <div class="min-w-0 max-w-36">
          <p class="truncate text-sm font-medium text-app-text">
            {{ authStore.userDisplayName || "Usuario" }}
          </p>
        </div>
      </div>

      <button
        type="button"
        class="inline-flex h-10 w-10 items-center justify-center rounded-full border border-app-border bg-app-surface-muted text-xs font-semibold text-app-text sm:hidden"
        :title="
          authStore.userDisplayName || authStore.currentUser?.email || 'Usuario'
        "
        aria-label="Usuario actual"
        @click="toggleMenu"
      >
        {{ authStore.userInitials }}
      </button>
    </div>
  </header>

  <Teleport to="body">
    <div
      v-if="isMenuOpen"
      class="fixed inset-0 z-40 bg-black/30"
      aria-hidden="true"
      @click="closeMenu"
    />

    <aside
      v-if="isMenuOpen"
      id="app-navigation-menu"
      class="fixed top-0 left-0 z-50 flex h-full w-[min(20rem,calc(100vw-1.5rem))] flex-col border-r border-app-border bg-app-surface shadow-xl"
      role="dialog"
      aria-modal="true"
      aria-label="Menú principal"
    >
      <div
        class="flex items-center justify-between border-b border-app-border px-4 py-4"
      >
        <div>
          <p class="text-sm font-semibold text-app-text">Menú</p>
          <p class="text-xs text-app-text-subtle">Navegación y preferencias</p>
        </div>
        <button
          type="button"
          class="inline-flex h-9 w-9 items-center justify-center rounded-lg text-app-text-muted transition-colors hover:bg-app-surface-muted hover:text-app-text"
          aria-label="Cerrar menú"
          @click="closeMenu"
        >
          <X :size="18" />
        </button>
      </div>

      <div class="border-b border-app-border px-4 py-4">
        <div class="flex items-center gap-3">
          <div
            class="flex h-11 w-11 shrink-0 items-center justify-center rounded-full bg-sky-600 text-sm font-semibold text-white"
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
      </div>

      <nav class="flex-1 overflow-y-auto px-3 py-4">
        <p
          class="px-2 pb-2 text-xs font-semibold tracking-wide text-app-text-subtle uppercase"
        >
          {{ mediaLabel }}
        </p>
        <ul class="flex flex-col gap-1">
          <li v-for="item in navigationItems" :key="item.view">
            <router-link
              :to="item.to"
              class="flex items-start gap-3 rounded-lg px-3 py-2.5 transition-colors"
              :class="
                isViewActive(item.view)
                  ? 'bg-app-primary-soft text-app-primary dark:bg-sky-950/40'
                  : 'text-app-text-muted hover:bg-app-surface-muted hover:text-app-text'
              "
              @click="closeMenu"
            >
              <component
                :is="item.icon"
                :size="20"
                stroke-width="2"
                class="mt-0.5 shrink-0"
              />
              <span class="min-w-0">
                <span class="block text-sm font-medium">{{ item.label }}</span>
                <span class="block text-xs opacity-80">{{
                  item.description
                }}</span>
              </span>
            </router-link>
          </li>
        </ul>
      </nav>

      <div class="border-t border-app-border px-3 py-3">
        <button
          type="button"
          class="flex w-full items-center gap-3 rounded-lg px-3 py-2.5 text-left text-app-text-muted transition-colors hover:bg-app-surface-muted hover:text-app-text"
          @click="handleToggleTheme"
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
              {{
                themeRef.theme.value === "dark" ? "Modo claro" : "Modo oscuro"
              }}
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
    </aside>
  </Teleport>
</template>
