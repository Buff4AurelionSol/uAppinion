<script setup>
import { apiBooks } from "../services/apiBook.js";
import { api } from "../../../api/axios.js";
import Modal from "../../../components/Modal.vue";
import Select from "../../../components/Select.vue";
import {
  formatsValues,
  INITIAL_REVIEW_FORM,
  requiredFields,
  statusesValues,
} from "../consts/booksConsts.js";
import { computed, ref, watch } from "vue";
import { useQuery } from "@tanstack/vue-query";
const props = defineProps({
  bookKey: String,
  title: String,
  first_publish_year: Number,
  cover_i: [String, Number],
  authors: {
    type: Array,
    default: () => [],
  },
});

const isOpenModal = defineModel();
const formBookReview = ref({ ...INITIAL_REVIEW_FORM });

const { data: genresBook } = useQuery({
  queryKey: ["genres", () => props.bookKey],
  queryFn: () => apiBooks.getGenresByBook(props.bookKey),
  enabled: computed(() => !!props.bookKey && isOpenModal.value),
});

const buildReviewPayload = (formData, bookProps) => {
  return {
    id: crypto.randomUUID(),
    status: formData.status,
    format: formData.format,
    num_pages: Number(formData.num_pages),
    start_date: formData.start_date ? formData.start_date : null,
    finish_date: formData.finish_date ? formData.finish_date : null,
    is_reread: formData.is_reread,
    book: {
      key: bookProps.bookKey,
      title: bookProps.title,
      first_publish_year: bookProps.first_publish_year,
      cover_i: bookProps.cover_i,
      genres: genresBook.value ?? [],
      authors: bookProps.authors,
    },
    review: {
      id: crypto.randomUUID(),
      text_review: formData.text_review,
    },
  };
};

const sendBookReview = async () => {
  const isAnyRequiredEmpty = requiredFields.some(
    (field) => !formBookReview.value[field],
  );

  if (isAnyRequiredEmpty) {
    console.log("Faltan campos por llenar");
    return;
  }

  const dataToSend = buildReviewPayload(formBookReview.value, props);

  try {
    await api.post("/books/catalog", dataToSend);
    formBookReview.value = { ...INITIAL_REVIEW_FORM };
    isOpenModal.value = false;
  } catch (error) {
    console.error("Error en la peticion:", error.response?.data || error.message);
  }
};

watch(isOpenModal, (isOpen) => {
  if (!isOpen) {
    formBookReview.value = { ...INITIAL_REVIEW_FORM };
  }
});
</script>

<template>
  <Modal v-model="isOpenModal">
    <div class="mb-4 flex items-baseline gap-2 pr-8">
      <h3 class="text-xl font-bold leading-tight text-app-text">{{ props?.title }}</h3>
      <span class="shrink-0 text-base text-app-text-muted">
        {{ props?.first_publish_year }}
      </span>
    </div>

    <form @submit.prevent="sendBookReview">
      <div class="grid grid-cols-3 items-start gap-3">
        <Select
          class="col-span-1"
          v-model="formBookReview.status"
          :values="statusesValues"
          labelSelect="Estado"
        />
        <Select
          class="col-span-1"
          v-model="formBookReview.format"
          :values="formatsValues"
          labelSelect="Formato"
        />

        <div
          class="relative col-start-3 row-span-4 h-40 w-24 shrink-0 justify-self-end overflow-hidden rounded-md bg-app-surface-muted"
        >
          <img
            v-if="props?.cover_i"
            :src="apiBooks.getImageUrl(props.cover_i, 'M')"
            :alt="props?.title"
            class="absolute inset-0 h-full w-full rounded-md object-cover"
          />
          <div v-else class="flex h-full w-full items-center justify-center p-2 text-center text-xs text-app-text-subtle">
            Sin portada
          </div>
        </div>

        <label class="col-span-1 row-start-2 flex flex-col gap-1.5">
          <span class="text-sm font-medium text-app-text-muted">Fecha de inicio</span>
          <input v-model="formBookReview.start_date" type="date" class="input-base" />
        </label>

        <label class="col-span-1 row-start-2 flex flex-col gap-1.5">
          <span class="text-sm font-medium text-app-text-muted">Fecha de fin</span>
          <input v-model="formBookReview.finish_date" type="date" class="input-base" />
        </label>

        <label class="col-span-1 row-start-3 flex flex-col gap-1.5">
          <span class="text-sm font-medium text-app-text-muted">N. Paginas</span>
          <input v-model="formBookReview.num_pages" type="number" min="1" class="input-base" placeholder="0" />
        </label>

        <label class="col-span-1 row-start-3 flex cursor-pointer items-center gap-2 self-end pb-2">
          <input type="checkbox" class="h-4 w-4 accent-sky-600" v-model="formBookReview.is_reread" />
          <span class="text-sm text-app-text">Es relectura?</span>
        </label>

        <label class="col-span-2 row-start-4 flex flex-col gap-1.5">
          <span class="text-sm font-medium text-app-text-muted">Resena (opcional)</span>
          <textarea
            v-model="formBookReview.text_review"
            placeholder="Agrega una resena aqui..."
            class="input-base h-auto min-h-24 max-h-44 resize-y overflow-y-auto py-2"
            autocomplete="off"
          ></textarea>
        </label>

        <div class="col-span-2 mt-1">
          <button type="submit" class="btn-primary w-full">Guardar resena</button>
        </div>
      </div>
    </form>
  </Modal>
</template>
