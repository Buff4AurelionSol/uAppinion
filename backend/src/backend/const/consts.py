"""Valores compartidos entre servicios y esquemas del backend."""

statusesValues = ["read", "reading", "plan_to_read", "dropped"]

# Los tipos de medio de una tier list. Debe coincidir con el CheckConstraint
# de models/tierlist.py y con las rutas del frontend.
tierListMediaTypes = ("books", "movies", "animes", "series")

DEFAULT_TIER_LABEL = "Sin clasificar"
