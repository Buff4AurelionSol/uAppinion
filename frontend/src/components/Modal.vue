<script setup>
import { ref, watchEffect } from "vue";

const isOpen = defineModel({ type: Boolean, default: false });
const modalRef = ref(null);

watchEffect(() => {
  if (!modalRef.value) return;
  if (isOpen.value) {
    modalRef.value.showModal();
  } else {
    modalRef.value.close();
  }
});

const closeModal = () => {
  isOpen.value = false;
};

const closeBackdropclick = (e) => {
  if (e.target === modalRef.value) {
    closeModal();
  }
};
</script>

<template>
  <dialog
    ref="modalRef"
    class="m-auto w-full max-w-lg rounded-lg border border-app-border bg-app-surface p-0 text-app-text shadow-xl backdrop:bg-black/50"
    @close="closeModal"
    @click="closeBackdropclick"
  >
    <div class="relative p-6 sm:p-8" @click="(e) => e.stopPropagation()">
      <button
        type="button"
        class="absolute right-4 top-4 inline-flex h-8 w-8 items-center justify-center rounded-md bg-app-surface-muted text-app-text-muted transition-colors hover:text-app-text"
        @click="closeModal"
        aria-label="Cerrar"
        title="Cerrar"
      >
        X
      </button>
      <slot> </slot>
    </div>
  </dialog>
</template>
