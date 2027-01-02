import { useAuth } from "../stores/auth";
import { queryClient } from "./queryClient";
import router from "../router/index.js";

const CHANNEL_NAME = "uappinion-auth";

export const REFRESH_LOCK_KEY = "uappinion:refresh-lock";
export const REFRESH_LOCK_TTL_MS = 4000;

let channel = null;

export const broadcastAuthEvent = (type, detail = "") => {
  if (typeof BroadcastChannel === "undefined") return;
  if (!channel) channel = new BroadcastChannel(CHANNEL_NAME);
  channel.postMessage({ type, detail });
};

const redirectToLogin = async (detail) => {
  const currentRoute = router.currentRoute.value.name;
  if (currentRoute === "Login" || currentRoute === "Register") return;

  const authStore = useAuth();
  authStore.sessionExpiredMessage =
    detail || "Tu sesión fue cerrada en otra pestaña.";
  await router.replace({ name: "Login", query: { reason: "session-expired" } });
};

export const startAuthChannel = () => {
  if (typeof BroadcastChannel === "undefined" || channel) return;
  channel = new BroadcastChannel(CHANNEL_NAME);

  channel.onmessage = async ({ data }) => {
    if (data?.type !== "session-cleared") return;

    const authStore = useAuth();
    // No intentamos /auth/refresh: si la cookie fue revocada, reenviarla
    // dispararía la detección de reutilización y cerraría TODAS las sesiones.
    authStore.clearSession();
    queryClient.clear();
    await redirectToLogin(data.detail);
  };
};
