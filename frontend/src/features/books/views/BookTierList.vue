<script setup>
import { Plus } from "@lucide/vue";
import { computed, ref } from "vue";
import { apiBooks } from "../services/apiBook";
import { useMutation, useQuery, useQueryClient } from "@tanstack/vue-query";
import TierListCard from "../components/TierListCard.vue";

const TIER_LISTS_QUERY_KEY = ["tierLists", "books"];
const EMPTY_TIER_LIST_FORM = {
  title: "",
  description: "",
  is_public: false,
};

const queryClient = useQueryClient();
const showAddNewTierSection = ref(false);
const newTierList = ref({ ...EMPTY_TIER_LIST_FORM });
const formError = ref("");

const {
  data: tierLists,
  isLoading,
  isError,
  refetch,
} = useQuery({
  queryKey: TIER_LISTS_QUERY_KEY,
  queryFn: () => apiBooks.getMyTierLists("books"),
});

const {
  mutate: createTierList,
  isPending: isCreatingTierList,
  error: createTierListError,
  reset: resetCreateTierListError,
} = useMutation({
  mutationFn: apiBooks.createNewTierList,
  onSuccess: (createdTierList) => {
    queryClient.setQueryData(TIER_LISTS_QUERY_KEY, (currentTierLists = []) => [
      createdTierList,
      ...currentTierLists,
    ]);
    queryClient.invalidateQueries({ queryKey: TIER_LISTS_QUERY_KEY });
    closeShowTierSection();
  },
});

const errorMessage = computed(() => {
  if (formError.value) return formError.value;

  const detail = createTierListError.value?.response?.data?.detail;

  if (typeof detail === "string") return detail;
  if (Array.isArray(detail)) {
    return detail.map((item) => item.msg).join(" ");
  }

  if (createTierListError.value) {
    return "No se pudo crear la tier list. Inténtalo de nuevo.";
  }

  return "";
});

const openShowTierSection = () => {
  formError.value = "";
  resetCreateTierListError();
  showAddNewTierSection.value = true;
};

const closeShowTierSection = () => {
  showAddNewTierSection.value = false;
  newTierList.value = { ...EMPTY_TIER_LIST_FORM };
  formError.value = "";
  resetCreateTierListError();
};

const submitTierList = () => {
  const title = newTierList.value.title.trim();

  if (!title) {
    formError.value = "El título es obligatorio.";
    return;
  }

  formError.value = "";

  createTierList({
    id: crypto.randomUUID(),
    title,
    media_type: "books",
    description: newTierList.value.description.trim() || null,
    is_public: newTierList.value.is_public,
    default_tier_id: crypto.randomUUID(),
    tiers: [],
  });
};
</script>

