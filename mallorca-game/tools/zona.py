"""Zona del mapa de la Fase 1 y conversion de coordenadas a metros del juego."""
from pyproj import Transformer

# Recuadro de Palma centro en grados (WGS84).
SUR, OESTE, NORTE, ESTE = 39.5530, 2.6160, 39.5790, 2.6580

# ETRS89 / UTM 31N: sistema oficial en metros para Baleares.
CRS_METROS = "EPSG:25831"
LADO_CHUNK_M = 200

# Lugares que el recuadro debe contener. Coordenadas APROXIMADAS: solo sirven
# para comprobar la zona, nunca para colocar objetos en el juego.
LUGARES = {
    "La Lonja": (39.5686, 2.6437),
    "Santa Catalina": (39.5730, 2.6325),
    "Paseo Maritimo": (39.5625, 2.6300),
    "Catedral": (39.5674, 2.6483),
    "Plaza Mayor": (39.5717, 2.6510),
    "Castillo de Bellver": (39.5637, 2.6193),
}

_a_utm = Transformer.from_crs("EPSG:4326", CRS_METROS, always_xy=True)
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
