<script setup>
import { useMutation, useQuery, useQueryClient } from "@tanstack/vue-query";
import { computed, reactive, ref, watch } from "vue";
import { useRoute } from "vue-router";
import { apiBooks } from "../services/apiBook";
import {
  ArrowLeft,
  ArrowUp,
  ArrowDown,
  Trash,
  Palette,
  Pencil,
  Plus,
  Check,
  X,
  BookOpen,
} from "@lucide/vue";
import { useUnrankedBooks } from "../composables/useUnrankedBooks";
import BookSearchPicker from "../components/BookSearchPicker.vue";
import TierBookCard from "../components/TierBookCard.vue";
import { VueDraggable } from "vue-draggable-plus";

const route = useRoute();
const queryClient = useQueryClient();
const colorPickerValue = ref({ id: null, color: "" });
const editingTier = ref({ id: null, label: "" });
const isShowAddTierInpunt = ref(false);
const newTierRef = ref({ id: null, label: "", color: "" });
const isNewTierColorPickerOpen = ref(false);

const poolBooks = ref([]);
const tierBooks = reactive({});
const dragSnapShot = ref(null);
const boardError = ref("");

const tierlistId = computed(() => {
  const id = route.params.tierlistId;
  return Array.isArray(id) ? id[0] : id;
});

const { unRankedBooks, addBook, removeBook, replaceBooks } =
  useUnrankedBooks(tierlistId);

const addedBookKeys = computed(() =>
  unRankedBooks.value.map((book) => book.key),
);

const dragOptions = {
  group: { name: "tierlist-books" },
  draggable: "> article",
  filter: ".no-drag",
  preventOnFilter: false,
  animation: 150,
  delay: 150,
  delayOnTouchOnly: true,
  scroll: true,
  ghostClass: "opacity-40",
  // SortableJS usa chosenClass como un único token de classList.add:
  // sin espacios, y sin necesidad de CSS adicional.
  chosenClass: "opacity-75",
};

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

const { mutate: reorderTiers, isPending: isReorderingTiers } = useMutation({
  mutationFn: (tierIds) =>
    apiBooks.reorderTiers(tierlistId.value, { tier_ids: tierIds }),
  onSuccess: (detail) => {
    queryClient.setQueryData(["bookTierListDetail", tierlistId.value], detail);
  },
  onError: (error) => {
    boardError.value =
      error?.response?.data?.detail || "No se pudo reordenar los tiers.";
  },
});

// direction: -1 sube un puesto, +1 baja un puesto.
const handleMoveTier = (tierId, direction) => {
  const tiers = tierListDetail.value?.tiers ?? [];
  const index = tiers.findIndex((tier) => tier.id === tierId);
  const target = index + direction;
  if (
    index < 0 ||
    target < 0 ||
    target >= tiers.length ||
    isReorderingTiers.value ||
    isUpdatingItems.value
  ) {
    return;
  }

  const tierIds = tiers.map((tier) => tier.id);
  [tierIds[index], tierIds[target]] = [tierIds[target], tierIds[index]];
  boardError.value = "";
  reorderTiers(tierIds);
};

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

const startRenameTier = (tier) => {
  editingTier.value = { id: tier.id, label: tier.label };
};

const cancelRenameTier = () => {
  editingTier.value = { id: null, label: "" };
};

