# Consignas de los finales reconstruidos

Transcripción de los enunciados de [X02](../../material/externo/x02-finales-reconstruidos-2023-2025.docx), [X03](../../material/externo/x03-final-2025-12-01.docx) y [X04](../../material/externo/x04-final-reconstruido-sin-fecha.md). **Son reconstrucciones de memoria de estudiantes, no enunciados oficiales.** Las respuestas que X02 trae escritas quedan en la fuente y no se copian acá: la resolución propia va en [solucion.md](solucion.md).

---

## Final del 1Dic2025 [X03]

El documento aclara de entrada: «Como me las acuerdo…».

**1)** Decidir si las siguientes afirmaciones son verdaderas o falsas, y justificarlas en este último caso. Un náufrago se encuentra desde hace varios años en una isla desierta desconectado del mundo. Llega un barco con una persona, la persona se le acerca al náufrago y le pregunta quién es el presidente.

- A) El náufrago está particionado del mundo.
- B) El náufrago responde quién era el presidente hace 4 años, el náufrago es consistente.
- C) El náufrago responde quién era el presidente hace 4 años, el náufrago es disponible.
- D) Hace 2 años le llegó una botella con una notita de quien era el presidente, el náufrago es eventualmente consistente.
- E) Hace 2 años le llegó una botella con una notita de quien era el presidente, el náufrago es disponible.

**2)** Se tiene la tabla `Usuarios` en DynamoDB con partition key `Email`, sorted key `Fecha` (en `YYYY-MM-DD`) y atributos `Nombre` y `Edad`. Escribir las siguientes sentencias:

- A) Insertar el registro (Email: `juan@example.com`, Fecha: `2025-01-01`, Nombre: `Juan Pérez`, Edad: `35`).
- B) Obtener todos los usuarios cuyo Email sea `juan@example.com`.

**3)** Indicar si las siguientes afirmaciones relacionadas con concurrencia en bases de datos relacionales son verdaderas o falsas.

- A) El esquema de control de concurrencia de un DBMS controla la interacción entre las transacciones concurrentes para evitar que se destruya la consistencia de la base de datos.
- B) En el esquema secuencial de transacciones, una operación puede comenzar antes de que termine la anterior.
- C) Un *dirty read* ocurre cuando una transacción lee datos modificados por otra transacción que aún no ha sido confirmada.
- D) El objetivo del *shared lock* es que dos transacciones puedan leer y escribir concurrentemente un mismo dato.
- E) En el *timestamp ordering*, las transacciones se ejecutan en orden inverso al valor otorgado.

**4)** Si Neo4j parece ideal para el modelado de comunidades, ¿por qué aplicaciones como Instagram o Twitter no la usan?

**5)** Se quiere diseñar un sistema para una empresa multinacional de logística que tiene sensores en sus camiones y containers. Cada vehículo envía aproximadamente **2.000 datos por segundo**, con atributos de ubicación por GPS, temperatura y dos más que el documento no recuerda. Se requiere una base de datos **tolerante a particiones y altamente disponible**, que pueda **escalar horizontalmente**, y que permita **consultas históricas** como «la temperatura promedio de cada sensor en la última semana». Elegir una base de datos y justificar la elección.

---

## Final del 1Jul2025 [X02]

**1)** Se tienen muchos usuarios en una App que usa como base de datos MySQL. ¿Qué tipo de índice se debería usar para el `userID` para que se pueda acceder más rápido en el login?

**2)** Se quieren guardar archivos XML, donde ninguno está relacionado con el otro, y cada uno puede tener elementos distintos. ¿Qué taxonomía debería usarse?

- A) Columnar — B) Clave-Valor — C) Documentos — D) Grafos

**3)** Si Neo4j es fundamental para esquematizar relaciones, ¿por qué no es usado por X, LinkedIn, Instagram, Facebook y otras redes sociales?

**4)** Se tiene un videojuego con un `userID` y un `score`. Se prevén **1.000.000.000 de escrituras por segundo**. ¿Qué base de datos debería usarse?

**5)** El náufrago en la isla (idéntica a la consigna 1 del 1Dic2025, con los mismos cinco incisos).

**6)** Decidir si las siguientes afirmaciones son verdaderas o falsas, y justificarlas en este último caso. El documento aclara que es «cómo se lo acuerda».

