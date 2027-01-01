"""Zonas del mapa y conversion de coordenadas a metros del juego."""
from pyproj import Transformer

# Recuadros en grados (WGS84): sur, oeste, norte, este.
ZONAS = {
    "palma": (39.5530, 2.6160, 39.5790, 2.6580),     # Fase 1
    "mallorca": (39.2500, 2.3000, 39.9800, 3.5000),  # isla entera, con sa Dragonera
}
SUR, OESTE, NORTE, ESTE = ZONAS["palma"]

# ETRS89 / UTM 31N: sistema oficial en metros para Baleares.
CRS_METROS = "EPSG:25831"
LADO_CHUNK_M = 200

# Lugares de referencia, medidos sobre los datos de OpenStreetMap (lat, lon).
LUGARES = {
    "La Lonja": (39.56837, 2.64432),
    "Santa Catalina": (39.57137, 2.63749),
    "Catedral": (39.56747, 2.64832),
    "Plaza Mayor": (39.57139, 2.65175),
    "Castillo de Bellver": (39.56385, 2.61921),
    "Paseo Maritimo": (39.56482, 2.62846),
}

_a_utm = Transformer.from_crs("EPSG:4326", CRS_METROS, always_xy=True)
# Punto (0, 0) del juego. NO CAMBIAR: toda la isla se mide desde aqui, y asi las
# zonas nuevas encajan con Palma sin mover nada.
ORIGEN_E, ORIGEN_N = _a_utm.transform((OESTE + ESTE) / 2, (SUR + NORTE) / 2)


def a_metros(lon, lat):
    """Devuelve (x, y) en metros desde el centro del recuadro: x este, y norte."""
    e, n = _a_utm.transform(lon, lat)
    return e - ORIGEN_E, n - ORIGEN_N


def dentro(lat, lon):
    return SUR <= lat <= NORTE and OESTE <= lon <= ESTE


def medidas():
    """Ancho y alto aproximados del recuadro, en metros."""
    x0, y0 = a_metros(OESTE, SUR)
    x1, y1 = a_metros(ESTE, NORTE)
    return x1 - x0, y1 - y0


if __name__ == "__main__":
    ancho, alto = medidas()
    print(f"Recuadro: {ancho:.0f} x {alto:.0f} m = {ancho * alto / 1e6:.1f} km2")
    print(f"Chunks de {LADO_CHUNK_M} m: unos {round(ancho * alto / LADO_CHUNK_M ** 2)}")
    for nombre, (lat, lon) in LUGARES.items():
        print(f"  {'dentro' if dentro(lat, lon) else 'FUERA '}  {nombre}")
