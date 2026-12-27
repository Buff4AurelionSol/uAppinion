<script setup>
import { useMutation, useQuery, useQueryClient } from "@tanstack/vue-query";
import { computed, ref } from "vue";
import { useRoute } from "vue-router";
import { apiBooks } from "../services/apiBook";
import {
  ArrowLeft,
  Trash,
  Palette,
  Plus,
  Check,
  X,
  BookOpen,
} from "@lucide/vue";
import { useUnrankedBooks } from "../composables/useUnrankedBooks";
import BookSearchPicker from "../components/BookSearchPicker.vue";

const route = useRoute();
const queryClient = useQueryClient();
const colorPickerValue = ref({ id: null, color: "" });
const isShowAddTierInpunt = ref(false);
const newTierRef = ref({ id: null, label: "", color: "" });
const isNewTierColorPickerOpen = ref(false);

const tierlistId = computed(() => {
  const id = route.params.tierlistId;
  return Array.isArray(id) ? id[0] : id;
});

const { unRankedBooks, addBook, removeBook } = useUnrankedBooks(tierlistId);

const addedBookKeys = computed(() =>
  unRankedBooks.value.map((book) => book.key),
);

const {
  data: tierListDetail,
  isLoading,
  isError,
} = useQuery({
  queryKey: computed(() => ["bookTierListDetail", tierlistId.value]),
  queryFn: () => apiBooks.getTierListById(tierlistId.value),
  enabled: computed(() => Boolean(tierlistId.value)),
});

const { mutate: deleteTier, isPending: isDeleteTierPending } = useMutation({
  mutationFn: async (tierId) => {
    await apiBooks.deleteTier(tierlistId.value, tierId);
  },
  onSuccess: async () => {
    await queryClient.invalidateQueries({
      queryKey: ["bookTierListDetail", tierlistId.value],
    });
  },
});

const { mutate: updateTier, isPending: isUpdatingTier } = useMutation({
  mutationFn: async ({ tierId, payload }) => {
    return await apiBooks.updateTier(tierlistId.value, tierId, payload);
  },
  onSuccess: async () => {
    await queryClient.invalidateQueries({
      queryKey: ["bookTierListDetail", tierlistId.value],
    });
  },
});

const resetNewTierForm = () => {
  newTierRef.value = { id: null, label: "", color: "" };
  isNewTierColorPickerOpen.value = false;
  isShowAddTierInpunt.value = false;
};

const { mutate: createTier, isPending: isCreatingTier } = useMutation({
  mutationFn: async (payload) => {
    return await apiBooks.createTier(tierlistId.value, payload);
  },
  onSuccess: async () => {
    await queryClient.invalidateQueries({
      queryKey: ["bookTierListDetail", tierlistId.value],
    });
    resetNewTierForm();
  },
});

const getTierTextColor = (hex) => {
  if (!hex || typeof hex !== "string") return "#111827";
  const c = hex.replace("#", "").trim();
  const full =
    c.length === 3
      ? c
          .split("")
          .map((x) => x + x)
          .join("")
      : c;
  if (full.length !== 6) return "#111827";

  const r = parseInt(full.slice(0, 2), 16);
  const g = parseInt(full.slice(2, 4), 16);
  const b = parseInt(full.slice(4, 6), 16);
  if ([r, g, b].some((n) => Number.isNaN(n))) return "#111827";

  // YIQ contrast: dark text on light backgrounds, light text on dark backgrounds.
  const yiq = (r * 299 + g * 587 + b * 114) / 1000;
  return yiq >= 140 ? "#111827" : "#F9FAFB";
};

const closeColorPicker = () => {
  colorPickerValue.value = { id: null, color: "" };
};

const toggleColorPicker = (tier) => {
  if (colorPickerValue.value.id === tier.id) {
    closeColorPicker();
    return;
  }

  colorPickerValue.value = { id: tier.id, color: tier.color || "" };
};

const handleColor = (tier) => {
  const nextColor = colorPickerValue.value.color?.trim();
  const currentColor = tier.color?.trim();

  if (!nextColor) return;
  if (currentColor === nextColor) {
    closeColorPicker();
    return;
  }

  updateTier({
    tierId: tier.id,
    payload: { color: nextColor },
  });

  closeColorPicker();
};

const handleSubmitNewTier = () => {
  const label = newTierRef.value.label.trim();
  if (!label || isCreatingTier.value) return;

  createTier({
    id: crypto.randomUUID(),
    label,
    color: newTierRef.value.color || null,
    rank: tierListDetail.value?.tiers?.length ?? 0,
  });
};

const toggleShowAddTierInput = () => {
  if (isShowAddTierInpunt.value) {
    resetNewTierForm();
    return;
  }
  isShowAddTierInpunt.value = true;
};

const handleSelectBook = (book) => {
  addBook(book);
};
</script>

