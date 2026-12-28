import { defineStore } from "pinia";
import { computed, ref } from "vue";
import { api, refreshAccessToken } from "../api/axios";

export const useAuth = defineStore("auth", () => {
  const authData = ref(null);
  const currentUser = ref(null);
  const isRestoring = ref(false);
  const isReady = ref(false);

  const isAuthenticated = computed(() => !!authData.value);

  const userDisplayName = computed(() => {
    const user = currentUser.value;
    if (!user) return "";
    const fullName = [user.name, user.lastname].filter(Boolean).join(" ").trim();
    return fullName || user.email || "";
  });

  const userInitials = computed(() => {
    const user = currentUser.value;
    if (!user) return "?";
    const initials = [user.name, user.lastname]
      .filter((value) => typeof value === "string" && value.trim())
      .map((value) => value.trim()[0].toUpperCase());
    return initials.slice(0, 2).join("") || user.email?.[0]?.toUpperCase() || "?";
  });

  let restorePromise = null;

  // El guard de rutas espera a esto antes de decidir si hay sesión o no.
  const restoreSession = () => {
    if (isReady.value) return Promise.resolve();
    if (restorePromise) return restorePromise;

    isRestoring.value = true;
    restorePromise = refreshAccessToken()
      .then(() => fetchCurrentUser().catch(() => {
        // Si /me falla, mantenemos la sesión de tokens pero sin datos de perfil.
      }))
      .catch(() => {
        authData.value = null;
        currentUser.value = null;
      })
      .finally(() => {
        isRestoring.value = false;
        isReady.value = true;
        restorePromise = null;
      });

    return restorePromise;
  };

  const buildLoginData = (loginData) => {
    if (!loginData) return null;
    return { email: loginData.email, password: loginData.password };
  };

  const buildRegisterPayload = (registerData) => ({
    id: crypto.randomUUID(),
    name: registerData.name.trim(),
    lastname: registerData.lastname.trim(),
    email: registerData.email.trim(),
    password: registerData.password,
  });

  const fetchCurrentUser = async () => {
    const { data } = await api.get("/auth/me");
    currentUser.value = data;
    return data;
  };

  const sendLoginData = async (loginData) => {
    const dataLoginToSend = buildLoginData(loginData);
    try {
      const { data } = await api.post("/auth/login", dataLoginToSend);
      authData.value = data;
    } catch (e) {
      console.error("Error al logearse: ", e);
      const errorMessage =
        e.response?.data?.detail || "Credenciales inválidas";
      throw new Error(errorMessage);
    }

    // El perfil enriquece el header; no debe tumbar un login ya exitoso.
    try {
      await fetchCurrentUser();
    } catch (e) {
      console.warn("No se pudo cargar el perfil del usuario:", e);
    }
  };

  const registerUser = async (registerData) => {
    const payload = buildRegisterPayload(registerData);
    try {
      const { data } = await api.post("/user/register", payload);
      return data;
    } catch (e) {
      console.error("Error al registrar usuario: ", e);
      const errorMessage =
        e.response?.data?.detail || "No se pudo completar el registro.";
      throw new Error(errorMessage);
    }
  };

  const logout = async () => {
    try {
      await api.post("/auth/logout");
    } catch (e) {
      console.error("Error al cerrar sesión: ", e);
    } finally {
      authData.value = null;
      currentUser.value = null;
    }
  };

  return {
    authData,
    currentUser,
    userDisplayName,
    userInitials,
    isAuthenticated,
    isRestoring,
    isReady,
    restoreSession,
    fetchCurrentUser,
    sendLoginData,
    registerUser,
    logout,
  };
});
