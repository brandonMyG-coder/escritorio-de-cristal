"""Dibuja un mapa 2D de los datos descargados y cuenta lo que hay.

  python tools/vista_previa.py [entrada.json.gz] [salida.png]
"""
import sys
from collections import Counter
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont
from shapely.geometry import Point

import zona
from descargar_osm import DESTINO
from osm import Mapa

ESCALA = 0.6  # pixeles por metro
ANCHO_CALLE = {"motorway": 14, "trunk": 14, "primary": 12, "secondary": 10, "tertiary": 9,
               "residential": 6, "living_street": 6, "unclassified": 6, "pedestrian": 5}
VERDES = {"park", "garden", "wood", "scrub", "grassland", "grass", "forest"}


def main():
    entrada = Path(sys.argv[1]) if len(sys.argv) > 1 else DESTINO
    salida = Path(sys.argv[2]) if len(sys.argv) > 2 else DESTINO.parent / "vista_previa.png"
    mapa = Mapa(entrada)
    ancho, alto = zona.medidas()
    img = Image.new("RGB", (round(ancho * ESCALA), round(alto * ESCALA)), "#f3ead9")
    d = ImageDraw.Draw(img)

    def px(p):
        return ((p[0] + ancho / 2) * ESCALA, (alto / 2 - p[1]) * ESCALA)

    def pintar(geom, color):
        for p in getattr(geom, "geoms", [geom]):
            if p.is_empty:
                continue
            # Los huecos se pintan en una mascara para no tapar lo de debajo.
            masc = Image.new("1", img.size)
            dm = ImageDraw.Draw(masc)
            dm.polygon([px(c) for c in p.exterior.coords], fill=1)
            for h in p.interiors:
                dm.polygon([px(c) for c in h.coords], fill=0)
            img.paste(color, mask=masc) if p.interiors else d.polygon(
                [px(c) for c in p.exterior.coords], fill=color)

    mar, edificios, calles = mapa.mar(), mapa.areas("building"), mapa.lineas("highway")
    for clave in ("landuse", "natural", "leisure"):
        for o in mapa.areas(clave):
            if o.tags[clave] in VERDES:
                pintar(o.geom, "#b5cc8e")
    pintar(mar, "#5aa9c9")
    for o in mapa.areas("natural"):
        if o.tags["natural"] == "water":
            pintar(o.geom, "#5aa9c9")
    for o in mapa.areas("man_made"):
        pintar(o.geom, "#d9d0c0")
    for o in calles:
        w = ANCHO_CALLE.get(o.tags["highway"].removesuffix("_link"), 2)
        d.line([px(c) for c in o.geom.coords], fill="#ffffff" if w > 2 else "#dcc9a8",
               width=max(1, round(w * ESCALA)), joint="curve")
    for o in edificios:
        pintar(o.geom, "#c8704a")
    letra = ImageFont.load_default(22)
    for nombre, (lat, lon) in zona.LUGARES.items():
        x, y = px(zona.a_metros(lon, lat))
        d.ellipse([x - 5, y - 5, x + 5, y + 5], fill="#111111")
        d.text((x + 9, y - 13), nombre, fill="#111111", font=letra,
               stroke_width=3, stroke_fill="#ffffff")
    d.text((10, img.height - 32), "© OpenStreetMap contributors (ODbL)", fill="#111111",
           font=letra, stroke_width=3, stroke_fill="#ffffff")
    img.save(salida)

    n = len(edificios)
    con_altura = sum("height" in o.tags or "building:levels" in o.tags for o in edificios)
    print(f"Edificios: {n}; con altura o plantas en OSM: {con_altura} ({100 * con_altura / max(n, 1):.0f} %)")
    print(f"Calles: {len(calles)} tramos, {sum(o.geom.length for o in calles) / 1000:.0f} km")
    print("  por tipo:", Counter(o.tags["highway"] for o in calles).most_common(8))
    print(f"Arboles sueltos: {sum(o.tags['natural'] == 'tree' for o in mapa.puntos('natural'))}")
    print(f"Mar: {mar.area / 1e6:.2f} km2 de {ancho * alto / 1e6:.1f}")
    secos = [k for k, (lat, lon) in zona.LUGARES.items()
             if mar.contains(Point(zona.a_metros(lon, lat)))]
    print("Lugares que caen en el mar:", secos or "ninguno")
    print("Imagen:", salida)


if __name__ == "__main__":
    main()