const handleSubmitRenameTier = (tier) => {
  const label = editingTier.value.label.trim();
  if (!label || label === tier.label || isUpdatingTier.value) {
    cancelRenameTier();
    return;
  }

  boardError.value = "";
  updateTier(
    { tierId: tier.id, payload: { label } },
    {
      onSuccess: () => cancelRenameTier(),
      onError: (error) => {
        boardError.value =
          error?.response?.data?.detail ||
          "No se pudo cambiar el nombre del tier.";
        cancelRenameTier();
      },
    },
  );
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

// tierBooks es reactive({}), por eso NO lleva .value.
const snapshotBoard = () => ({
  pool: poolBooks.value.map((book) => ({ ...book })),
  tiers: Object.fromEntries(
    Object.entries(tierBooks).map(([tierId, books]) => [
      tierId,
      books.map((book) => ({ ...book })),
    ]),
  ),
});

const restoreBoard = (snapshot) => {
  poolBooks.value = snapshot.pool.map((book) => ({ ...book }));
  for (const key of Object.keys(tierBooks)) delete tierBooks[key];
  Object.assign(tierBooks, snapshot.tiers);
};

const handleDragStart = () => {
  boardError.value = "";
  dragSnapShot.value = snapshotBoard();
};

const toCard = (book, itemRef, entryId) => ({
  key: book?.key || itemRef,
  title: book?.title || "Sin título",
  first_publish_year: book?.first_publish_year ?? null,
  cover_i: book?.cover_i ?? null,
  authors: Array.isArray(book?.authors)
    ? book.authors
        .map((author) => (typeof author === "string" ? author : author?.name))
        .filter(Boolean)
    : [],
  entryId,
});

watch(
  unRankedBooks,
  (books) => {
    if (dragSnapShot.value) return;
    poolBooks.value = [...books];
  },
  { immediate: true },
);

watch(
  tierListDetail,
  (detail) => {
    if (dragSnapShot.value) return; // no sobrescribir a mitad de un drop

    const next = {};
    for (const tier of detail?.tiers ?? []) next[tier.id] = [];
    for (const entry of detail?.items ?? []) {
      if (next[entry.tier_id]) {
        next[entry.tier_id].push(
          toCard(entry.metadata, entry.item_ref, entry.id),
        );
      }
    }

    for (const key of Object.keys(tierBooks)) delete tierBooks[key];
    Object.assign(tierBooks, next);
  },
  { immediate: true },
);

// PUT /items reemplaza el array completo: hay que enviar todos los tiers
// con su position, reutilizando el id de las entradas que ya están en BD.
const buildItemsPayload = () => {
  const knownEntries = new Map(
    (tierListDetail.value?.items ?? []).map((entry) => [entry.item_ref, entry]),
  );
  const seen = new Set();
  const items = [];

  for (const tier of tierListDetail.value?.tiers ?? []) {
    (tierBooks[tier.id] ?? []).forEach((book, position) => {
      if (seen.has(book.key)) return;
      seen.add(book.key);

      const entry = knownEntries.get(book.key);
      if (entry) {
        items.push({
          id: entry.id,
          item_ref: entry.item_ref,
          tier_id: tier.id,
          position,
        });
      } else {
        items.push({
          id: crypto.randomUUID(),
          item_ref: book.key,
          tier_id: tier.id,
          position,
          book: {
            key: book.key,
            title: book.title,
            first_publish_year: book.first_publish_year ?? null,
            cover_i: book.cover_i ?? null,
            authors: book.authors ?? [],
            genres: [],
          },
        });
      }
    });
  }

  return { items };
};

const { mutate: updateItems, isPending: isUpdatingItems } = useMutation({
  mutationFn: (payload) =>
    apiBooks.updateTierListItems(tierlistId.value, payload),
});

const persistBoard = (snapshot) => {
  boardError.value = "";
  updateItems(buildItemsPayload(), {
    onSuccess: (detail) => {
      // La respuesta del PUT es el estado autoritativo: rellena tierBooks.
      queryClient.setQueryData(
        ["bookTierListDetail", tierlistId.value],
        detail,
      );
      // El pool restante (incluyendo libros devueltos desde un tier) va a localStorage.
      replaceBooks(poolBooks.value);
    },
    onError: (error) => {
      restoreBoard(snapshot);
      boardError.value =
        error?.response?.data?.detail ||
        "No se pudo guardar el movimiento. Se restauró el tablero.";
    },
  });
};

const handleDragEnd = () => {
  const snapshot = dragSnapShot.value;
  dragSnapShot.value = null;
  if (!snapshot) return;

  persistBoard(snapshot);
};

const handleRemoveTierBook = (tierId, bookKey) => {
  if (isUpdatingItems.value) return;
  const snapshot = snapshotBoard();
  tierBooks[tierId] = tierBooks[tierId].filter((book) => book.key !== bookKey);
  persistBoard(snapshot);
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

    <div
      v-if="boardError"
      class="mb-3 rounded-lg border border-red-200 bg-red-50 p-3 text-sm text-red-700 dark:border-red-900 dark:bg-red-950/40 dark:text-red-300"
    >
      {{ boardError }}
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
        <template
          v-for="(tier, index) in tierListDetail.tiers"
          :key="tier.id"
        >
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
              <div
                v-if="editingTier.id === tier.id"
                class="flex w-full flex-col items-center gap-1"
              >
                <input
                  v-model="editingTier.label"
                  type="text"
                  maxlength="20"
                  autofocus
                  class="w-24 rounded border border-gray-400 bg-white px-1 py-0.5 text-center text-sm text-gray-900 focus:border-sky-500 focus:outline-none"
                  @focus="$event.target.select()"
                  @keydown.enter.prevent="handleSubmitRenameTier(tier)"
                  @keydown.esc.prevent="cancelRenameTier"
                />
                <div class="flex items-center justify-center gap-1">
                  <button
                    type="button"
                    class="flex h-5 w-5 cursor-pointer items-center justify-center rounded-full hover:bg-black/10 disabled:cursor-not-allowed disabled:opacity-50"
                    :disabled="!editingTier.label.trim() || isUpdatingTier"
                    title="Guardar nombre"
                    @click="handleSubmitRenameTier(tier)"
                  >
                    <Check :size="14" />
                  </button>
                  <button
                    type="button"
                    class="flex h-5 w-5 cursor-pointer items-center justify-center rounded-full hover:bg-black/10"
                    title="Cancelar"
                    @click="cancelRenameTier"
                  >
                    <X :size="14" />
                  </button>
                </div>
              </div>
              <button
                v-else
                type="button"
                class="inline-flex max-w-full cursor-pointer items-center justify-center gap-1 rounded px-1 hover:bg-black/10"
                title="Cambiar nombre del tier"
                @click="startRenameTier(tier)"
              >
                <span class="wrap-break-words">{{ tier.label }}</span>
                <Pencil
                  :size="12"
                  class="shrink-0 opacity-0 transition-opacity group-hover:opacity-70"
                />
              </button>
            </div>
            <div class="flex w-full items-center justify-center gap-2">
              <button
                type="button"
                class="invisible flex h-6 w-6 cursor-pointer items-center justify-center rounded-full transition-colors group-hover:visible hover:bg-black/10 disabled:cursor-not-allowed disabled:opacity-50"
                :disabled="index === 0 || isReorderingTiers || isUpdatingItems"
                title="Subir tier"
                @click="handleMoveTier(tier.id, -1)"
              >
                <ArrowUp :size="16" />
              </button>
              <button
                type="button"
                class="invisible flex h-6 w-6 cursor-pointer items-center justify-center rounded-full transition-colors group-hover:visible hover:bg-black/10 disabled:cursor-not-allowed disabled:opacity-50"
                :disabled="
                  index === tierListDetail.tiers.length - 1 ||
                  isReorderingTiers ||
                  isUpdatingItems
                "
                title="Bajar tier"
                @click="handleMoveTier(tier.id, 1)"
              >
                <ArrowDown :size="16" />
              </button>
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
          <VueDraggable
            v-model="tierBooks[tier.id]"
            v-bind="dragOptions"
            :disabled="isUpdatingItems"
            :data-container="tier.id"
            tag="div"
            class="flex min-h-20 w-full flex-wrap items-start gap-2 bg-green-500/10 p-2 dark:bg-gray-800/60"
            @start="handleDragStart"
            @end="handleDragEnd"
          >
            <TierBookCard
              v-for="book in tierBooks[tier.id]"
              :key="book.key"
              :book="book"
              :data-item-key="book.key"
              class="w-60 shrink-0"
              show-remove
              @remove="handleRemoveTierBook(tier.id, book.key)"
            />
          </VueDraggable>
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

        <VueDraggable
          v-if="unRankedBooks.length"
          v-model="poolBooks"
          v-bind="dragOptions"
          data-container="pool"
          tag="div"
          class="mt-3 grid grid-cols-[repeat(auto-fill,minmax(220px,1fr))] gap-3"
        >
          <article
            v-for="book in poolBooks"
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
        </VueDraggable>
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
