<script setup>
import { BookOpen } from "@lucide/vue";
import { Clapperboard } from "@lucide/vue";
import { Tv } from "@lucide/vue";
import ThemeSwitch from "./ThemeSwitch.vue";
import { ChartLine } from "@lucide/vue";
import { Library } from "@lucide/vue";
import { Search } from "@lucide/vue";
import { LayoutList } from "@lucide/vue";
import { LogOut } from "@lucide/vue";

import { useRoute, useRouter } from "vue-router";
import { computed } from "vue";
import { useQueryClient } from "@tanstack/vue-query";
import { useAuth } from "../stores/auth.js";

const route = useRoute();
const router = useRouter();
const queryClient = useQueryClient();
const authStore = useAuth();

const currentMedia = computed(() => route.path.split("/")[1] || "books");
const currentView = computed(() => route.path.split("/")[2] || "catalog");

const isMediaActive = (media) => currentMedia.value === media;
const isViewActive = (view) => currentView.value === view;

const handleLogout = async () => {
  await authStore.logout();
  queryClient.clear();
  router.push({ name: "Login" });
};
</script>

<template>
  <header
    class="flex h-16 w-full items-center justify-between gap-2 border-b border-app-border bg-app-surface/95 px-6 backdrop-blur"
  >
    <div class="flex items-center">
      <h2 class="text-2xl font-semibold tracking-tight text-app-text">
        uAppinnion
      </h2>
    </div>

    <nav class="flex flex-1 items-center justify-end gap-4">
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
            Libros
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
            Peliculas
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
            Animes
          </router-link>
        </li>
      </ul>

      <ul
        class="flex items-center gap-1 rounded-lg border border-app-border bg-app-surface-muted p-1"
      >
        <li>
          <router-link
            :to="`/${currentMedia}/catalog`"
            class="block rounded-md p-1.5 transition-colors"
            :class="
              isViewActive('catalog')
                ? 'bg-app-surface text-app-text shadow-sm'
                : 'text-app-text-subtle hover:text-app-text'
            "
            title="Explorar"
          >
            <Search :size="20" stroke-width="2" />
          </router-link>
        </li>
        <li>
          <router-link
            :to="`/${currentMedia}/library`"
            class="block rounded-md p-1.5 transition-colors"
            :class="
              isViewActive('library')
                ? 'bg-app-surface text-app-text shadow-sm'
                : 'text-app-text-subtle hover:text-app-text'
            "
            title="Biblioteca"
          >
            <Library :size="20" stroke-width="2" />
          </router-link>
        </li>
        <li>
          <router-link
            :to="`/${currentMedia}/metrics`"
            class="block rounded-md p-1.5 transition-colors"
            :class="
              isViewActive('metrics')
                ? 'bg-app-surface text-app-text shadow-sm'
                : 'text-app-text-subtle hover:text-app-text'
            "
            title="Metricas"
          >
            <ChartLine :size="20" stroke-width="2" />
          </router-link>
        </li>
        <li>
          <router-link
            :to="`/${currentMedia}/tierlist`"
            class="block rounded-md p-1.5 transition-colors"
            :class="
              isViewActive('tierlist')
                ? 'bg-app-surface text-app-text shadow-sm'
                : 'text-app-text-subtle hover:text-app-text'
            "
            title="Tier lists"
          >
            <LayoutList :size="20" stroke-width="2" />
          </router-link>
        </li>
      </ul>
    </nav>

    <div class="flex items-center gap-2">
      <button
        type="button"
        title="Cerrar sesion"
        @click="handleLogout"
        class="flex items-center gap-2 rounded-lg px-3 py-2 text-sm font-medium text-app-text-muted transition-colors hover:bg-app-surface-muted hover:text-app-text"
      >
        <LogOut :size="18" stroke-width="2" />
        <span class="hidden sm:inline">Cerrar sesion</span>
      </button>
      <ThemeSwitch />
    </div>
  </header>
</template>
