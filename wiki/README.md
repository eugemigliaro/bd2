# Índice de la wiki

Esta es la puerta de entrada al conocimiento curado. Cada afirmación importante remite a una fuente oficial mediante el [catálogo](../material/catalogo.tsv). El texto extraído sirve para buscar; los PDFs siguen siendo la autoridad cuando una página contiene diagramas.

## Ruta sugerida

1. [Introducción a SGBD](temas/01-introduccion-sgbd.md)
2. [Modelo de entidades y relaciones](temas/02-modelo-entidad-relacion.md)
3. [Derivación al modelo relacional y DDL](temas/03-modelo-relacional-y-ddl.md)
4. [Alteración de tablas y DML](temas/04-alteracion-y-dml.md)
5. [Consultas SQL](temas/05-consultas-sql.md)
6. [Nulos y lógica trivaluada](temas/06-nulos-y-logica-trivaluada.md)
7. [Persistencia políglota, Docker y entorno](temas/07-persistencia-poliglota-y-docker.md)
8. [Dialectos SQL presentes en el material](temas/08-dialectos-sql.md)
9. [Vistas](temas/09-vistas.md)
10. [Planes de ejecución](temas/10-planes-de-ejecucion.md)
11. [Integridad y restricciones](temas/11-integridad-y-restricciones.md)
12. [SQL procedural](temas/12-sql-procedural.md)
13. [Seguridad y transacciones](temas/13-seguridad-y-transacciones.md)
14. [Recovery y WAL](temas/14-recovery-y-wal.md)
15. [NoSQL, escalabilidad y CAP](temas/15-nosql-y-cap.md)
16. [MongoDB: modelado documental](temas/16-mongodb-modelado.md)
17. [MongoDB: consultas, CRUD e índices](temas/17-mongodb-consultas-y-crud.md)
18. [MongoDB: agregaciones, vistas y MapReduce](temas/18-mongodb-agregaciones-y-vistas.md)
19. [MongoDB: replicación y sharding](temas/19-mongodb-replicacion-y-sharding.md)
20. [Cassandra: modelado y CQL](temas/20-cassandra-modelado-y-cql.md)
21. [Cassandra: almacenamiento y Bloom filters](temas/21-cassandra-almacenamiento-y-bloom.md)
22. [Cassandra: replicación, consistencia y DIGEST](temas/22-cassandra-consistencia-y-digest.md)
23. [Neo4j: grafos y Cypher](temas/23-neo4j-grafos-y-cypher.md)
24. [Neo4j: clústeres, Raft y CAP](temas/24-neo4j-clusteres-y-cap.md)
25. [Bases clave-valor y Redis: arquitectura](temas/25-clave-valor-y-redis.md)
26. [Redis: comandos y estructuras de datos](temas/26-redis-comandos-y-estructuras.md)
27. [Amazon DynamoDB](temas/27-dynamodb.md)
28. [TPO FarmaRed: consigna](temas/28-tpo-farmared.md)
29. [HBase y el ecosistema Hadoop](temas/29-hbase.md)
30. [PostGIS: bases de datos espaciales](temas/30-postgis.md)

## Referencias rápidas

