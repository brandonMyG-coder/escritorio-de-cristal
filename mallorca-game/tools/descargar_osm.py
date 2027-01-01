"""Descarga de OpenStreetMap una zona de tools/zona.py (Overpass API).

  python tools/descargar_osm.py --contar   solo pregunta cuantos elementos hay
  python tools/descargar_osm.py            descarga y guarda en data/
  (--zona mallorca para la isla entera; por defecto, palma)

Datos: (c) OpenStreetMap contributors, licencia ODbL 1.0.
"""
import argparse
import gzip
import json
import sys
import time
from pathlib import Path

import requests

import zona

SERVIDORES = [
    "https://overpass-api.de/api/interpreter",
    "https://overpass.private.coffee/api/interpreter",
    "https://overpass.kumi.systems/api/interpreter",
]
DATA = Path(__file__).resolve().parent.parent / "data"
DESTINO = DATA / "palma_osm.json.gz"
LIMITE_MB = 50  # por encima de esto se para: hay que pedir permiso antes
CABECERAS = {"User-Agent": "osm-bbox-downloader/0.1"}

# Solo lo que usa el juego. Se evitan relaciones enormes (limites, rutas, bahias).
FILTROS = [
    'way["building"]', 'relation["building"]["type"="multipolygon"]',
    'way["building:part"]', 'relation["building:part"]["type"="multipolygon"]',
    'way["highway"]', 'node["highway"]',
    'way["area:highway"]',
    'way["railway"]',
    'way["natural"="coastline"]',
    'nwr["natural"~"^(water|wood|scrub|grassland|beach|sand|bare_rock|cliff|tree|tree_row|peak)$"]',
    'way["waterway"]',
    'wr["leisure"~"^(park|garden|pitch|playground|marina|swimming_pool|stadium)$"]',
    'wr["landuse"]',
    'wr["man_made"~"^(pier|breakwater|quay|groyne)$"]',
    'nwr["tourism"]', 'nwr["historic"]', 'nwr["amenity"]', 'nwr["shop"]',
    'nwr["place"~"^(square|suburb|quarter|neighbourhood)$"]',
    'way["barrier"~"^(wall|city_wall|retaining_wall|hedge)$"]',
]


def consulta(salida, nombre_zona="palma"):
    caja = ",".join(map(str, zona.ZONAS[nombre_zona]))
    lineas = "\n".join(f"  {f};" for f in FILTROS)
    return f"[out:json][timeout:180][bbox:{caja}];\n(\n{lineas}\n);\n{salida}"


def pedir(texto):
    """Prueba cada servidor hasta que uno responda bien; corta si pesa demasiado."""
    errores = []
    for url in SERVIDORES:
        try:
            with requests.post(url, data={"data": texto}, headers=CABECERAS,
                               timeout=240, stream=True) as r:
                r.raise_for_status()
                crudo = bytearray()
                for trozo in r.iter_content(1 << 16):
                    crudo += trozo
                    if len(crudo) > LIMITE_MB * 1_000_000:
                        sys.exit(f"Cortado: la descarga supera {LIMITE_MB} MB.")
            datos = json.loads(crudo)
            # Overpass avisa de fallos a medias en "remark" aunque responda 200.
            if "remark" in datos:
                raise ValueError(datos["remark"])
            return datos, len(crudo), url
        except (requests.RequestException, ValueError) as e:
            errores.append(f"{url}: {e}")
            time.sleep(2)
    sys.exit("Ningun servidor respondio:\n  " + "\n  ".join(errores))


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--contar", action="store_true")
    p.add_argument("--zona", choices=zona.ZONAS, default="palma")
    args = p.parse_args()
    destino = DATA / f"{args.zona}_osm.json.gz"
    if args.contar:
        datos, _, url = pedir(consulta("out count;", args.zona))
        print(url, datos["elements"][0]["tags"])
        return

    datos, peso, url = pedir(consulta("out body;\n>;\nout skel qt;", args.zona))
    if not datos["elements"]:
        sys.exit("La respuesta llego vacia: no se guarda nada.")
    destino.parent.mkdir(exist_ok=True)
    # mtime=0: el mismo contenido produce siempre el mismo archivo.
    destino.write_bytes(gzip.compress(
        json.dumps(datos, ensure_ascii=False, separators=(",", ":")).encode(), mtime=0))
    print(f"Servidor: {url}")
    print(f"Fecha de los datos: {datos['osm3s']['timestamp_osm_base']}")
    print(f"Descargado {peso / 1e6:.1f} MB; guardado {destino.stat().st_size / 1e6:.1f} MB en {destino}")


if __name__ == "__main__":
    main()
