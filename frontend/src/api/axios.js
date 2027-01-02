import axios from "axios";
import { useAuth } from "../stores/auth";
import { queryClient } from "./queryClient";
import router from "../router/index.js";
import {
  broadcastAuthEvent,
  REFRESH_LOCK_KEY,
  REFRESH_LOCK_TTL_MS,
} from "./authChannel";

export const api = axios.create({
  baseURL: "http://localhost:8000",
  withCredentials: true,
});

// Solo estos endpoints no deben provocar un refresh (evita bucles de login/refresh/logout).
// /auth/me SÍ puede refrescar si el access token expiró.
const AUTH_ENDPOINTS_WITHOUT_REFRESH = [
  "/auth/login",
  "/auth/refresh",
  "/auth/logout",
];
const REFRESH_WAIT_MS = 2000;

let refreshPromise = null;

const isAuthEndpoint = (url = "") =>
  AUTH_ENDPOINTS_WITHOUT_REFRESH.some((endpoint) => url.startsWith(endpoint));

const isMissingRefreshCookie = (error) => {
  const detail = error?.response?.data?.detail;
  return typeof detail === "string" && detail.includes("No se encontró el token");
};

// Candado breve en localStorage para que dos pestañas del mismo navegador no
// envíen /auth/refresh a la vez con la misma cookie (eso activa la detección
// de reutilización del backend y revoca todas las sesiones del usuario).
const acquireRefreshLock = () => {
  const now = Date.now();
  try {
    const lockAt = Number(localStorage.getItem(REFRESH_LOCK_KEY));
    if (lockAt && now - lockAt < REFRESH_LOCK_TTL_MS) return false;
    localStorage.setItem(REFRESH_LOCK_KEY, String(now));
    return true;
  } catch {
    return true;
  }
};

const releaseRefreshLock = () => {
  try {
    localStorage.removeItem(REFRESH_LOCK_KEY);
  } catch {
    // Sin localStorage no hay candado que liberar.
  }
};

const waitForOtherTabRefresh = async () => {
  const startedAt = Date.now();
  while (Date.now() - startedAt < REFRESH_WAIT_MS) {
    if (acquireRefreshLock()) return true;
    await new Promise((resolve) => setTimeout(resolve, 100));
  }
  return acquireRefreshLock();
};

// Único punto de reacción ante una sesión perdida: limpia estado y caché,
// avisa a otras pestañas y lleva al login si había una sesión activa.
export const handleSessionExpired = async (error) => {
  const authStore = useAuth();
  const hadSession = authStore.isAuthenticated;

  // Un visitante sin cookie puede seguir explorando el catálogo público.
  if (!hadSession && isMissingRefreshCookie(error)) return;

  const detail =
    error?.response?.data?.detail || "Tu sesión expiró. Inicia sesión nuevamente.";

  authStore.clearSession();
  authStore.sessionExpiredMessage = detail;
  queryClient.clear();
  broadcastAuthEvent("session-cleared", detail);

  const currentRoute = router.currentRoute.value.name;
  if (currentRoute !== "Login" && currentRoute !== "Register") {
    await router.replace({ name: "Login", query: { reason: "session-expired" } });
  }
};

// Una sola petición de refresh en vuelo por pestaña; la comparten el arranque
// de la app y el interceptor de 401 para no rotar el refresh token dos veces.
export const refreshAccessToken = () => {
  if (refreshPromise) return refreshPromise;

  refreshPromise = (async () => {
    const gotLock = await waitForOtherTabRefresh();
    try {
      // axios "crudo" para que esta petición no vuelva a pasar por el interceptor.
      const { data } = await axios.post(
        `${api.defaults.baseURL}/auth/refresh`,
        {},
        { withCredentials: true },
      );
      useAuth().authData = data;
      return data;
    } catch (error) {
      await handleSessionExpired(error);
      throw error;
    } finally {
      if (gotLock) releaseRefreshLock();
    }
  })().finally(() => {
    refreshPromise = null;
  });

  return refreshPromise;
};

api.interceptors.request.use(
  (config) => {
    const authStore = useAuth();
    if (authStore.authData?.access_token) {
      config.headers["Authorization"] =
        `Bearer ${authStore.authData.access_token}`;
    }
    return config;
  },
  (error) => Promise.reject(error),
);

api.interceptors.response.use(
  (response) => response,
  async (error) => {
    const originalRequest = error.config;
    const canRefresh =
      error.response?.status === 401 &&
      originalRequest &&
      !isAuthEndpoint(originalRequest.url);

    if (canRefresh && !originalRequest._retry) {
      originalRequest._retry = true;
      try {
        await refreshAccessToken();
        originalRequest.headers["Authorization"] =
          `Bearer ${useAuth().authData.access_token}`;
        return api(originalRequest);
      } catch (refreshError) {
        return Promise.reject(refreshError);
      }
    }

    // Si el reintento tras refrescar sigue dando 401, cerramos sesión.
    if (canRefresh && originalRequest._retry) {
      await handleSessionExpired(error);
    }

    return Promise.reject(error);
  },
);
