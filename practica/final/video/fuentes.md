# Fuentes del video

Citas que respaldan cada bloque. La narración no las lee; quedan acá para poder rastrear cada afirmación hasta el material de la cátedra. Lo que no consta en el material cargado se marca como **Complemento del agente**.

## 11 · CAP, el náufrago y BASE

- Repartir datos en muchas máquinas como motivación de NoSQL: [T13, pp. 2–4, 8–10].
- Definiciones de consistencia, disponibilidad y tolerancia a particiones: [T13, pp. 14–16].
- Imposibilidad de garantizar las tres; lectura de CP, AP y CA (CA sin particionado): [T13, pp. 12, 17].
- Clasificación MySQL/PostgreSQL en CA, MongoDB/Redis en CP, Cassandra/DynamoDB en AP: [T13, p. 18] ([figura](../../../material/figuras/T13-p18-clasificacion-cap.png)). HBase, Memcache, Riak y CouchDB figuran en el gráfico pero no se muestran por estar fuera de lo dictado en 2026.
- Matices de Redis, DynamoDB y Neo4j: [T17, p. 40; T19, p. 36; T20, pp. 5, 23, 31; C06, p. 9], ver [dudas y conflictos](../../../wiki/dudas-y-conflictos.md#cap-de-neo4j-redis-y-dynamodb).
- Consigna del náufrago: [X02; X03], transcripta en [consignas](../consignas.md).
- Respuesta del inciso D (consistencia eventual como garantía de convergencia, con supuesto declarado) y supuesto del cambio de presidente en el B: **Complemento del agente**, según la decisión registrada en [dudas y conflictos](../../../wiki/dudas-y-conflictos.md#finales-reconstruidos-alcance-y-temas-fuera-del-material).
- BASE (Basically Available, Soft state, Eventual consistency) frente a ACID: [T13, pp. 19–20].
- El ejemplo de dos nodos con una escritura durante una partición es una ilustración propia de la lectura de CP y AP de [T13, p. 17].

## 12 · MongoDB

- Documento como campos y valores, con subdocumentos y arreglos; colección cuyos documentos pueden tener campos distintos: [T13, p. 26; T15, p. 23].
- Embeber o referenciar como la decisión clave del modelo: [T14, p. 2]. Embeber cuando los datos secundarios se ven en el contexto del principal, y recuperarlos en una sola operación: [T14, pp. 5, 9–12]. Referenciar cuando la duplicación no compensa, para N:M complejas y jerarquías grandes; las referencias exigen consultas de seguimiento y más viajes al servidor: [T14, p. 8]. Con crecimiento no acotado, evitar el arreglo que crece en el padre: [T14, pp. 18–20]. Tope de 16 MB por documento: [T14, p. 6].
- El pedido con `items` embebidos frente a identificadores es una ilustración propia, en la línea de las órdenes del ejercicio e-commerce, que embeben `items` y referencian productos por `ObjectId`: [P11, p. 1].
- Escritura atómica sobre el documento embebido: [T14, p. 5]. Datos del editor repetidos en cada libro al embeber: [T14, pp. 16–18].
- Que cada copia duplicada sea una escritura aparte y que la atomicidad entre documentos «no sea gratis»: **Complemento del agente**. MongoDB admite transacciones sobre varios documentos, pero hay que pedirlas explícitamente; ver [NoSQL y CAP](../../../wiki/temas/15-nosql-y-cap.md#base-y-acid) y [dudas y conflictos](../../../wiki/dudas-y-conflictos.md#nosql-generalizaciones-sobre-esquema-rendimiento-y-acid).
- Pipeline de agregación: `$match` y luego `$group` [T15, p. 31] ([figura](../../../material/figuras/T15-p31-pipeline-match-group.png)); `$sort` [T15, pp. 33–34]; `$lookup` como left outer join entre colecciones [T13, pp. 48–49; T14, pp. 21–24] ([figura](../../../material/figuras/T14-p23-lookup-orders-inventory.png)).
- Que `$lookup` sea «trabajo extra en cada consulta»: inferencia del agente a partir de que resolver referencias exige consultas adicionales [T14, p. 8]; la comparación de costo con leer un documento embebido es **Complemento del agente**.
- Replica set: primario y secundarios, escrituras en el primario, failover automático y alta disponibilidad: [C02, p. 1]. Elección de un nuevo primario: [T15, p. 43] ([figura](../../../material/figuras/T15-p43-eleccion-replica-set.png)).
- Sharding: cada shard guarda una parte de los datos según la shard key, `mongos` como router, escalabilidad horizontal: [C02, pp. 1–2; T13, pp. 30–31]. Fragmentación por rangos de valores: [T15, p. 44].
- MongoDB en CP: [T13, p. 18] ([figura](../../../material/figuras/T13-p18-clasificacion-cap.png)). Que mientras no hay primario no se acepten escrituras, y que esa espera sea la forma en que MongoDB elige consistencia («frenar antes que tener dos versiones del dato» o «dar un dato viejo»): **Complemento del agente**, siguiendo la recomendación de explicitar el escenario de partición de [replicación y sharding](../../../wiki/temas/19-mongodb-replicacion-y-sharding.md#relación-con-cap).
- Ficha del motor:
  - «Esquema flexible»: [T13, p. 26; T15, p. 23].
  - «Leer un objeto de una vez»: [T14, pp. 5, 12].
  - «Escala con sharding»: [T13, p. 30; C02, p. 1]. NoSQL conviene cuando el volumen crece rápido o hay picos de uso imprevistos: [T13, p. 28].
  - «Joins baratos» (resigna): las referencias exigen consultas de seguimiento [T14, p. 8] y el ensamble se hace con la etapa `$lookup` [T14, pp. 21–24]. Que eso equivalga a resignar joins baratos frente al modelo relacional: **Complemento del agente**.
  - «Consistencia de lo duplicado» (resigna): la duplicación al embeber [T14, pp. 8, 16–18]. Que las copias puedan quedar desparejas mientras se actualizan: **Complemento del agente**.
  - «Datos heterogéneos» (usalo): [T13, p. 26]. El caso de final de archivos XML sin relación entre sí, con un campo puntual que modificar, se responde con documentos: [X02, 1Jul2025, consigna 2; X04, consigna 1], transcripto en [consignas](../consignas.md) y resumido en [finales](../README.md#lo-que-más-pesa).
  - «Lo que se lee junto» (usalo): [T14, pp. 5, 9–12].
  - «Muchas relaciones N:M» (evitalo): T14 recomienda referencias para las N:M complejas [T14, p. 8], y con referencias se pierde la lectura en una sola operación. Que eso desaconseje el motor cuando dominan esas relaciones: **Complemento del agente**.
  - «Recorrer vínculos» (evitalo): el caso de final de sensores vinculados, con caminos más cortos, se resuelve con grafos [X04, consigna 4], resumido en [finales](../README.md#lo-que-más-pesa). Que MongoDB no convenga para ese acceso: **Complemento del agente**.
- Cierre: Cassandra como AP, disponible a cambio de consistencia eventual: [T13, p. 18; T16, p. 11]. La lectura de CP como «frenar» y de AP como «responder con un dato que puede ser viejo» sigue [T13, p. 17], como en el bloque 11.

## 13 · Cassandra

- Anillo peer-to-peer sin maestro y sin punto único de falla; los datos se reparten por un token calculado con una función hash: [T16, pp. 12, 23–25].
- Cualquier nodo puede ser coordinador; el coordinador determina qué nodos deben responder: [T16, pp. 12, 26, 37] ([figura](../../../material/figuras/T16-p25-coordinador-replicas.png)).
- Diseñar desde las consultas, minimizar las particiones leídas, sin joins ni subconsultas, datos desnormalizados: [T16, pp. 13, 16–19]. La práctica arma las tablas a partir de las consultas frecuentes y copia datos porque no hay joins: [P12, p. 2; P13, p. 1]. «Una tabla para cada consulta» es la forma corta de ese criterio (síntesis del agente).
- Partition key (filas de la misma partición, físicamente juntas) y clustering key (orden dentro de la partición): [T16, pp. 56, 64–66] ([figura](../../../material/figuras/T16-p65-particiones-clustering.png)).
- `PRIMARY KEY (sensor, fecha)`, las particiones `s3`, `s7`, `s9` y su reparto en el anillo son una ilustración propia sobre el modelo de [T16, p. 65], donde el ejemplo es `PRIMARY KEY (mes, nombre)`. El sensor retoma el caso de [X03, consigna 5].
- Escritura local: commit log para recuperar ante una caída, memtable en memoria, flush a una SSTable inmutable; las escrituras son «baratas»: [T16, pp. 30–33] ([figura](../../../material/figuras/T16-p31-escritura-local.png)).
- Lecturas más caras porque una partición puede estar en varias SSTables: [T16, pp. 33, 40].
- Borrado como marca (tombstone) que la compactación elimina después: [T16, pp. 38–39]. La compactación no garantiza una purga inmediata: ver [dudas y conflictos](../../../wiki/dudas-y-conflictos.md#cassandra-bloom-filters-compactación-y-expiración).
- Bloom filter: vector de bits y varias funciones hash; «NO» es definitivo y «TAL VEZ» obliga a comprobar; descarta SSTables sin encontrar el dato: [C04, pp. 1–7]. El vector y las posiciones 2, 4 y 8 de «Pedro» (con «Juan» en 2, 5 y 8) y el descarte de las SSTables 1, 2 y 4 son los de [C04, pp. 4–7] ([figura](../../../material/figuras/C04-p7-descartar-sstables.png)).
- Pregunta de la pausa («¿por qué es aceptable tener falsos positivos, pero no falsos negativos?»): [C04, p. 8]. La respuesta (un falso positivo cuesta una búsqueda de más; un falso negativo descartaría la SSTable que tiene el dato) es una conclusión del agente a partir del mecanismo de [C04, pp. 5–7], registrada así en la [wiki](../../../wiki/temas/21-cassandra-almacenamiento-y-bloom.md#vector-de-bits-y-hashes).
- Factor de replicación como cantidad de copias; el coordinador envía la escritura a todas las réplicas y el nivel de consistencia fija cuántas deben confirmar; se elige incluso por consulta: [T16, pp. 11, 36–37, 44–45, 59]. ONE, QUORUM y ALL: [T16, pp. 45–46; C05].
- Quórum como mayoría (dos de tres con RF = 3, en los puntos de la pantalla): la fórmula es de [T16, p. 45]; su lectura como `floor(N/2)+1` es una explicitación del agente registrada en [dudas y conflictos](../../../wiki/dudas-y-conflictos.md#cassandra-consistencia-disponibilidad-y-durabilidad).
- Lectura: dato completo desde una réplica (direct read), resúmenes de las demás (digest), gana el timestamp más reciente y las réplicas viejas se corrigen (read repair): [T16, pp. 41–43; C05]. Los horarios 10:00, 10:05 y 09:58 son los de [C05].
- **Complemento del agente (no consta en el material cargado):** desde Cassandra 4.0 se retiró el read repair en segundo plano que describen T16 y C05, y un digest distinto exige recuperar datos completos para reconciliar. Ver [dudas y conflictos](../../../wiki/dudas-y-conflictos.md#cassandra-digest-reparación-de-lectura-y-versiones).
- Cassandra en AP, con consistencia eventual y configurable por consulta: [T13, p. 18; T16, p. 11].
- «Más consistencia a costa de disponibilidad» y la regla ONE → disponibilidad, ALL → consistencia: inferencia del agente a partir de que el éxito depende de cuántas réplicas responden [T16, pp. 36, 41, 44]; ver [dudas y conflictos](../../../wiki/dudas-y-conflictos.md#cassandra-consistencia-disponibilidad-y-durabilidad).
- Ficha, «Gana»:
  - Escrituras masivas: escrituras baratas y escalado horizontal lineal [T16, pp. 11, 24, 32].
  - Sin punto único de falla: [T16, pp. 12, 23].
  - Consistencia ajustable: [T16, pp. 11, 44–45].
- Ficha, «Resigna»:
  - Consultas no previstas: no es ideal sin patrones de consulta definidos y los cambios de esquema son costosos [T16, pp. 6, 16, 19].
  - Joins y filtros libres: sin joins [T16, pp. 13, 19]; consultas sin la partition key completa rechazadas o con `ALLOW FILTERING` [T16, pp. 68, 70–71; P12, p. 2].
  - Datos duplicados: desnormalización [T16, pp. 13, 17; P12, p. 2].
- Ficha, «Usalo para»:
  - Series temporales: análisis del agente a partir del criterio de diseño por partición y clustering [T16, pp. 16, 56] y del caso de sensores de [X03, consigna 5], según [Lo que más pesa](../README.md#lo-que-más-pesa). La narración no afirma que Cassandra calcule el promedio histórico: T16 se contradice sobre las agregaciones [T16, pp. 6, 73]; ver [dudas y conflictos](../../../wiki/dudas-y-conflictos.md#cassandra-contradicción-sobre-agregaciones-y-recetas-cql).
  - Eventos a gran escala: «buena para registrar eventos (logs de aplicaciones)» y grandes volúmenes [T16, pp. 5, 17].
- Ficha, «Evitalo para»:
  - Consultas ad hoc: [T16, p. 6] (prototipos sin patrones de consulta definidos).
  - Transacciones: «sistemas que requieran transacciones ACID» [T16, p. 6].
- HBase figura junto a Cassandra en la taxonomía de [T13, p. 21] y no se muestra por estar fuera de lo dictado en 2026.

## 14 · Neo4j

- Grafo de propiedades (nodos, relaciones dirigidas con tipo, propiedades en nodos y en relaciones, labels): [T17, pp. 4–5, 17–18] ([figura](../../../material/figuras/T17-p17-modelo-grafo-propiedades.png)). La clase dice que los labels se asignan a nodos y relaciones; que cada relación tenga un único *tipo* y los labels sean de los nodos es **Complemento del agente**, ver [dudas y conflictos](../../../wiki/dudas-y-conflictos.md#neo4j-versiones-sintaxis-histórica-y-afirmaciones-generales). El par Ana–Malbec es una ilustración propia sobre el ejemplo de vinos de [T17, pp. 20–25].
- Patrón `(a)-[:LIKES]->(b)`: [T17, p. 9], verificado en la página renderizada. Nodos entre paréntesis y relaciones entre corchetes: [T17, pp. 18–20] ([anatomía del patrón](../../../material/figuras/T17-p18-anatomia-patron-cypher.png)).
- `MERGE` busca el patrón completo y, si no existe, lo crea: [C06, pp. 2, 4].
- Recorrer frente a join (un vecino está a un paso; el join combina valores en bloque y después filtra): [T17, p. 39]. Patty, Alice, Tom, Ahmed y Kofi como amigos y amigos de amigos: [T17, pp. 25–27]. Alcance de «los recorridos son baratos»: [dudas y conflictos](../../../wiki/dudas-y-conflictos.md#neo4j-versiones-sintaxis-histórica-y-afirmaciones-generales).
- Causal Clustering: primarios con Raft (líder y followers); secundarios como réplicas de lectura que no votan y replican en forma asíncrona: [C06, pp. 6–7] ([figura](../../../material/figuras/C06-p6-arquitectura-causal-clustering.png)).
- Una escritura entra por el líder y se confirma cuando la mayoría la recibió: [C06, p. 8]. Quórum de 2 sobre 3 y, sin mayoría, no se confirman escrituras: [C06, pp. 9, 12–13].
- Bookmarks, retraso de los secundarios y *Read Your Own Writes*: [C06, p. 10].
- CAP: las fuentes discrepan. Neo4j HA es AP [T17, p. 40]; Redis y Neo4j son CA porque no distribuyen datos [T19, p. 36]; el gráfico de cátedra no incluye a Neo4j [T13, p. 18]. Que el clúster con Raft «se incline a CP» es **análisis del agente** a partir de [C06, p. 9], registrado en [dudas y conflictos](../../../wiki/dudas-y-conflictos.md#cap-de-neo4j-redis-y-dynamodb).
- Consigna de Instagram y Twitter: [X03] (consigna 4 del 1Dic2025) y [X02] (consigna 3 del 1Jul2025), transcriptas en [consignas](../consignas.md).
- Respuesta: Neo4j no fragmenta subgrafos y HA replica el grafo completo [T17, p. 40]; no distribuye datos [T19, p. 36]; las escrituras pasan por el líder [C06, p. 8]; los secundarios escalan lecturas [C06, p. 6]; HA se recomienda para cargas de lectura [T17, p. 40]. Que a esa escala una máquina no alcanza y hay que repartir los datos aplica al caso la motivación general de [T13, pp. 2–4, 8–10]. Que partir un grafo corta relaciones, que cada salto entre máquinas se vuelve un viaje por la red y el «por eso» que liga esa idea con la falta de fragmentación son **Complemento del agente (no consta en el material cargado)**. El material describe Neo4j HA (3.4.9) y el clúster de C06; no se verificó si versiones recientes ofrecen alguna forma de fragmentación.
- Ficha del motor:
  - Gana: «Recorrer vínculos en pasos» [T17, p. 39]; «Agregar relaciones sin rediseñar» [T17, pp. 8, 39].
  - Resigna: «Escalar en horizontal», salvo las lecturas, y «Repartir el grafo» [T17, p. 40; T19, p. 36; C06, p. 6].
  - Usalo para: «Redes» [T17, p. 40]; «recomendaciones» es un rótulo del agente para el ejemplo de buscar en la propia red a alguien que ayude a aprender Neo4j [T17, pp. 12–13] (**Complemento del agente** como término). «Caminos más cortos»: `shortestPath` [T17, pp. 12–13, 36] y el caso de sensores vinculados [X04], ver [consignas](../consignas.md) y [lo que más pesa](../README.md#lo-que-más-pesa).
  - Evitalo para: «Datos sin vínculos» y «Escrituras masivas» son **análisis del agente** a partir de los casos de final de XML sin relación entre sí (documental) y de escritura masiva [X02; X03], y de que HA se recomienda para cargas de lectura [T17, p. 40] y las escrituras pasan por el líder [C06, p. 8].
- Redis como almacén en memoria, para el cierre: [T18, p. 9].

## 15 · Redis

- Clave-valor como tabla hash con acceso por clave primaria; operaciones PUT, GET y DEL: [T18, p. 2].
- El valor es un BLOB que la base guarda sin conocer su contenido: [T18, p. 3].
- Redis matiza el modelo: valores con estructura (cadenas, hashes, listas, conjuntos y conjuntos ordenados) y operaciones propias de cada tipo: [T18, p. 9; T19, pp. 1, 34–35]. Expiración de claves (TTL): [T18, p. 11; T19, p. 16].
- Todo en memoria: de ahí la velocidad y el límite de que los datos entren en la RAM: [T18, p. 9; T19, pp. 34–35].
- RDB (snapshots a intervalos; ante una falla se pierden los últimos minutos) frente a AOF (registro de cada escritura, reproducido al iniciar; con la política por defecto «por segundo» se pierde a lo sumo un segundo): [T18, pp. 17, 19–21].
- Replicación maestro-réplica, con réplicas que solo leen: [T18, pp. 15–16; T19, pp. 28–29]. Que el maestro confirme sin esperar a las réplicas (replicación asincrónica) es **Complemento del agente**, según [dudas y conflictos](../../../wiki/dudas-y-conflictos.md#cap-de-neo4j-redis-y-dynamodb) y la [documentación de replicación](https://redis.io/docs/latest/operate/oss_and_stack/management/replication/).
- `MULTI`/`EXEC`: los comandos se ejecutan en bloque, sin que otro cliente sea atendido en el medio, y sin rollback: [T18, pp. 12–14]. Ver la tensión entre «atómica» y «sin rollback» en [dudas y conflictos](../../../wiki/dudas-y-conflictos.md#redis-transacciones-persistencia-y-replicación).
- Sentinel: procesos que monitorean maestro y réplicas e inician la conmutación de una réplica a maestro; el quórum es la cantidad de Sentinels que deben coincidir; al menos 3 Sentinels para un quórum de 2: [T18, pp. 25–27]. Que además notifique fallas y funcione como proveedor de configuración (el cliente le pregunta dónde está el maestro actual) es **Complemento del agente**, según la [documentación de Sentinel](https://redis.io/docs/latest/operate/oss_and_stack/management/sentinel/).
- Consigna de Sentinel: [X02] (consigna 6 del 1Jul2025 y consigna 5 del 1Dic2023), transcripta en [consignas](../consignas.md). Veredictos: B verdadera y C falsa por [T18, pp. 26–27]; A verdadera es **Complemento del agente** (el material de cátedra no menciona el rol de proveedor de configuración; la respuesta de estudiante en X02 también la da por verdadera).
- CAP: CP en el gráfico de cátedra [T13, p. 18] ([figura](../../../material/figuras/T13-p18-clasificacion-cap.png)); CA en la clase práctica porque no fragmenta datos [T19, p. 36]. Ver [dudas y conflictos](../../../wiki/dudas-y-conflictos.md#cap-de-neo4j-redis-y-dynamodb).
- Ficha, gana: velocidad de memoria [T19, pp. 34–35]; estructuras con operaciones [T19, p. 35; T18, p. 11]; expiración [T18, p. 11; T19, p. 16].
- Ficha, resigna: datos limitados por la RAM [T19, p. 35]; consultas por valor [T18, p. 7]; durabilidad estricta [T18, p. 20; T19, p. 35].
- Ficha, usalo para: sesiones y carritos [T18, p. 6]; rankings y contadores [T19, pp. 6–7, 14]; caché [T18, p. 9].
- Ficha, evitalo para: relaciones entre datos y consultas por los valores dentro del campo valor [T18, p. 7].
- Caso del juego con `user_id` y `score` y escritura masiva: [X02; X04], transcripto en [consignas](../consignas.md); la tabla de posiciones de un juego masivo con conjuntos ordenados está en [T19, p. 14]. La respuesta «clave-valor en memoria» sigue la [resolución del repo](../README.md#lo-que-más-pesa).
- Cierre: DynamoDB como servicio NoSQL totalmente administrado que admite el modelo clave-valor: [T20, p. 4].
- La línea de tiempo RDB/AOF y los diagramas de replicación y de Sentinel son ilustraciones propias de [T18, pp. 15–27].

## 16 · DynamoDB

- Servicio totalmente administrado, que reparte datos y tráfico entre servidores y replica en varias zonas de disponibilidad: [T20, p. 4]. Se empieza sin instalar ni configurar nada: [T20, p. 32].
- *Cloud key/value store* con modelo «key-value plus»: [T20, p. 2]. Clasificado también como documental (DB-Engines) y con soporte de estructuras clave-valor y de documentos: [T20, pp. 3–4].
- Ítems con atributos, equivalentes a filas y columnas: [T20, pp. 4–5, 19]. Partition key obligatoria, que determina la distribución; sort key opcional, que ordena y habilita consultas por rango: [T20, p. 6] ([figura](../../../material/figuras/T20-p6-modelo-tabla.png)); hash key como clave de acceso y de partición, range key para búsquedas ordenadas: [T20, pp. 10, 14]. Clave simple (`ShoppingCart`) y compuesta (`MusicCollection`, `Books`): [T20, pp. 9, 14].
- Las particiones de `Usuarios` con varios emails y fechas son una ilustración propia de [T20, pp. 6, 14] sobre la tabla de la consigna.
- Query por partition key con condición de rango sobre la sort key: [T20, pp. 15–16]. Scan como `SELECT *` de la tabla entera: [T20, pp. 12–13]. Que la query sea barata y el scan caro: **Complemento del agente**, inferido de que la capacidad de lectura se cobra en unidades de 4 KB [T20, p. 23] y de que el scan recorre todos los ítems (`ScannedCount`) [T20, pp. 12–13, 15–16].
- LSI: misma partition key y otra sort key; no se puede modificar después de crear la tabla: [T20, pp. 17–19] ([figura](../../../material/figuras/T20-p19-sql-vs-dynamodb.png)). GSI: otra partition key, modificable después de creada la tabla: [T20, pp. 18–19]. Cada GSI suma almacenamiento y unidades de lectura y escritura a la factura: [T20, p. 20] ([figura](../../../material/figuras/T20-p20-ejemplo-gsi.png)). Los índices `Email + Edad` y `Nombre + Fecha` son ejemplos propios.
- Capacidad aprovisionada en RCU y WCU, ajustable: [T20, pp. 9, 22–23]. El modo **bajo demanda** es **Complemento del agente** (no consta en el material cargado); ver [dudas y conflictos](../../../wiki/dudas-y-conflictos.md#dynamodb-claves-índices-y-cambios-de-versión) y [modos de capacidad](https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/capacity-mode.html).
- Lecturas eventualmente consistentes o fuertemente consistentes; las fuertes cuestan alrededor del doble: [T20, p. 23]. Que la eventual sea la opción por defecto: **Complemento del agente**; ver [dudas y conflictos](../../../wiki/dudas-y-conflictos.md#cap-de-neo4j-redis-y-dynamodb) y [consistencia de lectura](https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/HowItWorks.ReadConsistency.html).
- AP según el gráfico de cátedra: [T13, p. 18]. Dynamo prioriza disponibilidad sobre consistencia: [T20, p. 5]; la guía visual ubica en AP a *Dynamo*, no a DynamoDB: [T20, p. 31]. La lectura de la etiqueta AP como herencia de Dynamo y el matiz de la lectura fuerte siguen la decisión de [dudas y conflictos](../../../wiki/dudas-y-conflictos.md#cap-de-neo4j-redis-y-dynamodb) (**Complemento del agente**).
- Forma de `put-item` con JSON tipado (`S` para texto, `N` para número, enviado como cadena): [T20, pp. 11–12, 14–15]. Forma de `query` con `--key-condition-expression` y `--expression-attribute-values`: [T20, pp. 15–16]. Consigna 2 del final del 1Dic2025: [X03], transcripta en [consignas](../consignas.md). Se omite `--endpoint-url http://localhost:8000`, que la clase agrega para DynamoDB Local: [T20, pp. 7–8].
- Ficha · gana: «Sin servidores que operar» [T20, pp. 4, 32]; «Escala por partition key» [T20, pp. 4, 6, 32]; «Consistencia a elección» [T20, p. 23].
- Ficha · resigna: «Consultas fuera de la clave» [T20, p. 32; T18, p. 7]; «Control del motor» [T20, p. 33]. «Joins»: **Complemento del agente**; el material no nombra los joins, pero dice que DynamoDB renuncia al poder de consulta relacional y no admite consultas de estilo SQL [T20, p. 32], y que el modelo clave-valor no conviene para operaciones que abarcan distintos conjuntos de datos [T18, p. 7].
- Ficha · usalo para: «Accesos por clave a escala» [T18, pp. 2–3, 6; T20, pp. 4, 32]; «Ingesta de sensores», el *pipeline* Kinesis → Lambda → `putItem` sobre `SensorData` [T20, pp. 20–28] ([figura](../../../material/figuras/T20-p29-pipeline-athena.png)).
- Ficha · evitalo para: «Consultas ad hoc y scans» [T20, pp. 12, 32]; los promedios del histórico de sensores se calculan con Athena sobre un volcado en S3, no en DynamoDB [T20, pp. 28–30] ([figura](../../../material/figuras/T20-p30-consultas-athena.png)). «Relaciones complejas» [T18, p. 7; T20, pp. 32–33].
- Cierre: la pregunta es el hilo narrativo del video, no una afirmación del material.

## 18 · Cómo elegir motor

- Elegir motor a partir de un caso como la consigna más frecuente de los finales, y los cuatro casos con su pista decisiva: [README de finales](../README.md#lo-que-más-pesa); enunciados en [consignas](../consignas.md) [X02, 1Jul2025 — consignas 2 y 4; X03, consigna 5; X04, consignas 1, 3 y 4].
- Final escrito, con respuestas breves que relacionan temas: [N-2026-12-04-anuncio-final](../../../notas/procesadas/2026-12-04-anuncio-final.md).
- Tabla comparativa, fila por fila:
  - Relacional: poder de consulta que resignan los NoSQL [T20, p. 32]; transacciones ACID [T11, pp. 16–17]; dificultades de escalabilidad que motivan NoSQL y escalado horizontal como respuesta [T13, pp. 3, 10].
  - MongoDB: documentos de una colección con campos diferentes [T13, p. 26]; el modelo embebido recupera datos relacionados en una operación [T14, p. 5]; las referencias exigen consultas de seguimiento [T14, p. 8] y embeber repite datos [T14, pp. 3, 8, 16].
  - Cassandra: escrituras «baratas» y lecturas más caras [T16, pp. 32–33]; consistencia configurable incluso por consulta [T16, p. 11]; modelado desde las consultas y poco apta si no se conocen los patrones de consulta [T16, pp. 6, 16, 19]; sin joins ni subconsultas [T16, p. 13].
  - Neo4j: recorrer un vínculo es un paso, sin joins [T17, p. 39]; agregar nodos y relaciones a un grafo existente [T17, p. 8]; HA replica el grafo completo y no fragmenta subgrafos [T17, p. 40]. Que eso impida escalar en horizontal es la lectura del [plan de estudio](../plan-de-estudio.md#cuadro-maestro) sobre esa debilidad.
  - Redis: velocidad, valores con estructura y operaciones propias, y durabilidad ajustable [T19, pp. 34–35]; expiración de datos (TTL) [T18, p. 11]; no admite datos mayores que la RAM y puede perder lo no persistido [T19, p. 35].
  - DynamoDB: *cloud key/value store* [T20, p. 2]; totalmente administrado, distribuye datos y tráfico automáticamente [T20, p. 4]; se empieza sin instalar ni configurar [T20, p. 32]; lecturas fuertes o eventuales [T20, p. 23]; resigna poder de consulta frente a una relacional [T20, p. 32]; consulta por partition key [T20, pp. 6, 14–16]; confianza en un sistema cuyo interior no se ve [T20, p. 33].
  - CAP: Relacional CA, MongoDB y Redis CP, Cassandra y DynamoDB AP según [T13, p. 18]; Neo4j no figura en ese gráfico y el material lo clasifica distinto según la arquitectura [T17, p. 40; T19, p. 36; C06, pp. 9–10], ver [dudas y conflictos](../../../wiki/dudas-y-conflictos.md#cap-de-neo4j-redis-y-dynamodb).
- La pista está en el acceso y no en el sustantivo; los dos casos de sensores como trampa: [README de finales](../README.md#lo-que-más-pesa). Clave-valor cuando todos los accesos son por clave [T18, pp. 2–3]; Redis supera las 100.000 escrituras `SET` por segundo según algunos benchmarks [T19, p. 4]; documentos con estructura propia [T13, p. 26]; grafos para encontrar relaciones [T17, p. 2]; familias de columnas para registrar eventos y calcular estadísticas [T16, p. 5].
- Caso de logística (X03, consigna 5): el material no tiene un motor que lo cubra entero. Hay un caso casi idéntico resuelto con DynamoDB, donde las agregaciones las hace Athena [T20, pp. 20–30]. El video da columnar como respuesta porque cumple AP, escalado horizontal y escritura masiva, y dice dónde se resuelve la consulta histórica: una partición por sensor, ordenada por tiempo. Ver [dudas y conflictos](../../../wiki/dudas-y-conflictos.md#finales-reconstruidos-alcance-y-temas-fuera-del-material). Que el promedio se calcule con un agregado nativo de CQL es **Complemento del agente** ([agregaciones en Cassandra](../../../wiki/dudas-y-conflictos.md#cassandra-contradicción-sobre-agregaciones-y-recetas-cql)) [T16, pp. 6, 73].
- Persistencia políglota: usar el motor más adecuado para cada necesidad [C01, pp. 4–6]; el TPO exige al menos dos motores NoSQL justificados por caso de uso [P19, pp. 1, 5]; Redis junto a un sistema de registro [T19, p. 36]. El reparto de FarmaRed (MongoDB como sistema de registro, Redis para el stock por lote) y la falta de una transacción que abarque a ambos son decisiones del grupo: [entregas](../../../entregas/README.md#tpo--farmared) y [persistencia políglota](../../../wiki/temas/07-persistencia-poliglota-y-docker.md#tpo-farmared-persistencia-políglota-aplicada).
- Cierre con el hilo del video («¿qué garantías estoy dispuesto a resignar para poder crecer?») y la plantilla de justificación (acceso → motor → qué resignás): **Complemento del agente**, como síntesis del diseño del video.
- Rótulos de la tabla que resumen con palabras propias: «consultas libres» (relacional), «evitar duplicados» (MongoDB), «escalar sin operar» y «control del motor» (DynamoDB). Cada uno se apoya en las citas de su fila.
