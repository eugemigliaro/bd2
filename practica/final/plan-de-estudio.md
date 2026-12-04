# Cómo es el final y cómo encararlo

Fuente principal: el **anuncio oficial de la cátedra** del 2026-12-04 ([N-2026-12-04-anuncio-final](../../notas/procesadas/2026-12-04-anuncio-final.md)). Lo complementan las cuatro reconstrucciones de finales anteriores ([X02](../../material/externo/x02-finales-reconstruidos-2023-2025.docx), [X03](../../material/externo/x03-final-2025-12-01.docx), [X04](../../material/externo/x04-final-reconstruido-sin-fecha.md)), cuyas consignas están en [consignas.md](consignas.md) y cuya recurrencia está inventariada en el [README](README.md).

## Lo que dice la cátedra

El anuncio fija cinco cosas:

| Lo que dice | Qué implica |
|---|---|
| «escrito, **en papel**» | Sin consola ni autocompletado. Lo que se escriba sale de memoria, sintaxis incluida |
| «**más corto** que los parciales» | Confirma 5–6 consignas breves |
| «preguntas de **respuestas breves**» | No se premia el desarrollo extenso sino la idea clara |
| «que puedan **relacionar los temas** vistos durante la cursada» | Habilidad evaluada por sí misma, distinta de recordar cada tema aislado |
| «**no hay queries largas ni complejas**» | Nada de SQL extenso |
| «hace un **recorrido por todos los conceptos vistos**» | **Cobertura amplia de toda la cursada**, no solo de lo que más se repitió |

Los dos últimos puntos son los que mandan sobre la preparación, y conviene leerlos juntos: el examen barre todo el programa, pero sin profundidad de ejecución. Es ancho y poco profundo.

## Qué tipo de examen es

**Es un examen de criterio, de cobertura y de conexiones.** No de sintaxis ni de modelado.

Tres observaciones de las reconstrucciones, todas compatibles con el anuncio:

1. **En ninguno de los tres finales hay un ejercicio de SQL largo ni un DER.** Esto lo distingue del parcial, donde sí había consultas, vistas y modelado ([P14](../parcial/README.md)). Cuando aparece sintaxis, es un `put-item` y un `query` de DynamoDB: tres líneas, y ahora sabemos que van escritas a mano.
2. **Casi toda consigna pide justificar.** En los V/F el enunciado pide justificar **solo las falsas**.
3. **La consigna de criterio está siempre:** un caso de negocio con requisitos y la pregunta «qué base usarías y por qué».

### El banco de preguntas se reutiliza

Con cuatro finales a la vista, el patrón es claro: **las consignas se repiten casi textualmente entre años.** El caso del videojuego con `user_id` y `score` y el de los archivos XML heterogéneos aparecen con el mismo enunciado en dos finales distintos; el náufrago, palabra por palabra en tres. Hacer los cuatro completos es la práctica de mayor retorno que hay.

### Advertencia sobre la muestra

Las reconstrucciones muestran un examen muy cargado hacia NoSQL. **No conviene tomar eso como el reparto real.** Son muestras reconstruidas de memoria, y quien las escribió recordó mejor lo llamativo. El anuncio dice «todos los conceptos vistos», y es la fuente oficial. La mitad relacional de la materia —MER/DERE, derivación, vistas, integridad, SQL procedural, seguridad, transacciones, recovery— está dentro del alcance; X04 lo confirma con una consigna sobre cómo se reconoce una jerarquía excluyente en el esquema lógico derivado.

### Cuál final se parece más al tuyo

**El del 1Dic2025 (X03):** es el único de los cuatro que no toca ningún tema fuera del programa 2026. El del 1Dic2023 trae dos consignas de HBase y X04 una de PostGIS, de cursadas que sí los vieron.

## Los tres ejes que se repiten

Siguen siendo el núcleo de mayor retorno, aunque no agoten el examen.

### 1. CAP aplicado a una situación concreta

El **náufrago en la isla** apareció en los tres finales, con la misma redacción y los mismos cinco incisos. Evalúa si CAP se entendió como *trade-off operativo* o se memorizó como un dibujo de tres círculos: distinguir **partición** de **caída**, **disponibilidad** (responder algo) de **consistencia** (responder lo actualizado), y entender que la **consistencia eventual** es una garantía sobre la convergencia del sistema, no el hecho de haber recibido una actualización suelta.

### 2. Caso de negocio → taxonomía → motor

| Pista del enunciado | Hacia dónde empuja |
|---|---|
| Acceso por una clave a un valor simple | Clave-valor |
| Volumen altísimo de escrituras por segundo | Clave-valor en memoria, o columnar |
| Documentos heterogéneos sin relación entre sí | Documental |
| Relaciones como objeto de la consulta | Grafos |
| Series temporales con agregación histórica | Columnar |
| «Tolerante a particiones y altamente disponible» | AP: descarta los CP del gráfico de cátedra |
| «Escalar horizontalmente» | Descarta relacionales y Neo4j |
| Comparación exacta, sin rangos | Índice hash |

### 3. El límite fatal de cada motor

