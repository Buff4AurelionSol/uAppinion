<script setup>
import { BookOpen } from "@lucide/vue";
import { Clapperboard } from "@lucide/vue";
import { Tv } from "@lucide/vue";
import { Menu } from "@lucide/vue";
import AppSidebar from "./AppSidebar.vue";

import { useRoute } from "vue-router";
import { computed, onBeforeUnmount, onMounted, ref, watch } from "vue";
import { useAuth } from "../stores/auth.js";

const route = useRoute();
const authStore = useAuth();

const isMenuOpen = ref(false);

const currentMedia = computed(() => route.path.split("/")[1] || "books");
const currentView = computed(() => route.path.split("/")[2] || "catalog");

const isMediaActive = (media) => currentMedia.value === media;

const mediaItems = [
  { media: "books", label: "Libros", icon: BookOpen },
  { media: "movies", label: "Películas", icon: Clapperboard },
  { media: "animes", label: "Animes", icon: Tv },
];

const closeMenu = () => {
  isMenuOpen.value = false;
};

const toggleMenu = () => {
  isMenuOpen.value = !isMenuOpen.value;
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

const desktopQuery = window.matchMedia("(min-width: 1024px)");
const handleDesktopChange = (event) => {
  if (event.matches) closeMenu();
};

onMounted(() => {
  window.addEventListener("keydown", handleGlobalKeydown);
  desktopQuery.addEventListener("change", handleDesktopChange);
});

onBeforeUnmount(() => {
  window.removeEventListener("keydown", handleGlobalKeydown);
  desktopQuery.removeEventListener("change", handleDesktopChange);
});
</script>

<template>
  <header
    class="sticky top-0 z-30 flex h-16 w-full shrink-0 items-center justify-between gap-1.5 border-b border-app-border bg-app-surface px-2 sm:gap-3 sm:px-6"
  >
    <div class="flex items-center gap-2 sm:gap-3">
      <button
        type="button"
        class="inline-flex h-9 w-9 items-center justify-center rounded-lg border border-app-border bg-app-surface-muted text-app-text-muted transition-colors hover:text-app-text sm:h-10 sm:w-10 lg:hidden"
        :aria-expanded="isMenuOpen"
        aria-controls="app-navigation-menu"
        aria-label="Abrir menú de navegación"
        title="Menú"
        @click="toggleMenu"
      >
        <Menu :size="20" stroke-width="2" />
      </button>

      <div class="flex items-center gap-2">
        <span
          class="hidden h-9 w-9 items-center justify-center rounded-lg bg-app-primary text-white shadow-sm sm:flex"
          aria-hidden="true"
        >
          <BookOpen :size="19" stroke-width="2.2" />
        </span>
        <h2
          class="text-base font-bold tracking-tight text-app-text sm:text-2xl"
        >
          uAppinnion
        </h2>
      </div>
    </div>

    <nav class="flex flex-1 items-center justify-center" aria-label="Medios">
      <ul
        class="flex items-center gap-1 rounded-lg border border-app-border bg-app-surface-muted p-1"
      >
        <li v-for="item in mediaItems" :key="item.media" class="flex items-center">
          <RouterLink
            class="flex items-center gap-2 rounded-md px-1.5 py-1.5 text-sm font-medium transition-colors sm:px-2.5"
            :class="
              isMediaActive(item.media)
                ? 'bg-app-surface text-app-text shadow-sm'
                : 'text-app-text-subtle hover:text-app-text'
            "
            :to="`/${item.media}/${currentView}`"
          >
            <component :is="item.icon" :size="18" stroke-width="2" />
            <span class="hidden sm:inline">{{ item.label }}</span>
          </RouterLink>
        </li>
      </ul>
    </nav>

    <button
      type="button"
      class="inline-flex h-9 w-9 items-center justify-center rounded-full border border-app-border bg-app-surface-muted text-xs font-semibold text-app-text sm:h-10 sm:w-10 lg:hidden"
      :title="authStore.userDisplayName || authStore.currentUser?.email || 'Usuario'"
      aria-label="Usuario actual"
      @click="toggleMenu"
    >
      {{ authStore.userInitials }}
    </button>
  </header>

  <Teleport to="body">
    <div
      v-if="isMenuOpen"
      class="fixed inset-0 z-40 bg-black/30 lg:hidden"
      aria-hidden="true"
      @click="closeMenu"
    />

    <aside
      v-if="isMenuOpen"
      id="app-navigation-menu"
      class="fixed top-0 left-0 z-50 flex h-full w-[min(20rem,calc(100vw-1.5rem))] border-r border-app-border bg-app-surface shadow-xl lg:hidden"
      role="dialog"
      aria-modal="true"
      aria-label="Menú principal"
    >
      <AppSidebar in-drawer @close="closeMenu" />
    </aside>
  </Teleport>
</template>
