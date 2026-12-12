<script setup>
import { useMutation, useQuery, useQueryClient } from "@tanstack/vue-query";
import { computed } from "vue";
import { useRoute } from "vue-router";
import { apiBooks } from "../services/apiBook";
import { ArrowLeft, Trash } from "@lucide/vue";

const route = useRoute();
const queryClient = useQueryClient();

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
</script>

<template>
  <div class="dark:bg-black/90 w-full flex-1 p-4">
    <div class="mb-4 flex items-center gap-3">
      <router-link
        :to="{ name: 'Books Tierlist' }"
        class="inline-flex items-center gap-2 rounded-md border bg-gray-600 px-3 py-2 text-sm font-medium text-gray-700 transition-colors hover:bg-gray-100 dark:border-gray-700 dark:text-gray-200 dark:hover:bg-gray-800"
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
            <div
              class="invisible flex w-full items-center justify-center group-hover:visible"
            >
              <button
                type="button"
                class="flex h-6 w-6 cursor-pointer items-center justify-center rounded-full transition-colors hover:bg-black/10 disabled:cursor-not-allowed disabled:opacity-50"
                :style="{ color: getTierTextColor(tier.color || '#d1d5db') }"
                :disabled="isDeleteTierPending"
                @click="deleteTier(tier.id)"
                title="Eliminar tier"
              >
                <Trash :size="15" />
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
  </div>
</template>
