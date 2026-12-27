import { ref, watch } from "vue";

const STORAGE_UNRANKED_PREFIX = "bookTierList:unranked:";

const normalizeBook = (book) => {
  if (!book || typeof book !== "object") return null;

  const key = typeof book.key === "string" ? book.key.trim() : "";
  const title = typeof book.title === "string" ? book.title.trim() : "";

  if (!key || !title) return null;

  return {
    key,
    title,
    first_publish_year: book.first_publish_year ?? null,
    cover_i: book.cover_i ?? null,
    authors: Array.isArray(book.authors)
      ? book.authors.filter(
          (author) => typeof author === "string" && author.trim(),
        )
      : [],
  };
};

const canUseStorage = () =>
  typeof window !== "undefined" && !!window.localStorage;

export const useUnrankedBooks = (tierListId) => {
  const unRankedBooks = ref([]);

  const getStorageKey = () =>
    tierListId.value ? `${STORAGE_UNRANKED_PREFIX}${tierListId.value}` : null;

  const load = () => {
    const storageKey = getStorageKey();
    if (!storageKey || !canUseStorage()) {
      unRankedBooks.value = [];
      return;
    }

    try {
      const bookParsed = JSON.parse(
        window.localStorage.getItem(storageKey) || "[]",
      );

      if (!Array.isArray(bookParsed)) {
        unRankedBooks.value = [];
        return;
      }

      const seen = new Set();

      unRankedBooks.value = bookParsed.map(normalizeBook).filter((book) => {
        if (!book || seen.has(book.key)) return false;
        seen.add(book.key);
        return true;
      });
    } catch {
      unRankedBooks.value = [];
    }
  };

  const persist = () => {
    const storageKey = getStorageKey();
    if (!storageKey || !canUseStorage()) return;

    try {
      window.localStorage.setItem(
        storageKey,
        JSON.stringify(unRankedBooks.value),
      );
    } catch (error) {
      console.error(
        "No se pudo guardar 'Sin clasificar' en localStorage:",
        error,
      );
    }
  };

  const addBook = (book) => {
    const normalized = normalizeBook(book);
    if (!normalized) return false;

    if (unRankedBooks.value.some((item) => item.key === normalized.key)) {
      return false;
    }
    unRankedBooks.value = [...unRankedBooks.value, normalized];
    persist();
    return true;
  };

  const removeBook = (key) => {
    unRankedBooks.value = unRankedBooks.value.filter(
      (item) => item.key !== key,
    );
    persist();
  };

  // Reemplaza el pool completo con los libros que quedan tras un drop exitoso.
  // Normaliza y deduplica igual que addBook, y solo guarda en localStorage.
  const replaceBooks = (books) => {
    const seen = new Set();
    unRankedBooks.value = (Array.isArray(books) ? books : [])
      .map(normalizeBook)
      .filter((book) => {
        if (!book || seen.has(book.key)) return false;
        seen.add(book.key);
        return true;
      });
    persist();
  };

  watch(tierListId, load, { immediate: true });

  return { unRankedBooks, addBook, removeBook, replaceBooks };
};
