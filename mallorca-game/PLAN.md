# Plan del juego

## Objetivo final
Mallorca entera en mundo abierto: todos los pueblos, las carreteras, la Serra de Tramuntana
y los locales y sitios que figuren en OpenStreetMap. Referencia de estilo de juego:
GTA IV, V y VI. 3D low-poly cartoon, humor negro, con historia, sin online.

- **Vehiculos:** muchos tipos (coches, motos, furgonetas, autobuses, barcos...).
- **Personajes:** iconicos y con mucha personalidad, con sabor mallorquin.
- **Originales nuestros:** nada de personajes, coches, logos ni nombres de Rockstar, ni
  marcas reales. Los locales reales de OSM sirven para saber donde hay un bar o una tienda;
  los rotulos del juego llevaran nombres inventados.

## Orden de trabajo
1. **Fase 1, Palma centro.** Pieza de prueba: los 12 pasos del documento inicial.
2. **Fase 2, la isla por zonas.** Resto de Palma, Tramuntana, Raiguer, Pla, Llevant, Migjorn.
   Todas usan el mismo generador y el mismo punto (0, 0), asi que encajan entre si.

## Estado de la Fase 1
- [ ] Paso 1. Entorno: Python y librerias listos; falta Godot 4.
- [x] Paso 2. Datos de OSM de Palma centro en `data/` (falta anadir las tiendas).
- [ ] Pasos 3 a 12.

## Lo que ya sabemos de los datos
- CONFIRMADO: 7.617 edificios y 287 km de calles y caminos en Palma centro (10,4 km2).
- CONFIRMADO: solo 69 edificios (1 %) traen altura o numero de plantas en OSM.
  Hay que decidir de donde sacar el resto antes del Paso 4.
- INFERIDO: a decenas de km del punto (0, 0) Godot pierde precision y las cosas pueden
  temblar. Solucion prevista para la Fase 2: recolocar el mundo alrededor del jugador.
