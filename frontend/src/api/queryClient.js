import { QueryClient } from "@tanstack/vue-query";

// Instancia compartida: la usa VueQueryPlugin y también el manejador de
// sesión expirada (que corre fuera del setup de los componentes).
export const queryClient = new QueryClient();
