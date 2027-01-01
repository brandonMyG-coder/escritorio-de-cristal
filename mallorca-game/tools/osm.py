"""Lee data/palma_osm.json.gz y lo convierte en geometrias en metros."""
import gzip
import json
from collections import namedtuple

from shapely import make_valid
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import linemerge, polygonize, unary_union

import zona

Objeto = namedtuple("Objeto", "id tags geom")


def _solo_areas(geom):
    """make_valid puede devolver lineas sueltas: se queda solo con los poligonos."""
    partes = getattr(geom, "geoms", [geom])
    return unary_union([p for p in partes if p.geom_type in ("Polygon", "MultiPolygon")])


class Mapa:
    def __init__(self, ruta):
        self.datos = json.loads(gzip.open(ruta).read())
        # "out body" y "out skel" pueden repetir un elemento sin etiquetas: se fusionan.
        self.nodos, self.vias, self.relaciones = {}, {}, {}
        sitio = {"node": self.nodos, "way": self.vias, "relation": self.relaciones}
        for e in self.datos["elements"]:
            sitio[e["type"]].setdefault(e["id"], {}).update(e)
        self.xy = {i: zona.a_metros(n["lon"], n["lat"]) for i, n in self.nodos.items()}

    def linea(self, via):
        puntos = [self.xy[n] for n in via.get("nodes", []) if n in self.xy]
        return LineString(puntos) if len(puntos) > 1 else None

    def puntos(self, clave):
        return [Objeto(f"n{i}", n["tags"], Point(self.xy[i]))
                for i, n in self.nodos.items() if clave in n.get("tags", {})]

    def lineas(self, clave):
        r = [Objeto(f"w{i}", v["tags"], self.linea(v))
             for i, v in self.vias.items() if clave in v.get("tags", {})]
        return [o for o in r if o.geom is not None]

    def areas(self, clave):
        """Poligonos con esa etiqueta: vias cerradas y multipoligonos (con huecos)."""
        r = []
        for i, v in self.vias.items():
            n = v.get("nodes", [])
            if clave in v.get("tags", {}) and len(n) > 3 and n[0] == n[-1]:
                r.append(Objeto(f"w{i}", v["tags"], make_valid(Polygon(self.linea(v)))))
        for i, rel in self.relaciones.items():
            tags = rel.get("tags", {})
            if clave not in tags or tags.get("type") != "multipolygon":
                continue
            anillos = {"inner": [], "outer": []}
            for m in rel["members"]:
                via = self.vias.get(m["ref"]) if m["type"] == "way" else None
                linea = self.linea(via) if via else None
                if linea is not None:
                    anillos["inner" if m["role"] == "inner" else "outer"].append(linea)
            fuera, dentro = (unary_union([make_valid(Polygon(p.exterior)) for p in
                             polygonize(unary_union(anillos[k]))]) for k in ("outer", "inner"))
            r.append(Objeto(f"r{i}", tags, fuera.difference(dentro)))
        r = [Objeto(o.id, o.tags, _solo_areas(o.geom)) for o in r]
        return [o for o in r if not o.geom.is_empty]

    def mar(self):
        """Mar dentro del recuadro. En OSM la costa se dibuja con el agua a la derecha."""
        ancho, alto = zona.medidas()
        marco = box(-ancho / 2, -alto / 2, ancho / 2, alto / 2)
        costas = [o.geom for o in self.lineas("natural") if o.tags["natural"] == "coastline"]
        if not costas:
            return Polygon()
        unida = linemerge(costas) if len(costas) > 1 else costas[0]
        tramos = [g for c in getattr(unida, "geoms", [unida])
                  for g in getattr(c.intersection(marco), "geoms", [c.intersection(marco)])
                  if g.geom_type == "LineString" and g.length > 0]
        mar = []
        for cara in polygonize(unary_union([marco.boundary, *tramos])):
            votos = 0.0
            for t in tramos:
                for a, b in zip(t.coords, t.coords[1:]):
                    largo = LineString([a, b]).length
                    if largo < 0.05:
                        continue
                    # Punto a 1 cm a la derecha del centro del segmento.
                    px = (a[0] + b[0]) / 2 + (b[1] - a[1]) / largo * 0.01
                    py = (a[1] + b[1]) / 2 - (b[0] - a[0]) / largo * 0.01
                    qx, qy = a[0] + b[0] - px, a[1] + b[1] - py
                    if cara.contains(Point(px, py)):
                        votos += largo
                    elif cara.contains(Point(qx, qy)):
                        votos -= largo
            if votos > 0:
                mar.append(cara)
        return unary_union(mar)