- [Glosario](glosario.md)
- [Dudas y conflictos detectados](dudas-y-conflictos.md)
- [Preguntas de repaso](repaso/preguntas.md)
- [Finales reconstruidos](../practica/final/README.md): consignas, temas recurrentes y forma del examen
- [Cómo es el final y cómo encararlo](../practica/final/plan-de-estudio.md): anuncio de la cátedra, ejes, cuadro maestro, hilos transversales, cronograma y trampas
- [Anuncio de la cátedra sobre el final](../notas/procesadas/2026-12-04-anuncio-final.md) (2026-12-04): escrito, en papel, respuestas breves, recorrido por todos los conceptos
- [Guías prácticas](../practica/README.md)
- [Entregas del grupo](../entregas/README.md)
- [Esquema de películas](../material/figuras/P03-p1-esquema-peliculas.png)
- [Esquema de envíos del TP 4](../material/figuras/P04-p1-esquema-envios.png)
- [Esquemas del TP 6](../material/figuras/README.md)
- [Esquemas del TP 8](../material/figuras/README.md)
- [Datos de bandas del TP 9](../material/figuras/P10A-p7-datos-bandas.png)
- [DER del e-commerce del TP 10](../material/figuras/P13-p2-der-ecommerce.png)
- [Incorporación de NoSQL/MongoDB](../material/incorporaciones/2026-10-02-nosql-mongodb.md)
- [Incorporación de Cassandra](../material/incorporaciones/2026-10-02-cassandra.md)
- [Incorporación del TP 10, parte II](../material/incorporaciones/2026-10-13-cassandra-tp10-parte-2.md)
- [Ejercicios tipo parcial](../practica/parcial/README.md) y su [incorporación](../material/incorporaciones/2026-10-13-ejercicios-parcial.md)
- [Claves, consistencia y Bloom filters: figuras](../material/figuras/README.md)
- [Mecanismo DIGEST de cátedra](../material/catedra/teoria/recursos/c05-cassandra-digest.png)
- [Grafos de vinos y personas de Neo4j](../material/figuras/T17-p25-grafo-personas-vinos.png) y [arquitectura de Causal Clustering](../material/figuras/C06-p6-arquitectura-causal-clustering.png)
- [Películas y score del TP 12](../material/figuras/P16-p2-peliculas-score.png)
- [Modelo de tabla](../material/figuras/T20-p6-modelo-tabla.png) y [tipos de datos de DynamoDB](../material/figuras/T20-p11-tipos-de-datos.png)
- [Incorporación de Neo4j, Redis y DynamoDB](../material/incorporaciones/2026-11-06-neo4j-redis-dynamodb.md)
- [Incorporación del TPO FarmaRed](../material/incorporaciones/2026-11-09-tpo-farmared.md)
- [Incorporación de finales y apuntes externos](../material/incorporaciones/2026-12-02-finales-y-apuntes.md)
- [Arquitectura de HBase](../material/figuras/X01-u12-arquitectura-hbase.png), [camino de escritura](../material/figuras/X01-u12-escritura-hbase.png), [HDFS](../material/figuras/X01-u12-arquitectura-hdfs.png) y [tipos del OGC](../material/figuras/X01-u14-tipos-geometry-ogc.png)

## Cobertura actual

