<script setup>
import Header from "../components/Header.vue";
import AppSidebar from "../components/AppSidebar.vue";
import { useAuth } from "../stores/auth.js";

const authStore = useAuth();
</script>

<template>
  <div class="app-shell flex min-h-screen flex-col bg-app-bg text-app-text">
    <Header v-if="authStore.isAuthenticated" />

    <div class="flex min-h-0 flex-1">
      <aside
        v-if="authStore.isAuthenticated"
        class="sticky top-16 hidden h-[calc(100vh-4rem)] w-64 shrink-0 border-r border-app-border bg-app-surface lg:block"
        aria-label="Barra lateral"
      >
        <AppSidebar />
      </aside>

      <main class="flex min-w-0 flex-1 flex-col">
        <RouterView />
      </main>
    </div>
  </div>
</template>
