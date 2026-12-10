"""Valores compartidos entre servicios y esquemas del backend."""

statusesValues = ["read", "reading", "plan_to_read", "dropped"]

# Los tipos de medio de una tier list. Debe coincidir con el CheckConstraint
# de models/tierlist.py y con las rutas del frontend.
tierListMediaTypes = ("books", "movies", "animes", "series")

# Tiers iniciales creados automaticamente al crear una tier list.
# Colores inspirados en TierMaker (S rojo -> D verde).
DEFAULT_TIER_PRESETS = [
    {"label": "S", "color": "#FF7F7F", "rank": 0},
    {"label": "A", "color": "#FFBF7F", "rank": 1},
    {"label": "B", "color": "#FFDF7F", "rank": 2},
    {"label": "C", "color": "#FFFF7F", "rank": 3},
    {"label": "D", "color": "#BFFF7F", "rank": 4},
]