| Tema | Fuentes principales | Estado |
|---|---|---|
| Fundamentos de SGBD | T01 | Curado |
| MER/DERE | T02, P01 | Curado; los diagramas deben verse en PDF |
| Transformación y creación de tablas | T03, P02 | Curado; figuras de P02 extraídas |
| ALTER, INSERT, UPDATE, DELETE | T04 | Curado con equivalencias MySQL |
| SELECT, filtros, agregación | T05A, T05C, P03 | Curado |
| Joins, subconsultas y nulos | T05B | Curado |
| Persistencia políglota y Docker | C01 | Curado |
| Vistas y actualizabilidad | T06, T07, P04 | Curado; capturas visuales revisadas y esquema de P04 extraído |
| Planes de ejecución | T08 | Curado; ejemplos específicos de PostgreSQL |
| Integridad referencial y restricciones declarativas | T09, P06, P06A, P06B | Curado; `MATCH`, `CHECK` y `ASSERTION` distinguidos de MySQL |
| Triggers, procedimientos, funciones y cursores | T09, T10, P07, P09, SQL02, SQL03 | Curado; sintaxis PostgreSQL separada de MySQL |
| Seguridad, transacciones y concurrencia | T11, P08, P08A | Curado; ejemplos de privilegios y dialectos identificados |
| Recovery, WAL, PostgreSQL e InnoDB | T12 | Curado; comparación conceptual por motor |
| NoSQL, familias, escalabilidad, CAP y BASE | T13 | Curado; figuras revisadas y simplificaciones registradas |
| MongoDB: BSON, embebidos y referencias | T13, T14, T15 | Curado; crecimiento y atomicidad del documento |
| MongoDB: CRUD, filtros, arreglos, índices y explain | T13, T14, T15, P10A | Curado; métodos históricos diferenciados de mongosh |
| MongoDB: pipelines, lookup, vistas y MapReduce | T13, T14, T15, C03, P11, P11A | Curado; omisiones de la solución oficial registradas |
| MongoDB: replicación y sharding | T13, T15, C02 | Curado; propósitos y componentes diferenciados |
| TP 9 MongoDB y datos de egresados/ciudades | P10A, P10B, P10C, P10D | Indexado; falta el libro remitido y revisar coordenadas del JSON |
| Cassandra: modelado, claves y CQL | T16, P12, P13 | Curado; columnas históricas separadas del esquema CQL |
| Cassandra: commit log, memtable, SSTable, tombstones y Bloom filters | T16, C04 | Curado; diagramas recuperados y salvedades de durabilidad/compactación |
| Cassandra: replicación, consistencia y DIGEST | T16, C05 | Curado; background read repair histórico y diferencias de versión registradas |
| TP 10 Cassandra, partes I y II | P12, P13 | Indexado; sin resolución ni ejecución; supuestos del modelado de la parte II registrados; versión del entorno no fijada |
| Neo4j: grafos de propiedad, Cypher, índices, restricciones y MERGE | T17, C06, P15 | Curado; capturas de Cypher transcritas, corrección manuscrita de la restricción y sintaxis histórica registradas |
| Neo4j: HA, Causal Clustering, Raft, bookmarks y CAP | T17, C06 | Curado; clasificaciones CAP divergentes registradas |
| Bases clave-valor y Redis: transacciones, replicación, persistencia, Sentinel y seguridad | T18, T19 | Curado; siglas, versiones, licencia y recomendaciones de seguridad contrastadas |
| Redis: comandos por estructura, expiración, pub/sub, pipelines y Bloom | T19, P18, P18A | Curado; comandos deprecados y erratas de la solución registrados |
| DynamoDB: claves, tipos, CLI, LSI/GSI, capacidad y pipeline | T20 | Curado; figuras recuperadas y cambios de versión del servicio registrados |
| TP 11–13: Neo4j, Redis y DynamoDB | P15, P16, P17 | Indexados; sin resolución ni ejecución; remiten a B01 con desfase de páginas por capítulo; versiones de imagen no fijadas |
| TPO FarmaRed: persistencia políglota con dos o más motores NoSQL | P19, P19A–P19I | Consigna resumida en [temas/28](temas/28-tpo-farmared.md) y datos auditados. El grupo lo resolvió con MongoDB + Redis en un repositorio propio (ver [entregas](../entregas/README.md#tpo--farmared)). Las decisiones sobre los vacíos están registradas. |
| HBase, HDFS, regiones, ZooKeeper y versionado | X01 | **No se dictó en 2026.** Era la Unidad 12 de la cursada 2Q 2025. Curado en [temas/29](temas/29-hbase.md) como referencia, con figuras verificadas; falta la guía de comandos. Baja prioridad: aparece solo en finales de cursadas en que se dictaba. |
| PostGIS: geometry/geography, tipos OGC e índices R-Tree sobre GiST | X01 | **No se dictó en 2026.** Era la Unidad 14 de la misma cursada. Curado en [temas/30](temas/30-postgis.md); no aparece en ningún final. Prioridad mínima. |
| Finales: consignas, temas recurrentes y formato | X02, X03, N-2026-12-04-anuncio-final | Transcriptos en [practica/final](../practica/final/README.md). Las consignas son reconstrucciones de memoria; el formato lo fija el [anuncio de la cátedra](../notas/procesadas/2026-12-04-anuncio-final.md). Sin resolución propia todavía. |