<template>
  <div class="dark:bg-black/90 w-full flex-1 p-4">
    <div class="mb-4 flex items-center gap-3">
      <router-link
        :to="{ name: 'Books Tierlist' }"
        class="inline-flex items-center gap-2 rounded-md border bg-gray-600 px-3 py-2 text-sm font-medium text-gray-200 transition-colors hover:bg-gray-100 dark:border-gray-700 dark:hover:bg-gray-800"
      >
        <ArrowLeft :size="16" />
        <span>Volver</span>
      </router-link>
      <div class="flex items-center justify-center w-full">
        <h2 class="text-xl font-semibold text-gray-800 dark:text-gray-100">
          {{ tierListDetail?.title || "Tier list" }}
        </h2>
      </div>
    </div>

    <div v-if="isLoading" class="text-sm text-gray-500 dark:text-gray-400">
      Cargando tier list...
    </div>

    <div
      v-else-if="isError"
      class="rounded-lg border border-red-200 bg-red-50 p-4 text-sm text-red-700 dark:border-red-900 dark:bg-red-950/40 dark:text-red-300"
    >
      No se pudo cargar la tier list.
    </div>

    <template v-else>
      <section
        v-if="tierListDetail?.tiers?.length"
        class="grid grid-cols-[max-content_1fr] gap-0.5"
      >
        <template v-for="tier in tierListDetail.tiers" :key="tier.id">
          <div
            class="group flex min-h-20 min-w-20 flex-col items-center justify-center px-3 py-2 text-center text-lg"
            :style="{
              backgroundColor: tier.color || '#d1d5db',
              color: getTierTextColor(tier.color || '#d1d5db'),
            }"
          >
            <div
              class="flex flex-1 items-center justify-center wrap-break-words w-full"
            >
              {{ tier.label }}
            </div>
            <div class="flex w-full items-center justify-center gap-2">
              <div class="relative">
                <button
                  type="button"
                  class="invisible flex h-6 w-6 cursor-pointer items-center justify-center rounded-full transition-colors group-hover:visible group-has-[.tier-color-popover]:visible hover:bg-black/10 disabled:cursor-not-allowed disabled:opacity-50"
                  @click="toggleColorPicker(tier)"
                  title="Cambiar color del tier"
                >
                  <Palette :size="20" />
                </button>
                <div
                  v-if="colorPickerValue.id === tier.id"
                  class="tier-color-popover absolute top-full left-0 z-20 mt-2 p-2.5 w-max border border-gray-200 dark:border-gray-700 rounded-xl bg-white dark:bg-gray-900 dark:text-gray-100"
                >
                  <v-color-picker v-model="colorPickerValue.color" />
                  <div class="mt-2 flex items-center justify-center gap-2">
                    <button
                      class="cursor-pointer rounded-md text-xs font-medium px-2 text-gray-600 dark:text-gray-300 border border-gray-600 hover:border-blue-700"
                      type="button"
                      @click="closeColorPicker"
                    >
                      Cancelar
                    </button>
                    <button
                      class="cursor-pointer rounded-md text-xs font-medium px-2 text-gray-600 dark:text-gray-300 border border-gray-600 hover:border-blue-700"
                      type="button"
                      @click="handleColor(tier)"
                    >
                      Guardar
                    </button>
                  </div>
                </div>
              </div>
              <button
                type="button"
                class="invisible flex h-6 w-6 cursor-pointer items-center justify-center rounded-full transition-colors group-hover:visible hover:bg-black/10 disabled:cursor-not-allowed disabled:opacity-50"
                :style="{ color: getTierTextColor(tier.color || '#d1d5db') }"
                :disabled="isDeleteTierPending"
                @click="deleteTier(tier.id)"
                title="Eliminar tier"
              >
                <Trash :size="20" />
              </button>
            </div>
          </div>
          <div class="min-h-20 w-full bg-green-500"></div>
        </template>
      </section>

      <p v-else class="text-sm text-gray-500 dark:text-gray-400">
        Esta tier list no tiene niveles.
      </p>
    </template>

    <div class="w-full mt-2">
      <button
        v-if="!isShowAddTierInpunt"
        class="w-full flex gap-3 h-18 p-6 justify-start items-center cursor-pointer border-2 text-start text-gray-500 dark:hover:text-gray-400 hover:text-gray-400 border-gray-300 dark:border-gray-500 hover:border-gray-500 dark:hover:border-gray-600 border-dashed rounded-xl text-sm font-medium"
        @click="toggleShowAddTierInput"
      >
        <Plus :size="18" />
        <span>Añadir nuevo nivel</span>
      </button>
      <div
        v-if="isShowAddTierInpunt"
        class="w-full flex items-center h-18 p-6 border border-gray-300 dark:border-gray-500 border-dashed rounded-xl"
      >
        <form
          class="flex gap-4 items-center"
          @submit.prevent="handleSubmitNewTier"
        >
          <input
            type="text"
            class="h-7 border border-gray-400 rounded-md text-sm p-4 focus:border-blue-600 focus:outline-none"
            placeholder='Nombre del tier. Ejemplo: "E"'
            v-model="newTierRef.label"
            :disabled="isCreatingTier"
          />

          <div class="relative">
            <button
              type="button"
              class="flex h-8 w-8 cursor-pointer items-center justify-center rounded-full border border-gray-400 transition-colors hover:bg-gray-100 dark:hover:bg-gray-800"
              :style="{
                backgroundColor: newTierRef.color || '',
                color: newTierRef.color
                  ? getTierTextColor(newTierRef.color)
                  : '',
              }"
              @click="isNewTierColorPickerOpen = !isNewTierColorPickerOpen"
              title="Seleccionar color del tier"
              :disabled="isCreatingTier"
            >
              <Palette :size="18" />
            </button>
            <div
              v-if="isNewTierColorPickerOpen"
              class="absolute top-full left-0 z-20 mt-2 p-2.5 w-max border border-gray-200 dark:border-gray-700 rounded-xl bg-white dark:bg-gray-900 dark:text-gray-100"
            >
              <v-color-picker v-model="newTierRef.color" />
              <div class="mt-2 flex justify-center">
                <button
                  type="button"
                  class="cursor-pointer rounded-md h-10 text-xs font-medium px-2 text-gray-600 dark:text-gray-300 border border-gray-600 hover:border-blue-700"
                  @click="isNewTierColorPickerOpen = false"
                >
                  Cerrar
                </button>
              </div>
            </div>
          </div>

          <div class="flex gap-4">
            <button
              type="submit"
              class="h-full w-24 rounded-md border border-gray-400 flex items-center justify-center text-sm hover:border-green-600 hover:text-green-700 disabled:opacity-50 disabled:cursor-not-allowed"
              :disabled="!newTierRef.label.trim() || isCreatingTier"
            >
              <Check :size="20" />
              <span>{{ isCreatingTier ? "Añadiendo..." : "Añadir" }}</span>
            </button>
            <button
              type="button"
              class="h-full w-24 rounded-md border border-gray-400 flex items-center justify-center text-sm hover:border-gray-600 hover:text-gray-400 disabled:opacity-50 disabled:cursor-not-allowed"
              :disabled="isCreatingTier"
              @click="toggleShowAddTierInput"
            >
              <X :size="20" />
              <span>Cancelar</span>
            </button>
          </div>
        </form>
      </div>
    </div>

    <section class="mt-3">
      <div class="mb-3">
        <div class="flex items-center gap-2">
          <BookOpen :size="20" />
          <h3 class="text-lg font-semibold text-gray-800 dark:text-gray-200">
            Sin clasificar
          </h3>
          <span
            class="rounded-full text-xs font-medium text-gray-700 dark:text-gray-300 bg-gray-200 dark:bg-gray-800 px-2 py-0.5"
            >{{ unRankedBooks.length }}</span
          >
        </div>
      </div>

      <div class="mb-3">
        <BookSearchPicker
          :already-added="addedBookKeys"
          :disabled="isLoading || isError"
          @select="handleSelectBook"
        />

        <div
          v-if="unRankedBooks.length"
          class="mt-3 grid grid-cols-[repeat(auto-fill,minmax(220px,1fr))] gap-3"
        >
          <article
            v-for="book in unRankedBooks"
            :key="book.key"
            class="group relative flex gap-3 rounded-xl border border-gray-300 dark:border-gray-700 bg-white dark:bg-gray-900 p-3"
          >
            <div
              class="h-24 w-16 flex shrink-0 items-center justify-center overflow-hidden text-sm rounded-md bg-gray-200 dark:bg-gray-800 text-gray-500 dark:text-gray-400"
            >
              <img
                v-if="book.cover_i"
                :src="apiBooks.getImageUrl(book.cover_i, 'M')"
                :alt="book.title"
                class="h-full w-full object-cover rounded-md"
              />
              <span v-else class="text-center px-1"> Sin portada </span>
            </div>
            <div class="min-w-0 flex-1 pr-6">
              <p
                class="line-clamp-2 text-sm font-semibold text-gray-800 dark:text-gray-100"
              >
                {{ book.title }}
              </p>
              <p class="mt-1 truncate text-xs text-gray-600 dark:text-gray-400">
                {{
                  book.authors?.length
                    ? book.authors.join(",")
                    : "Autor desconocido"
                }}
              </p>
              <p class="mt-1 text-xs text-gray-500">
                {{ book.first_publish_year || "Año desconocido" }}
              </p>
            </div>
            <button
              type="button"
              class="absolute top-2 right-2 flex h-6 w-6 cursor-pointer items-center justify-center rounded-full text-gray-500 hover:bg-red-50 hover:text-red-600 dark:text-gray-400 dark:hover:bg-red-950/50 dark:hover:text-red-400"
              title="Quitar de sin clasificar"
              @click="removeBook(book.key)"
            >
              <Trash :size="16" />
            </button>
          </article>
        </div>
        <p
          v-else
          class="mt-3 rounded-xl border border-dashed border-gray-300 dark:border-gray-700 p-6 text-center text-sm text-gray-500 dark:text-gray-400"
        >
          Todavía no se ha agreado ningún libro. Busca uno arriba para empezar
        </p>
      </div>
    </section>
  </div>
</template>
