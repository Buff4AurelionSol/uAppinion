<script setup>
import { useQuery } from "@tanstack/vue-query";
import { computed, ref } from "vue";
import { useRoute } from "vue-router";
import { apiBooks } from "../services/apiBook";

const route = useRoute();
const tierlistId = computed(() => {
  const id = route.params.tierlistId;
  return Array.isArray(id) ? id[0] : id;
});

const {
  data: tierListDetail,
  isLoading,
  isError,
} = useQuery({
  queryKey: computed(() => ["bookTierListDetail", tierlistId.value]),
  queryFn: () => apiBooks.getTierListById(tierlistId.value),
  enabled: computed(() => Boolean(tierlistId.value)),
});

const booksTiers = ref([]);
</script>

<template>
  <div class="dark:bg-black/90 w-full flex-1 p-4">
    <section>
      <h2>Detalles de la tier list</h2>
      <p>{{ tierListDetail }}</p>
    </section>
  </div>
</template>