<template>
  <div class="dark:bg-black/90 w-full flex-1 p-4">
    <header>
      <div>
        <h2 class="text-3xl font-semibold text-gray-800 dark:text-gray-100">
          Tier Lists
        </h2>
      </div>
      <div class="flex justify-between gap-3">
        <p class="text-sm text-gray-500 dark:text-gray-400">
          Crea y organiza las tierlists de tus libros
        </p>
        <button
          @click="openShowTierSection"
          class="flex cursor-pointer items-center justify-between gap-3 rounded-lg bg-sky-600 px-4 py-2 text-sm font-semibold text-white hover:bg-sky-700"
        >
          <Plus stroke-width="2.25" class="h-4 w-4 shrink-0 text-white" />
          <span>Nueva tier list</span>
        </button>
      </div>
    </header>

    <section
      v-if="showAddNewTierSection"
      class="mt-3 rounded-lg border border-gray-200 p-4 dark:border-gray-800 dark:bg-gray-800"
    >
      <h3 class="text-sm font-semibold dark:text-gray-200">
        Crear nueva tier list
      </h3>

      <form class="mt-3 flex flex-col gap-3" @submit.prevent="submitTierList">
        <label class="flex w-full flex-col items-start gap-2">
          <span class="text-sm text-gray-500 dark:text-gray-200">Título</span>
          <input
            v-model="newTierList.title"
            type="text"
            maxlength="150"
            required
            class="h-9 w-full rounded-md border border-gray-200 p-4 focus:border-sky-500 focus:outline-2 focus:outline-offset-2 focus:outline-sky-300 dark:border-gray-600 dark:text-gray-200"
            placeholder="Ejemplo: Top libros de fantasía."
          />
        </label>

        <label class="flex w-full flex-col items-start gap-2">
          <span class="text-sm text-gray-500 dark:text-gray-200">
            Descripción <span class="text-xs">(opcional)</span>
          </span>
          <textarea
            v-model="newTierList.description"
            rows="3"
            class="w-full resize-none rounded-md border border-gray-200 p-3 text-sm focus:border-sky-500 focus:outline-2 focus:outline-offset-2 focus:outline-sky-300 dark:border-gray-600 dark:text-gray-200"
            placeholder="Agrega una descripción para tu tier list..."
          ></textarea>
        </label>

        <label class="flex cursor-pointer items-center gap-2">
          <input
            v-model="newTierList.is_public"
            type="checkbox"
            class="h-4 w-4"
          />
          <span class="text-sm text-gray-500 dark:text-gray-200">
            Hacer pública esta tier list
          </span>
        </label>

        <p
          v-if="errorMessage"
          class="rounded-md border border-red-200 bg-red-50 p-3 text-sm text-red-700 dark:border-red-900 dark:bg-red-950/40 dark:text-red-300"
        >
          {{ errorMessage }}
        </p>

        <div class="flex justify-end gap-3">
          <button
            type="button"
            @click="closeShowTierSection"
            class="flex h-10 w-auto cursor-pointer items-center justify-between gap-3 rounded-lg bg-gray-400/70 px-4 py-2 text-sm font-semibold text-white hover:bg-gray-400/90"
          >
            <span>Cancelar</span>
          </button>
          <button
            type="submit"
            :disabled="isCreatingTierList"
            class="flex h-10 w-auto cursor-pointer items-center justify-between gap-3 rounded-lg bg-sky-600 px-4 py-2 text-sm font-semibold text-white hover:bg-sky-700 disabled:cursor-not-allowed disabled:opacity-60"
          >
            <Plus stroke-width="2.25" class="h-4 w-4 shrink-0 text-white" />
            <span>{{ isCreatingTierList ? "Creando..." : "Crear" }}</span>
          </button>
        </div>
      </form>
    </section>

    <section class="mt-6">
      <div v-if="isLoading" class="text-sm text-gray-500 dark:text-gray-400">
        Cargando tier lists...
      </div>

      <div
        v-else-if="isError"
        class="rounded-lg border border-red-200 bg-red-50 p-4 text-sm text-red-700 dark:border-red-900 dark:bg-red-950/40 dark:text-red-300"
      >
        <p>No se pudieron cargar tus tier lists.</p>
        <button
          @click="refetch"
          class="mt-2 cursor-pointer font-semibold underline underline-offset-2"
        >
          Reintentar
        </button>
      </div>

      <div
        v-else-if="!tierLists?.length"
        class="flex flex-col items-center justify-center gap-3 rounded-lg border border-dashed border-gray-300 p-8 text-center dark:border-gray-700"
      >
        <h3 class="font-semibold text-gray-700 dark:text-gray-200">
          Aún no tienes tier lists
        </h3>
        <p class="max-w-md text-sm text-gray-500 dark:text-gray-400">
          Crea tu primera tier list para empezar a organizar tus libros por
          categorías.
        </p>
        <button
          @click="openShowTierSection"
          class="mt-1 flex cursor-pointer items-center gap-2 rounded-lg bg-sky-600 px-4 py-2 text-sm font-semibold text-white hover:bg-sky-700"
        >
          <Plus stroke-width="2.25" class="h-4 w-4" />
          <span>Crear mi primera tier list</span>
        </button>
      </div>

      <div
        v-else
        class="grid grid-cols-[repeat(auto-fit,minmax(280px,1fr))] gap-3"
      >
        <router-link
          v-for="tierList in tierLists"
          :key="tierList.id"
          :to="{
            name: 'Books Tierlist Detail',
            params: { tierlistId: tierList.id },
          }"
          class="block rounded-lg focus:outline-none focus-visible:ring-2 focus-visible:ring-sky-500"
        >
          <TierListCard :tierList="tierList" />
        </router-link>
      </div>
    </section>
  </div>
</template>
