<script setup>
import { computed, onBeforeUnmount, onMounted, ref, watch } from "vue";
import { useDebounce } from "../../../debounce/useDebounce.js";
import { keepPreviousData, useQuery } from "@tanstack/vue-query";
import { Search, Plus, Check, X, RotateCcw } from "@lucide/vue";
import { apiBooks } from "../services/apiBook.js";
import { usePagination } from "../../../composables/usePagination.js";
import Pagination from "../../../components/Pagination.vue";

const props = defineProps({
  alreadyAdded: {
    type: Array,
    default: () => [],
  },
  disabled: {
    type: Boolean,
    default: false,
  },
});

const emit = defineEmits(["select"]);

const searchQuery = ref("");
const debounceSearch = useDebounce(searchQuery, 450);
const isOpen = ref(false);
const showAll = ref(false);
const containerRef = ref(null);

const addedKeys = computed(() => new Set(props.alreadyAdded));
const hasQuery = computed(() => Boolean(debounceSearch.value.trim()));
const isTyping = computed(
  () => searchQuery.value.trim() !== debounceSearch.value.trim(),
);

const {
  data: trendingBooks,
  isLoading: isLoadingTrending,
  isError: isErrorTrending,
  refetch: refetchTrending,
} = useQuery({
  queryKey: ["books", "trending"],
  queryFn: apiBooks.getTrendingBooks,
  staleTime: 1000 * 60 * 10,
  enabled: computed(() => !hasQuery.value),
  placeholderData: keepPreviousData,
});

const totalPagesRef = computed(() => searchResults.value?.totalPages || 0);

const { visiblePages, page, nextPage, prevPage, setPage } =
  usePagination(totalPagesRef);

const {
  data: searchResults,
  isLoading: isLoadingSearch,
  isFetching: isFetchingSearch,
  isError: isErrorSearch,
  refetch: refetchSearch,
} = useQuery({
  queryKey: ["books", "search", debounceSearch, page],
  queryFn: () => apiBooks.searchBooks(debounceSearch.value, page.value, 12),
  staleTime: 1000 * 60 * 10,
  enabled: computed(() => hasQuery.value),
  placeholderData: keepPreviousData,
});

const normalizeBook = (item) => ({
  key: item?.key,
  title: typeof item?.title === "string" ? item.title.trim() : "",
  first_publish_year: item?.first_publish_year ?? null,
  cover_i: item?.cover_i ?? null,
  authors: Array.isArray(item?.author_name)
    ? item.author_name
        .filter((author) => typeof author === "string" && author.trim())
        .slice(0, 4)
    : [],
});

const books = computed(() => {
  const item = hasQuery.value
    ? (searchResults?.value?.data ?? [])
    : (trendingBooks.value ?? []);

  const seen = new Set();

  return item.map(normalizeBook).filter((book) => {
    if (!book.key || !book.title || seen.has(book.key)) return false;

    seen.add(book.key);

    return true;
  });
});

const visibleBooks = computed(() => {
  const limit = !hasQuery.value ? 6 : showAll.value ? books.value.length : 8;
  return books.value.slice(0, limit);
});

const isLoadingActive = computed(() =>
  hasQuery.value ? isLoadingSearch.value : isLoadingTrending.value,
);
const isErrorActive = computed(() =>
  hasQuery.value ? isErrorSearch.value : isErrorTrending.value,
);

const isFetchingActive = computed(
  () => hasQuery.value && isFetchingSearch.value && !isLoadingSearch.value,
);

const isAlreadyAdded = (book) => addedKeys.value.has(book.key);

const clear = () => {
  searchQuery.value = "";
  debounceSearch.value = "";
  page.value = 1;
  showAll.value = false;
  isOpen.value = false;
};

const selectBook = (book) => {
  if (props.disabled || isAlreadyAdded(book)) return;

  emit("select", {
    key: book.key,
    title: book.title,
    first_publish_year: book.first_publish_year,
    cover_i: book.cover_i,
    authors: book.authors,
  });

  clear();
};

const handleEnter = () => {
  const firstAvailable = visibleBooks.value.find(
    (book) => !isAlreadyAdded(book),
  );

  if (firstAvailable) {
    selectBook(firstAvailable);
    return;
  }
  if (hasQuery.value && totalPagesRef.value > 1) showAll.value = true;
};

const retry = () => (hasQuery.value ? refetchSearch() : refetchTrending());

const handlePointerDown = (e) => {
  if (containerRef.value && !containerRef.value.contains(e.target)) {
    isOpen.value = false;
  }
};

watch(debounceSearch, () => {
  page.value = 1;
  showAll.value = false;
});

onMounted(() => document.addEventListener("pointerdown", handlePointerDown));
onBeforeUnmount(() =>
  document.removeEventListener("pointerdown", handlePointerDown),
);

defineExpose({ clear });
</script>

