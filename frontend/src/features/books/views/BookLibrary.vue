<script setup>
import { useQuery } from "@tanstack/vue-query";
import Screen from "../../../components/Screen.vue";
import Select from "../../../components/Select.vue";
import { ORDER_BY_VALUES } from "../consts/booksConsts.js";
import { apiBooks } from "../services/apiBook.js";
import { computed, ref, watch } from "vue";
import BookCard from "../components/BookCard.vue";
import { useDebounce } from "../../../debounce/useDebounce.js";
import { usePagination } from "../../../composables/usePagination.js";
import Pagination from "../../../components/Pagination.vue";
import ModalReviewBook from "../components/ModalReviewBook.vue";

const searchBookInLibrary = ref("");
const debounceSearch = useDebounce(searchBookInLibrary, 500);
const filters = ref({
  genreFilter: "",
  order_by: "created_at",
});
const reviews = computed(() => catalogBooks.value?.library || []);
const totalBooks = computed(() => catalogBooks.value?.total || 0);
const totalPages = computed(() => catalogBooks.value?.pages || 0);
const totalPagesRead = computed(
  () => catalogBooks.value?.total_pages_books || 0,
);
const reviewSelected = ref(null);
const isOpenModal = ref(false);

const { visiblePages, page, nextPage, prevPage, setPage } =
  usePagination(totalPages);

const { data: genreData, isFetching: isFetchingGenres } = useQuery({
  queryKey: ["genreslibraryBooks"],
  queryFn: apiBooks.getAllMyGenres,
});

const {
  data: catalogBooks,
  isFetching: isFetchingBooks,
  isLoading: isLoadingBooks,
} = useQuery({
  queryKey: ["catalogLibraryBooks", debounceSearch, page, filters],
  queryFn: () =>
    apiBooks.getMyCatalogLibraryBooks({
      page: page.value,
      search: debounceSearch.value,
      genre_id: filters.value.genreFilter,
      order_by: filters.value.order_by,
    }),
});

const genresValues = computed(() => {
  const apiGenres =
    genreData.value?.map((item) => {
      const formattedName =
        item.name.charAt(0).toUpperCase() + item.name.slice(1);

      return {
        value: item.id,
        label: formattedName,
      };
    }) || [];

  return [{ value: "", label: "Todos" }, ...apiGenres];
});

const openModal = () => {
  isOpenModal.value = true;
};

const openReview = (review) => {
  openModal();
  reviewSelected.value = review;
};

watch(
  [
    debounceSearch,
    () => filters.value.genreFilter,
    () => filters.value.order_by,
  ],
  () => {
    setPage(1);
  },
);
</script>

<template>
  <div class="page-container">
    <header class="mb-4">
      <h2 class="page-title">Mi biblioteca</h2>
      <div class="mt-1 flex items-center gap-2 text-sm text-app-text-muted">
        <p>{{ totalBooks }} libros</p>
        <span aria-hidden="true">·</span>
        <p>{{ totalPagesRead }} páginas</p>
      </div>
      <div class="mt-4 flex items-end gap-3">
        <input
          v-model="searchBookInLibrary"
          placeholder="Buscar por título o autor"
          class="input-base min-w-[240px] flex-1"
        />
        <Select
          :values="genresValues"
          labelSelect=""
          v-model="filters.genreFilter"
          class="h-10 w-56"
        />
        <Select
          :values="ORDER_BY_VALUES"
          labelSelect=""
          v-model="filters.order_by"
          class="h-10 w-56"
        />
      </div>
    </header>
    <div v-if="isLoadingBooks" class="text-sm text-app-text-muted">
      <p>Están cargando los libros...</p>
    </div>
    <section
      v-else
      class="grid grid-cols-[repeat(auto-fit,minmax(280px,1fr))] gap-3"
    >
      <BookCard
        v-for="review in reviews"
        :key="review.book.key"
        :book="review.book"
        actionText="Ver reseña"
        :status="review.status"
        :class="{ 'opacity-50 pointer-events-none': isFetchingBooks }"
        @action="openReview(review)"
      />
    </section>
    <section
      v-if="totalPages > 1"
      class="mt-4 flex items-center justify-center gap-4"
    >
      <Pagination
        :currentPage="page"
        :totalPages="totalPages"
        :visiblePages="visiblePages"
        @next="nextPage"
        @prev="prevPage"
        @setPage="setPage"
      />
    </section>
    <ModalReviewBook :review="reviewSelected" v-model="isOpenModal" />
  </div>
</template>
