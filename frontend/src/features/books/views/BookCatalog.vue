<script setup>
import { computed, ref, watch } from "vue";
import { apiBooks } from "../services/apiBook";
import Screen from "../../../components/Screen.vue";
import { useDebounce } from "../../../debounce/useDebounce.js";
import { keepPreviousData, useQuery } from "@tanstack/vue-query";
import BookCard from "../components/BookCard.vue";
import { usePagination } from "../../../composables/usePagination.js";
import Pagination from "../../../components/Pagination.vue";
import ModalBookReviewForm from "../components/ModalBookReviewForm.vue";

const searchQuery = ref("");
const debounceSearch = useDebounce(searchQuery, 500);
const isOpenModal = ref(false);
const bookSelected = ref(null);

const totalPagesRef = computed(() => searchBooks.value?.totalPages || 0);

const { visiblePages, page, nextPage, prevPage, setPage } =
  usePagination(totalPagesRef);

const {
  data: trendingBooks,
  isLoading: isLoadingTrending,
  isError: isErrorTrending,
} = useQuery({
  queryKey: ["books", "trending"],
  queryFn: apiBooks.getTrendingBooks,
  staleTime: 1000 * 60 * 10,
  enabled: computed(() => !debounceSearch.value.trim()),
});

const {
  data: searchBooks,
  isLoading: isLoadingSearch,
  isFetching: isFetchingSearch,
  isError: isErrorSearch,
} = useQuery({
  queryKey: ["books", "search", debounceSearch, page],
  queryFn: () => apiBooks.searchBooks(debounceSearch.value, page.value, 12),
  staleTime: 1000 * 60 * 10,
  enabled: computed(() => !!debounceSearch.value.trim()),
  placeholderData: keepPreviousData,
});

const isLoadingBooks = computed(() => {
  return debounceSearch.value.trim()
    ? isLoadingSearch.value
    : isLoadingTrending.value;
});

const isErrorBooks = computed(() => {
  return debounceSearch.value.trim()
    ? isErrorSearch.value
    : isErrorTrending.value;
});
const booksToDisplay = computed(() => {
  return debounceSearch.value.trim()
    ? searchBooks.value?.data || []
    : trendingBooks.value || [];
});

watch(debounceSearch, () => {
  setPage(1);
});

const openModal = () => {
  isOpenModal.value = true;
};

const openReview = (book) => {
  openModal();
  bookSelected.value = book;
};

watch(isOpenModal, (isOpen) => {
  if (!isOpen) bookSelected.value = null;
});
</script>

<template>
  <div class="page-container">
    <section class="mb-4">
      <input
        placeholder="El señor de los anillos..."
        v-model="searchQuery"
        class="input-base max-w-xl"
      />
    </section>

    <div v-if="isLoadingBooks" class="text-sm text-app-text-muted">
      <p>Están cargando los libros...</p>
    </div>

    <div v-else-if="isErrorBooks" class="mt-2 text-sm text-red-500">
      <p v-if="debounceSearch.trim()">
        Error con el servidor al buscar los libros.
      </p>
      <p v-else>Error al traer los libros del servidor.</p>
    </div>
    <section
      v-else
      class="grid grid-cols-[repeat(auto-fit,minmax(280px,1fr))] gap-3"
    >
      <BookCard
        v-for="book in booksToDisplay"
        :key="book.key"
        :book="book"
        :class="{ 'opacity-50 pointer-events-none': isFetchingSearch }"
        @action="openReview(book)"
      />
    </section>
    <section
      v-if="debounceSearch.trim() && totalPagesRef > 1"
      class="mt-4 flex items-center justify-center gap-4"
    >
      <Pagination
        :currentPage="page"
        :totalPages="totalPagesRef"
        :visiblePages="visiblePages"
        @prev="prevPage"
        @next="nextPage"
        @setPage="setPage"
      />
    </section>
    <ModalBookReviewForm
      :bookKey="bookSelected?.key"
      :title="bookSelected?.title"
      :first_publish_year="bookSelected?.first_publish_year"
      :cover_i="bookSelected?.cover_i"
      :authors="bookSelected?.author_name"
      v-model="isOpenModal"
    />
  </div>
</template>