«Si Neo4j es ideal para relaciones, ¿por qué Instagram no lo usa?» apareció en dos de los tres. Es el arquetipo: **tomar la fortaleza declarada de un motor y pedir su contracara.** Para cada motor hay que tener lista una frase que diga por qué *no* se usa.

## Cuadro maestro

La única hoja que conviene memorizar de verdad.

| Motor | Taxonomía | CAP (según cátedra) | Unidad de consistencia | Fortaleza | Límite fatal |
|---|---|---|---|---|---|
| MySQL / PostgreSQL | Relacional | CA | Transacción (ACID) | Integridad, consultas ricas | No escala horizontalmente |
| MongoDB | Documental | CP | Documento | Esquema flexible, agregaciones | Sin joins baratos; consistencia entre documentos |
| Cassandra | Familias de columnas | AP | Fila, con nivel configurable por consulta | Escritura masiva, series temporales | Consultas atadas a la partition key; agregaciones limitadas |
| Redis | Clave-valor | CP | Clave | Latencia mínima, estructuras ricas | Acotado por RAM; replicación asincrónica |
| Neo4j | Grafos | CP (Raft) / AP (HA histórico) | Transacción | Recorrer relaciones profundas | **No fragmenta subgrafos: no escala a volumen masivo** |
| DynamoDB | Clave-valor «plus» | AP en el gráfico de cátedra | Ítem | Administrado, escala sin operar nada | Sin atomicidad entre ítems en el modelo base; costo |