<template>
  <section ref="containerRef" class="relative z-30">
    <div class="relative">
      <Search
        :size="20"
        class="pointer-events-none absolute top-1/2 left-3 -translate-y-1/2 text-app-text-subtle"
      />
      <input
        v-model="searchQuery"
        type="text"
        class="input-base pl-10 pr-10"
        role="combobox"
        :aria-expanded="isOpen"
        :placeholder="
          disabled ? 'Cargando tierlist' : 'Buscar libro por título o autor'
        "
        :disabled="disabled"
        @focus="isOpen = true"
        @keydown.enter.prevent="handleEnter"
        @keydown.esc="isOpen = false"
      />
      <button
        v-if="searchQuery"
        type="button"
        title="Limpiar búsqueda"
        class="absolute top-1/2 right-3 -translate-y-1/2 cursor-pointer h-7 w-7 rounded-md flex items-center justify-center hover:bg-app-surface-muted"
        @click="clear"
      >
        <X :size="20" />
      </button>
    </div>
    <div
      v-if="isOpen"
      class="surface-card absolute mt-2 overflow-y-auto p-2 top-full left-0 max-h-96 w-full"
      id="book-search-suggestions z-30"
    >
      <div>
        <p
          class="text-xs font-semibold tracking-wide text-app-text-muted uppercase"
        >
          {{
            hasQuery
              ? `Resultados para "${debounceSearch.trim()}"`
              : "Recomendaciones populares"
          }}
        </p>
        <span
          v-if="isTyping || isFetchingActive"
          class="gap-1 text-xs text-app-text-subtle"
        >
          Buscando...</span
        >
      </div>

      <p v-if="isLoadingActive" class="px-2 py-4 text-sm text-app-text-subtle">
        Cargando libros...
      </p>

      <div
        v-else-if="isErrorActive"
        class="flex items-center justify-between gap-2 px-2 py-3 text-sm text-app-danger cursor-pointer"
      >
        <span>No se pudieron obtener los libros</span>
        <button @click="retry"><RotateCcw :size="20" />Reintentar</button>
      </div>

      <p v-else-if="!visibleBooks.length" class="text-sm text-app-text-subtle">
        {{
          hasQuery
            ? "No encontramos libros con ese título o autor"
            : "Recomendaciones no disponibles ahora mismo"
        }}
      </p>

      <template v-else>
        <ul
          class="flex flex-col gap-1"
          :class="{ 'opacity-50': isFetchingActive || isTyping }"
        >
          <li v-for="book in visibleBooks" :key="book.key">
            <button
              type="button"
              role="option"
              :aria-selected="false"
              :disabled="disabled || isAlreadyAdded(book)"
              class="flex w-full cursor-pointer items-center rounded-lg p-2 text-left transition-color hover:bg-app-surface-muted disabled:cursor-not-allowed disabled:opacity-60"
              @click="selectBook(book)"
            >
              <div
                class="flex h-16 w-11 shrink-0 items-center justify-center overflow-hidden rounded-md bg-app-surface-muted text-xs text-app-text-subtle"
              >
                <img
                  v-if="book.cover_i"
                  :src="apiBooks.getImageUrl(book.cover_i, 'S')"
                  :alt="book.title"
                  class="h-full w-full object-cover"
                />
                <span v-else class="px-1 text-center">Sin portada</span>
              </div>

              <div class="ml-2 min-w-0 flex-1">
                <p class="truncate text-sm font-semibold text-app-text">
                  {{ book.title }}
                </p>
                <p class="truncate text-xs text-app-text-muted">
                  {{
                    book?.authors?.length
                      ? book.authors.join(",")
                      : "Autor desconocido"
                  }}
                </p>
                <p class="truncate text-xs text-app-text-subtle">
                  {{ book.first_publish_year }}
                </p>
              </div>
              <span
                v-if="isAlreadyAdded(book)"
                class="inline-flex shrink-0 items-center gap-1 rounded-md bg-app-surface-muted px-2 py-1 text-xs font-medium text-app-text-muted"
              >
                <Check :size="14" />
                Ya añadido
              </span>

              <span
                v-else
                class="flex shrink-0 items-center gap-1 rounded-md bg-sky-600 px-2 py-1 text-xs font-semibold text-white"
              >
                <Plus :size="14" />
                Añadir
              </span>
            </button>
          </li>
        </ul>
        <div
          v-if="hasQuery && !showAll && (totalPagesRef > 1 || books.length > 8)"
        >
          <button
            type="button"
            class="cursor-pointer text-xs font-semibold text-app-primary hover:underline"
            @click="showAll = true"
          >
            Ver más resultados
          </button>

          <div
            v-if="hasQuery && showAll && totalPagesRef > 1"
            class="mt-3 flex justify-center border-t border-app-border pt-3"
          >
            <Pagination
              :currentPage="page"
              :totalPages="totalPagesRef"
              :visiblePages="visiblePages"
              @prev="prevPage"
              @next="nextPage"
              @setPage="setPage"
            />
          </div>
        </div>
      </template>
    </div>
  </section>
</template>
