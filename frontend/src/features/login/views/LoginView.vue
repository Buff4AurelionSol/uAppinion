<script setup>
import { computed, ref } from "vue";
import { INITIAL_LOGIN_DATA } from "../consts/const";
import { useAuth } from "../../../stores/auth";
import { useRoute, useRouter } from "vue-router";

const loginData = ref({ ...INITIAL_LOGIN_DATA });
const isLoadingLogin = ref(false);
const errorMessage = ref("");
const authStore = useAuth();
const router = useRouter();
const route = useRoute();

const sessionNotice = computed(() =>
  route.query.reason === "session-expired"
    ? authStore.sessionExpiredMessage ||
      "Tu sesión expiró. Vuelve a iniciar sesión."
    : "",
);

const handleLoginSubmit = async () => {
  errorMessage.value = "";
  try {
    isLoadingLogin.value = true;
    await authStore.sendLoginData(loginData.value);
    loginData.value = { ...INITIAL_LOGIN_DATA };
    router.push({ name: "Books Catalog" });
  } catch (e) {
    errorMessage.value = "No se pudo iniciar sesion. Revisa tus credenciales.";
  } finally {
    isLoadingLogin.value = false;
  }
};
</script>

<template>
  <div class="flex min-h-screen flex-1 items-center justify-center bg-app-bg p-4 text-app-text">
    <section
      class="surface-card flex w-full max-w-md flex-col items-center gap-5 p-8"
    >
      <header class="flex w-full flex-col items-start">
        <p class="text-sm font-semibold text-app-primary">uAppinnion</p>
        <h2 class="mt-2 text-2xl font-bold tracking-tight text-app-text">
          Bienvenido de nuevo
        </h2>
        <p class="mt-1 text-sm text-app-text-muted">
          Inicia sesion para acceder a tu biblioteca y continuar con tus resenas.
        </p>
      </header>

      <p
        v-if="sessionNotice"
        class="w-full rounded-md border border-amber-200 bg-amber-50 px-3 py-2 text-sm text-amber-800 dark:border-amber-900 dark:bg-amber-950/40 dark:text-amber-300"
        role="status"
      >
        {{ sessionNotice }}
      </p>

      <form @submit.prevent="handleLoginSubmit" class="flex w-full flex-col gap-4">
        <label class="flex flex-col gap-1.5">
          <span class="text-sm font-medium text-app-text-muted">Correo electronico</span>
          <input
            type="email"
            required
            autocomplete="email"
            class="input-base"
            v-model="loginData.email"
            placeholder="tu@correo.com"
          />
        </label>

        <label class="flex flex-col gap-1.5">
          <span class="text-sm font-medium text-app-text-muted">Contrasena</span>
          <input
            type="password"
            required
            autocomplete="current-password"
            class="input-base"
            v-model="loginData.password"
            placeholder="Tu contrasena"
          />
        </label>

        <p
          v-if="errorMessage"
          class="rounded-md border border-red-200 bg-red-50 px-3 py-2 text-sm text-red-700 dark:border-red-900 dark:bg-red-950/40 dark:text-red-300"
        >
          {{ errorMessage }}
        </p>

        <button type="submit" class="btn-primary w-full" :disabled="isLoadingLogin">
          <span>{{ isLoadingLogin ? "Iniciando..." : "Iniciar sesion" }}</span>
        </button>
      </form>

      <p class="text-sm text-app-text-subtle">
        ¿No tienes una cuenta?
        <RouterLink
          :to="{ name: 'Register' }"
          class="font-medium text-app-primary hover:underline"
        >
          Regístrate aquí
        </RouterLink>
      </p>
    </section>
  </div>
</template>