Las divergencias sobre CAP de Neo4j, Redis y DynamoDB están en [dudas y conflictos](../../wiki/dudas-y-conflictos.md#cap-de-neo4j-redis-y-dynamodb): al responder, **citar el gráfico de cátedra y declarar la arquitectura supuesta**.

## Hilos transversales

El anuncio pide explícitamente **relacionar los temas**. Estos son los hilos que atraviesan la cursada; cada uno conecta la mitad relacional con la NoSQL y es material directo para una respuesta breve que impresione.

| Hilo | Cómo se recorre |
|---|---|
| **Durabilidad antes de confirmar** | WAL en PostgreSQL e InnoDB → commit log + memtable + SSTable en Cassandra → AOF y RDB en Redis. La misma idea: escribir el registro del cambio antes que el dato |
| **Descarte barato antes del costoso** | Índice antes del *full table scan* → filtro de Bloom en Cassandra → *bounding box* antes de la geometría exacta en PostGIS |
| **Unidad de atomicidad** | Transacción (relacional) → documento (MongoDB) → ítem (DynamoDB) → fila (Cassandra) → clave (Redis). Cuanto más chica la unidad, más escala y menos garantías cruzadas |
| **Consistencia como escala, no como interruptor** | ACID → niveles de aislamiento → niveles de consistencia por consulta en Cassandra → lecturas fuertes frente a eventuales en DynamoDB → BASE |
| **Desnormalizar para leer rápido** | Vista materializada → documento embebido en MongoDB → modelado por consulta en Cassandra → GSI en DynamoDB. Siempre el mismo precio: duplicación y riesgo de desactualización |
| **Repartir los datos** | Escalado vertical frente a horizontal → sharding en MongoDB → particionado por hash en Cassandra y DynamoDB → por qué Neo4j no puede |
| **Tipos de índice y qué pregunta responden** | B-tree (rangos) → hash (igualdad) → índices secundarios en Cassandra → LSI y GSI en DynamoDB |

## Prioridades de estudio

**Nivel 1 — Los tres ejes.** Lo que apareció en los tres finales: CAP y el náufrago, el cuadro maestro, por qué Neo4j no escala, Redis Sentinel y qué **no** hace (el *failover* lo inician los procesos, no un administrador).

**Nivel 2 — Barrido de toda la cursada.** Lo que el anuncio agrega: una pasada por cada unidad relacional, buscando la **idea central y su límite**, no el detalle de sintaxis. MER/DERE y derivación, vistas y actualizabilidad, integridad y restricciones, triggers y procedimientos, seguridad y privilegios, transacciones y concurrencia, recovery y WAL, planes de ejecución.

**Nivel 3 — Cada motor NoSQL, una ficha.** MongoDB (modelado, agregaciones, replicación y sharding), Cassandra (claves, consistencia, almacenamiento), Redis (estructuras, persistencia, Sentinel), DynamoDB (claves, LSI/GSI, capacidad).

**Nivel 4 — Los hilos transversales.** Se estudian al final, cuando las piezas ya están, porque son la conexión entre ellas.

**Fuera de alcance.** HBase y PostGIS **no se dictaron en 2026** y el anuncio dice «los conceptos vistos **durante la cursada**». Que aparezcan en finales viejos no los devuelve al temario: esos finales son de cursadas que sí los vieron. Al practicar, **saltear la consigna 5 de X04** (PostGIS) y las consignas 2 y 4 del 1Dic2023 (HBase). De HBase conviene igual poder ubicarlo en CP y recordar el versionado, por si aparece como opción en un multiple choice. PostGIS, ignorar. [HBase](../../wiki/temas/29-hbase.md) · [PostGIS](../../wiki/temas/30-postgis.md)

## Cronograma: 11 días hasta el 15/12/2026

Rehecho el 2026-12-04 tras el anuncio, con el final el **martes 15/12**. Quedan 11 jornadas (viernes 4 a lunes 14). Dos fines de semana adentro: 5–6 y 12–13.

Cuatro reglas:

1. **El simulacro va primero.** El diagnóstico del día 1 decide dónde se gasta el resto.
2. **Todo simulacro se hace en papel y a libro cerrado.** El examen es así.
3. **Tres simulacros espaciados**, no tres seguidos al final: días 1, 7 y 10.
4. **Las últimas 48 horas no entra material nuevo.**

| Día | Fecha | Foco | Entregable del día |
|---|---|---|---|
| 1 | vie 04/12 | **Diagnóstico.** Simulacro del 1Dic2025 en papel, 45 min. | Mapa de huecos; reordenar los días siguientes |
| 2 | sáb 05/12 | CAP y BASE, el náufrago inciso por inciso. **Construir** el cuadro maestro a mano. | Los cinco incisos justificados; el cuadro escrito |
| 3 | dom 06/12 | Neo4j (por qué no escala, Raft, bookmarks), Redis Sentinel, taxonomía y elección de motor. | «Por qué Instagram no usa Neo4j» cerrada |
| 4 | lun 07/12 | **Barrido relacional I:** MER/DERE, derivación a esquema lógico, vistas y vistas materializadas. | Una ficha por unidad: idea central y límite |
| 5 | mar 08/12 | **Barrido relacional II:** integridad y restricciones, SQL procedural, seguridad y privilegios. | Ídem |
| 6 | mié 09/12 | **Barrido relacional III:** transacciones, concurrencia, índices, planes, recovery y WAL. | Ídem |
| 7 | jue 10/12 | **Control.** Simulacro del 1Jul2025 en papel. | Comparación contra el día 1 |
| 8 | vie 11/12 | MongoDB y Cassandra: una ficha por motor. | Dos fichas |
| 9 | sáb 12/12 | Redis y DynamoDB. Escribir `put-item` y `query` **a mano**. | Dos fichas; las sentencias sin mirar |
| 10 | dom 13/12 | **Hilos transversales.** Simulacros del 1Dic2023 y de X04 en papel, salteando HBase y PostGIS. | Los siete hilos recorridos en voz alta |
| 11 | lun 14/12 | **Repaso liviano. Cero material nuevo.** Cuadro maestro, trampas, hilos. | Dormir bien |
| — | **mar 15/12** | **Final** | |

Si un día se cae, el orden de sacrificio es inverso al de prioridades: primero se recorta el día 9, después el 8, nunca los días 2 y 3 ni los simulacros. Si el tiempo diario es poco, los días 4 a 6 se pueden comprimir a dos: el barrido busca la idea central de cada unidad, no el dominio.

## Método

Lo que más rinde para este formato es **recuperación activa**, no releer las slides.

1. **Simulacro primero, estudio después.** Lo que salga mal marca dónde estudiar, y no al revés.
2. **Todo en papel.** Si la sintaxis no sale a mano, no sale en el examen.
3. **Justificar en voz alta.** Si la justificación no entra en dos oraciones, el tema no está cerrado — y el examen pide respuestas breves.
4. **Las falsas, por qué son falsas.** Entrenar el ojo para el término cambiado: «leer y escribir» donde va «leer», «el administrador» donde van «los procesos», «orden inverso» donde va «orden creciente».
5. **Una ficha por unidad en el barrido.** Idea central, para qué sirve, cuál es su límite. Tres renglones. Es el formato que pide un examen de respuestas breves.
6. **Preguntas de repaso del repo.** [wiki/repaso/preguntas.md](../../wiki/repaso/preguntas.md) no trae respuestas, a propósito. Pedir `tomame estas preguntas de a una`.
7. **Defender la elección contra un requisito a la vez.** Nombrar el motor sin recorrer los requisitos del enunciado es media respuesta.

## Trampas registradas

- **Consistencia eventual.** Haber recibido una actualización no la demuestra; es una garantía de convergencia. [dudas y conflictos](../../wiki/dudas-y-conflictos.md#finales-reconstruidos-alcance-y-temas-fuera-del-material)
- **DynamoDB y Dynamo (2007) no son lo mismo.** La etiqueta AP describe con precisión al Dynamo del paper, no al servicio actual. [dudas y conflictos](../../wiki/dudas-y-conflictos.md#cap-de-neo4j-redis-y-dynamodb)
- **La consistencia se elige en las lecturas.** No existe escritura eventualmente consistente.
- **`USING HASH` en MySQL depende del motor.** InnoDB usa B-tree. [dudas y conflictos](../../wiki/dudas-y-conflictos.md#índices-hash-y-motor-de-almacenamiento)
- **Las respuestas de X02 son de un estudiante**, no soluciones de cátedra. Contrastarlas con la wiki antes de darlas por buenas.
