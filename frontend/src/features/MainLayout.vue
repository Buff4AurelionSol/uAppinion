<script setup>
import Header from "../components/Header.vue";
import { useAuth } from "../stores/auth.js";
const authStore = useAuth();
</script>
<template>
  <div class="app-shell flex min-h-screen flex-col bg-app-bg text-app-text">
    <Header v-if="authStore.isAuthenticated" />
    <main class="flex flex-1 flex-col">
      <RouterView />
    </main>
  </div>
</template>