- A) Redis Sentinel es un proveedor de configuración: le informa al usuario dónde está el nodo master.
- B) Redis Sentinel vigila el estado de los master nodes y slave nodes.
- C) Cuando un master node falla, el administrador de Redis Sentinel es el que inicia el proceso de *failover*.

---

## Final del 1Dic2023 [X02]

**1)** El náufrago en la isla (idéntica a las anteriores).

**2)** Seleccionar la opción correcta. ¿Qué base de datos da el versionado de sus datos?

- A) Cassandra y MongoDB — B) Mongo — C) HBase — D) Neo4j — E) Ninguna de las anteriores

**3)** Decidir si las siguientes afirmaciones son verdaderas o falsas, y justificarlas en este último caso.

- A) Una vista materializada de PostgreSQL brinda performance en comparación a la sentencia *select* con la que fue creada.
- B) Una vista materializada de PostgreSQL no brinda performance en comparación a la sentencia *select* con la que fue creada.
- C) Una vista materializada de PostgreSQL tiene sus datos puestos en disco y los busca en cada *select*.
- D) Una vista materializada de PostgreSQL, cuando se realiza un *select*, va a buscar los datos a la tabla de la que fue creada originalmente.

**4)** Seleccionar la opción correcta. ¿Cuál es la sentencia para crear la tabla `formas`? El documento aclara que los nombres de las *column family* son anecdóticos mientras las respuestas se adapten a ellos.

| — | Key | Column Family «colores» | Column Family «figura» |
|---|---|---|---|
| Row 1 | 1 | «Verde», «Rojo» | «Triángulo» |
| Row 2 | 2 | (contenido que no recuerda) | «Cuadrado» |

- A) `Create 'formas', 'colores', 'figura'`
- B) `Create 'formas', 'colores'`
- C) `Create 'formas', 'key', 'colores', 'figura'`
- D) `Create 'formas', 'key', 'colores'`

**5)** Redis Sentinel (idéntica a la consigna 6 del 1Jul2025, con los mismos tres incisos).

---

## Final sin fecha, de una cursada anterior [X04]

**No es del programa 2026.** La consigna 5 es de PostGIS, que no se dictó en 2026, así que este final viene de una cursada que sí lo vio. Las otras seis consignas siguen siendo representativas.

**1)** Marcar cuál DB era la mejor opción. Un sistema que soporte guardar **archivos XML sin relación entre sí**, y que permita **acceder a un campo específico del XML para modificarlo**. Opciones: grafos, documentos, clave-valor, familias de columnas.

**2)** Verdadero o falso.

- A) El escalamiento horizontal refiere a realizar mejoras en equipos de hardware existentes para agregar poder de cómputo.
- B) Las bases SQL son utilizadas cuando se requieren esquemas más estrictos y son ampliamente usadas por empresas comerciales.

**3)** Un juego a nivel mundial que almacena `user_id` y `score` de todos los usuarios, con **1.000.000 de escrituras por segundo**. ¿Qué base usarías? Desarrollar el motivo técnico.

**4)** Marcar cuál opción de DB era la mejor. Sensores distribuidos por Brasil donde **cada sensor está conectado con otro** y tiene etiquetas asociadas (id, location, etc.). Los clientes van a consultar **vínculos entre sensores, distancias y caminos más cortos** entre ellos. Opciones: documentos, grafos, clave-valor, familias de columnas.

**5)** Multiple choice de PostGIS. **Fuera del alcance del final de 2026.**

- A) El punto `POINT(-53.27, -35.12)` está en WTC *(probable transcripción de **WKT**, Well-Known Text)*. Verdadero o falso.
- B) ¿Qué comando se utiliza para obtener la coordenada x de una geometría? Opciones: `ST_X(geom)`, `getX(geom)`, regex, ninguna.
- C) ¿En qué sistema devuelve valores `ST_Distance(PointA, PointB)`? Opciones: grados, metros, kilómetros.
- D) ¿En qué sistema devuelve valores `ST_Distance(PointA::geography, PointB::geography)`? Opciones: grados, metros, kilómetros.

**6)** En un diagrama DER derivado a su esquema lógico, ¿cómo puede uno darse cuenta **a simple vista** de que existe una **jerarquía excluyente** entre dos entidades?

**7)** Dos comandos de DynamoDB sobre una tabla de `Clientes`:

- A) Insertar un nuevo cliente con sus detalles.
- B) Recuperar todos los clientes de **categoría gold**.
