// src/features/books/services/apiBook.js

import axios from "axios";
import { api } from "../../../api/axios";

const OPEN_LIBRARY_URL = "https://openlibrary.org";

// Instancia dedicada a la API externa de Open Library.
// No usa la instancia `api` para no enviar credenciales ni el token de la app.
const openLibraryApi = axios.create({
  baseURL: OPEN_LIBRARY_URL,
  headers: {
    Accept: "application/json",
  },
});

// Elimina parámetros vacíos para no enviar filtros sin valor al backend.
const cleanParams = (params) =>
  Object.fromEntries(
    Object.entries(params).filter(
      ([, value]) => value !== "" && value !== null && value !== undefined,
    ),
  );

export const apiBooks = {
  getTrendingBooks: async () => {
    const { data } = await openLibraryApi.get("/trending/now.json", {
      params: { limit: 12 },
    });

    return data?.works || [];
  },

  getImageUrl: (coverId, size = "M") => {
    return `https://covers.openlibrary.org/b/id/${coverId}-${size}.jpg`;
  },

  searchBooks: async (query, page = 1, limit = 12) => {
    if (!query || !query.trim()) return { data: [], totalPages: 0 };

    const { data } = await openLibraryApi.get("/search.json", {
      params: {
        q: query.trim(),
        page,
        limit,
      },
    });

    const totalBooks = data.numFound || 0;

    return {
      data: data?.docs || [],
      totalPages: Math.ceil(totalBooks / limit),
    };
  },

  getGenresByBook: async (bookKey) => {
    const { data } = await openLibraryApi.get(`${bookKey}.json`);

    if (!data.subjects) return [];

    return data.subjects.flatMap((subjectString) =>
      subjectString
        .split(",")
        .map((genre) => genre.trim())
        .filter(Boolean),
    );
  },

  getAllMyGenres: async () => {
    const { data } = await api.get("/genres");

    return data;
  },

  getMyCatalogLibraryBooks: async ({
    page = 1,
    limit = 12,
    search = "",
    genre_id = "",
    order_by = "",
  }) => {
    const { data } = await api.get("/books/library", {
      params: cleanParams({ page, limit, search, genre_id, order_by }),
    });

    return data;
  },

  getMyYears: async () => {
    const { data } = await api.get("/books/years");

    return data;
  },

  getMyMetrics: async ({
    year = "",
    status = "",
    start_date = "",
    end_date = "",
  }) => {
    const { data } = await api.get("/books/metrics", {
      params: cleanParams({ year, status, start_date, end_date }),
    });

    return data;
  },

  getMyTierLists: async (media_type = "") => {
    const { data } = await api.get("/tierlists", {
      params: cleanParams({ media_type }),
    });

    return data;
  },

  createNewTierList: async (newTierList) => {
    const { data } = await api.post("/tierlists", newTierList);

    return data;
  },

  getTierListById: async (tierlistId) => {
    const { data } = await api.get(`/tierlists/${tierlistId}`);

    return data;
  },

  updateTierList: async (tierlistId, payload) => {
    const { data } = await api.patch(`/tierlists/${tierlistId}`, payload);

    return data;
  },

  createTier: async (tierlistId, payload) => {
    const { data } = await api.post(`/tierlists/${tierlistId}/tiers`, payload);

    return data;
  },

  updateTier: async (tierlistId, tierId, payload) => {
    const { data } = await api.patch(
      `/tierlists/${tierlistId}/tiers/${tierId}`,
      payload,
    );

    return data;
  },

  deleteTier: async (tierlistId, tierId) => {
    const { data } = await api.delete(
      `/tierlists/${tierlistId}/tiers/${tierId}`,
    );

    return data;
  },

  reorderTiers: async (tierlistId, payload) => {
    const { data } = await api.put(
      `/tierlists/${tierlistId}/tiers/order`,
      payload,
    );

    return data;
  },

  updateTierListItems: async (tierlistId, payload) => {
    const { data } = await api.put(`/tierlists/${tierlistId}/items`, payload);

    return data;
  },

  deleteTierListItem: async (tierlistId, entryId) => {
    const { data } = await api.delete(
      `/tierlists/${tierlistId}/items/${entryId}`,
    );

    return data;
  },
};
