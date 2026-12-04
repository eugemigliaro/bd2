# Finales

> **El final es el martes 15 de diciembre de 2026.** El cronograma de preparación, día por día, está en [plan-de-estudio.md](plan-de-estudio.md).
>
> **Lo que dijo la cátedra (2026-12-04).** El final es **escrito, en papel y más corto que los parciales**, con preguntas de **respuestas breves** que evalúan ideas conceptuales claras y la capacidad de **relacionar los temas** vistos; **no hay queries largas ni complejas** y **hace un recorrido por todos los conceptos vistos**. Transcripción completa en [N-2026-12-04-anuncio-final](../../notas/procesadas/2026-12-04-anuncio-final.md). Es la fuente oficial y prevalece sobre lo inferido de los finales viejos.

- Fuentes: [X02](../../material/externo/x02-finales-reconstruidos-2023-2025.docx) (finales del 1Jul2025 y del 1Dic2023), [X03](../../material/externo/x03-final-2025-12-01.docx) (final del 1Dic2025) y [X04](../../material/externo/x04-final-reconstruido-sin-fecha.md) (sin fecha, de una cursada anterior).
- **Los tres son reconstrucciones de memoria hechas por estudiantes, no enunciados oficiales de la cátedra.** X03 lo dice de entrada («Como me las acuerdo…») y X02 aclara en dos consignas que no recuerda la redacción exacta. Tratar las consignas como orientativas y las respuestas de X02 como de estudiante, no como solución oficial.
- Consignas transcriptas: [consignas.md](consignas.md).
- **Cómo es el final y cómo encararlo: [plan-de-estudio.md](plan-de-estudio.md)** — forma del examen, los tres ejes que se repiten, cuadro maestro de motores, prioridades y trampas.
- Resolución propia: [solucion.md](solucion.md) — vacío hasta que lo trabajemos.
- Vacíos y salvedades: [dudas y conflictos](../../wiki/dudas-y-conflictos.md#finales-reconstruidos-alcance-y-temas-fuera-del-material).

## Qué se repite

Cuatro finales. El dato más útil no es la tabla sino esto: **el banco de preguntas se reutiliza casi textualmente**. La consigna del videojuego con `user_id` y `score` aparece en el 1Jul2025 y en X04 con el mismo enunciado y distinto volumen de escrituras; la de los archivos XML sin relación entre sí, también en los dos. El náufrago aparece palabra por palabra en tres. Hacer los cuatro finales completos es, por lejos, la práctica de mayor retorno.

| Tema | 1Dic2023 | 1Jul2025 | 1Dic2025 | X04 | Dónde estudiarlo |
|---|---|---|---|---|---|
| **Elegir motor para un caso** | — | 2 y 4 | 5 | 1, 3 y 4 | [NoSQL y CAP](../../wiki/temas/15-nosql-y-cap.md), [persistencia políglota](../../wiki/temas/07-persistencia-poliglota-y-docker.md) |
| **Náufrago en la isla (CAP)** | 1 | 5 | 1 | — | [NoSQL y CAP](../../wiki/temas/15-nosql-y-cap.md) |
| **Sentencias de DynamoDB** | — | — | 2 | 7 | [DynamoDB](../../wiki/temas/27-dynamodb.md) |
| **Neo4j: límite y caso de uso** | — | 3 | 4 | 4 | [Neo4j](../../wiki/temas/23-neo4j-grafos-y-cypher.md), [clústeres y CAP](../../wiki/temas/24-neo4j-clusteres-y-cap.md) |
| Redis Sentinel (V/F) | 5 | 6 | — | — | [clave-valor y Redis](../../wiki/temas/25-clave-valor-y-redis.md) |
| Escalabilidad vertical frente a horizontal (V/F) | — | — | — | 2a | [NoSQL y CAP](../../wiki/temas/15-nosql-y-cap.md) |
| Cuándo conviene SQL (V/F) | — | — | — | 2b | [NoSQL y CAP](../../wiki/temas/15-nosql-y-cap.md) |
| Jerarquías en el esquema lógico derivado | — | — | — | 6 | [MER](../../wiki/temas/02-modelo-entidad-relacion.md), [derivación](../../wiki/temas/03-modelo-relacional-y-ddl.md) |
| Concurrencia y transacciones (V/F) | — | — | 3 | — | [seguridad y transacciones](../../wiki/temas/13-seguridad-y-transacciones.md) |
| Vistas materializadas (V/F) | 3 | — | — | — | [vistas](../../wiki/temas/09-vistas.md) |
| Índices hash frente a B-tree | — | 1 | — | — | [seguridad y transacciones](../../wiki/temas/13-seguridad-y-transacciones.md), [planes](../../wiki/temas/10-planes-de-ejecucion.md) |
| HBase — *no se dictó en 2026* | 2 y 4 | — | — | — | [HBase](../../wiki/temas/29-hbase.md) |
| PostGIS — *no se dictó en 2026* | — | — | — | 5 | [PostGIS](../../wiki/temas/30-postgis.md) |

### Lo que más pesa

**Elegir un motor a partir de un caso de negocio** es el tipo de consigna más frecuente de los cuatro: X04 dedica tres de sus siete consignas a eso. El patrón siempre es el mismo —el enunciado describe el acceso a los datos y el volumen, y hay que leer esas pistas—, pero el motor correcto cambia:

| Caso | Pista decisiva | Respuesta |
|---|---|---|
| XML heterogéneos, modificar un campo puntual | Documentos sin relación, acceso a un campo interno | Documental |
| `user_id` → `score`, millones de escrituras por segundo | Acceso por clave a un valor simple, escritura masiva | Clave-valor en memoria |
| Sensores vinculados, caminos más cortos | **La consulta es sobre los vínculos** | Grafos |
| Sensores de logística, promedio histórico por sensor | Serie temporal con agregación, AP y escalado horizontal | Columnar |

Los dos casos de sensores son la trampa más fina del conjunto: **el mismo sustantivo lleva a motores distintos** según qué se consulte. Si lo que importa son los vínculos y los caminos, es un grafo; si lo que importa es la serie temporal de mediciones, es columnar.

### Cuál final se parece más al tuyo

**El del 1Dic2025 (X03).** Es el único de los cuatro que no toca ningún tema fuera del programa 2026: no tiene HBase ni PostGIS. El del 1Dic2023 trae dos consignas de HBase y X04 una de PostGIS, ambos temas de cursadas que sí los vieron. Por eso X03 es el simulacro de diagnóstico.

## Forma del examen

- Cinco o seis consignas, cortas.
- Predominan dos formatos: **verdadero o falso con justificación** (solo de las falsas, según el enunciado) y **multiple choice**.
- Hay siempre al menos una consigna de **criterio**: un caso de negocio con requisitos (volumen, latencia, particionamiento, tipo de consulta) donde hay que **elegir un motor y justificar**. No se pide sintaxis sino argumento.
- La sintaxis, cuando aparece, es mínima: un `put-item` y un `query` de DynamoDB, un `create` de HBase. Nada de SQL largo.
- La teoría relacional (vistas, concurrencia, índices) sigue apareciendo: el final no es solo NoSQL.

## Cómo practicarlo

El agente trabaja en modo adaptativo: pedir **pista**, **resolución acompañada** o **solución completa**. Las respuestas que X02 trae escritas son de un estudiante y conviene contrastarlas con la wiki antes de darlas por buenas — hay al menos un punto donde la respuesta del náufrago pide matices, registrado en [dudas y conflictos](../../wiki/dudas-y-conflictos.md#finales-reconstruidos-alcance-y-temas-fuera-del-material).
