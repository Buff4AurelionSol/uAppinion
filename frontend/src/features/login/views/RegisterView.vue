<script setup>
import { reactive, ref } from "vue";
import { useRouter } from "vue-router";
import { useAuth } from "../../../stores/auth";
import { INITIAL_REGISTER_DATA } from "../consts/const";

const router = useRouter();
const authStore = useAuth();

const registerData = reactive({ ...INITIAL_REGISTER_DATA });
const isSubmitting = ref(false);
const errorMessage = ref("");

const resetForm = () => {
  Object.assign(registerData, INITIAL_REGISTER_DATA);
};

const buildValidationError = () => {
  if (!registerData.name.trim()) return "El nombre es obligatorio.";
  if (!registerData.lastname.trim()) return "El apellido es obligatorio.";
  if (!registerData.email.trim()) return "El correo electrónico es obligatorio.";
  if (registerData.password.length < 8) {
    return "La contraseña debe tener al menos 8 caracteres.";
  }
  if (registerData.password !== registerData.confirmPassword) {
    return "Las contraseñas no coinciden.";
  }
  return "";
};

const handleRegisterSubmit = async () => {
  errorMessage.value = "";

  const validationError = buildValidationError();
  if (validationError) {
    errorMessage.value = validationError;
    return;
  }

  // Capturamos credenciales antes de cualquier reset: tras registrar,
  // iniciamos sesión automáticamente para no pedir los datos otra vez.
  const credentials = {
    email: registerData.email.trim(),
    password: registerData.password,
  };

  let isRegistered = false;

  try {
    isSubmitting.value = true;
    await authStore.registerUser(registerData);
    isRegistered = true;
    await authStore.sendLoginData(credentials);
    resetForm();
    await router.push({ name: "Books Catalog" });
  } catch (error) {
    if (isRegistered) {
      errorMessage.value =
        "La cuenta se creó, pero no se pudo iniciar sesión automáticamente. Intenta iniciar sesión.";
      return;
    }
    errorMessage.value =
      error instanceof Error ? error.message : "No se pudo completar el registro.";
  } finally {
    isSubmitting.value = false;
  }
};

const goToLogin = () => {
  router.push({ name: "Login" });
};
</script>

<template>
  <div
    class="flex min-h-screen flex-1 items-center justify-center bg-app-bg p-4 text-app-text"
  >
    <section class="surface-card flex w-full max-w-lg flex-col gap-5 p-8">
      <header class="flex w-full flex-col items-start">
        <p class="text-sm font-semibold text-app-primary">uAppinnion</p>
        <h2 class="mt-2 text-2xl font-bold tracking-tight text-app-text">
          Crea tu cuenta
        </h2>
        <p class="mt-1 text-sm text-app-text-muted">
          Regístrate para guardar tu biblioteca, reseñas y tier lists.
        </p>
      </header>

      <form class="flex w-full flex-col gap-4" @submit.prevent="handleRegisterSubmit">
        <div class="grid grid-cols-1 gap-4 sm:grid-cols-2">
          <label class="flex flex-col gap-1.5">
            <span class="text-sm font-medium text-app-text-muted">Nombre</span>
            <input
              v-model="registerData.name"
              type="text"
              required
              autocomplete="given-name"
              maxlength="120"
              class="input-base"
              placeholder="Tu nombre"
            />
          </label>

          <label class="flex flex-col gap-1.5">
            <span class="text-sm font-medium text-app-text-muted">Apellido</span>
            <input
              v-model="registerData.lastname"
              type="text"
              required
              autocomplete="family-name"
              maxlength="120"
              class="input-base"
              placeholder="Tu apellido"
            />
          </label>
        </div>

        <label class="flex flex-col gap-1.5">
          <span class="text-sm font-medium text-app-text-muted">Correo electrónico</span>
          <input
            v-model="registerData.email"
            type="email"
            required
            autocomplete="email"
            class="input-base"
            placeholder="tu@correo.com"
          />
        </label>

        <label class="flex flex-col gap-1.5">
          <span class="text-sm font-medium text-app-text-muted">Contraseña</span>
          <input
            v-model="registerData.password"
            type="password"
            required
            minlength="8"
            autocomplete="new-password"
            class="input-base"
            placeholder="Mínimo 8 caracteres"
          />
        </label>

        <label class="flex flex-col gap-1.5">
          <span class="text-sm font-medium text-app-text-muted"
            >Confirmar contraseña</span
          >
          <input
            v-model="registerData.confirmPassword"
            type="password"
            required
            minlength="8"
            autocomplete="new-password"
            class="input-base"
            placeholder="Repite tu contraseña"
          />
        </label>

        <p
          v-if="errorMessage"
          class="rounded-md border border-red-200 bg-red-50 px-3 py-2 text-sm text-red-700 dark:border-red-900 dark:bg-red-950/40 dark:text-red-300"
        >
          {{ errorMessage }}
        </p>

        <button type="submit" class="btn-primary w-full" :disabled="isSubmitting">
          <span>{{ isSubmitting ? "Creando cuenta..." : "Crear cuenta" }}</span>
        </button>
      </form>

      <p class="text-sm text-app-text-subtle">
        ¿Ya tienes una cuenta?
        <button
          type="button"
          class="font-medium text-app-primary hover:underline"
          @click="goToLogin"
        >
          Inicia sesión
        </button>
      </p>
    </section>
  </div>
</template>
