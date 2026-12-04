# PostGIS: bases de datos espaciales

> **Tema de una cursada anterior.** Todo el contenido de esta página proviene de **X01**, los apuntes de un estudiante de la cursada **2Q 2025**, donde PostGIS era la Unidad 14 y última. No hay material de cátedra de PostGIS en este repositorio, no se dictó en la cursada 2026 y **ningún final reconstruido lo pregunta**. Es la página de menor prioridad de la wiki: queda como referencia conceptual. Ver [el registro](../dudas-y-conflictos.md#hbase-y-postgis-temas-sin-clase-oficial-en-el-material-cargado). [X01, Unidad 14]

## Qué es

PostGIS es la extensión espacial de código abierto más adoptada para PostgreSQL. Transforma una base relacional estándar en una **base de datos espacial**, habilitando el almacenamiento, la indexación y la manipulación de información geográfica y geométrica. Implementa los estándares del **Open Geospatial Consortium (OGC)** e introduce tipos nativos como `Geometry`, `Geography` y `Raster`, que van desde puntos y polígonos simples hasta modelos de elevación. [X01, Unidad 14]

La diferencia con guardar las coordenadas como pares de números sueltos es que PostGIS permite ejecutar el análisis **dentro del motor**, con SQL: distancias geodésicas, intersecciones de áreas, uniones espaciales y búsquedas de vecindad (*K-Nearest Neighbors*), todo optimizado con índices espaciales. [X01, Unidad 14]

Es el contraejemplo útil frente al resto de la materia: acá la respuesta a un requerimiento exótico **no** es cambiar de motor NoSQL, sino extender el relacional.

## `geometry` frente a `geography`

| Tipo | Sistema de coordenadas | Consecuencia |
|---|---|---|
| `geometry` | Plano euclidiano o cartesiano. | Las operaciones espaciales se hacen **estrictamente en las unidades del Sistema de Referencia Espacial (SRS)** de esa geometría. Si el plano está en grados, la distancia vuelve en **grados**, no en metros. |
| `geography` | Esférico, sobre el elipsoide terrestre. | Pensado para coordenadas geográficas reales. |

La trampa de examen está en `geometry`: pedir una distancia y recibirla en grados. [X01, Unidad 14]

La [jerarquía de tipos del OGC](../../material/figuras/X01-u14-tipos-geometry-ogc.png) sale de `Geometry` y se abre en cuatro ramas, donde los tipos en amarillo son abstractos y los azules, instanciables:

- `Point`
- `Curve` → `LineString`
- `Surface` → `Polygon`
- `GeomCollection` → `MultiPoint`, `MultiSurface` → `MultiPolygon`, y `MultiCurve` → `MultiLineString`

[X01, Unidad 14]

## Índices espaciales: R-Tree sobre GiST

Los índices tradicionales no sirven acá. Un **B-Tree** está diseñado para datos **unidimensionales**, que se pueden ordenar linealmente; los datos espaciales son **multidimensionales** y no tienen un «orden» natural simple. [X01, Unidad 14] Es el mismo razonamiento por el que un hash sirve solo para igualdad y un B-tree para rangos, llevado una dimensión más allá; ver [índices en seguridad y transacciones](13-seguridad-y-transacciones.md). [T11, pp. 31–38]

PostGIS usa **R-Tree implementado sobre GiST** (*Generalized Search Tree*, la infraestructura de índices extensibles de PostgreSQL). Funciona por **Bounding Box** (caja delimitadora):

1. **Aproximación.** En vez de indexar la geometría exacta y compleja —un polígono de un país puede tener miles de vértices—, el índice calcula y guarda el **rectángulo mínimo que la envuelve**.
2. **Jerarquía.** El R-Tree agrupa esos rectángulos dentro de rectángulos más grandes, de forma jerárquica.
3. **Búsqueda.** Ante una consulta («¿qué farmacias están en esta zona?»), el motor primero **descarta** todo lo que no se superpone a nivel de rectángulos, que es computacionalmente muy barato. Solo si las cajas se tocan pasa a verificar la geometría exacta y costosa.

Sin estos índices, cualquier consulta espacial obligaría a recorrer la tabla fila por fila (*full table scan*), lo que vuelve el sistema inusable con grandes volúmenes. [X01, Unidad 14]

Esa estrategia de dos fases —filtro barato aproximado y después verificación exacta— es la misma idea que el filtro de Bloom en Cassandra y HBase: descartar rápido lo que seguro no sirve. Ver [almacenamiento de Cassandra](21-cassandra-almacenamiento-y-bloom.md) y [HBase](29-hbase.md).
