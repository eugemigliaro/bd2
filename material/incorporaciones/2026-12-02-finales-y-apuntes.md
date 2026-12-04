# Incorporación 2026-12-02 — Finales y apuntes externos

## Alcance y procedencia

Se incorporaron tres archivos `.docx`: dos con finales reconstruidos de memoria y uno con los apuntes completos de la materia. El usuario los describió como «los finales que tengo que sé que tomaron» y «los apuntes de toda la materia de un amigo». **Ninguno fue entregado por la cátedra**, así que los tres se clasificaron en `material/externo/` y recibieron los primeros ID de la serie `X`. Son las primeras fuentes externas del repositorio. No hubo duplicados por SHA-256 entre ellos ni frente a las fuentes existentes.

Los originales se movieron sin cambiar sus bytes; los nombres recibidos figuran en el [catálogo](../catalogo.tsv). No se agregaron a `checksums.sha256`, que registra fuentes oficiales.

## Fuentes incorporadas

| ID | Archivo recibido | Destino | Contenido |
|---|---|---|---|
| X01 | `BDII - Apuntes.docx` | `externo/x01-apuntes-estudiante-2q2025.docx` | 14 unidades, cursada 2Q 2025, 206 imágenes |
| X02 | `BDII - Finales Viejos.docx` | `externo/x02-finales-reconstruidos-2023-2025.docx` | Finales del 1Jul2025 (6 consignas) y 1Dic2023 (5 consignas), con respuestas de estudiante |
| X03 | `BDII - Final 1Dic2025.docx` | `externo/x03-final-2025-12-01.docx` | Final del 1Dic2025, 5 consignas, sin respuestas |

## Lectura y productos

- Se extendió `scripts/extraer-fuentes.sh` para procesar `.docx` con pandoc. Como la conversión no conserva una paginación estable, esas fuentes se extraen sin marcas de página y **se citan por sección**: `[X01, Unidad 12]`. El verificador solo exige extracción para rutas `.pdf`, así que la regla previa sigue valiendo sin cambios.
- Se generaron `material/extraido/X01.txt`, `X02.txt` y `X03.txt` con el script.
- Se leyeron los tres documentos completos. Se verificaron visualmente cuatro diagramas de X01 antes de describirlos y se extrajeron a `material/figuras/`: arquitectura de HDFS, arquitectura de HBase, camino de escritura de HBase y jerarquía de tipos del OGC.
- Se compararon las figuras de X01 contra el material de cátedra donde se superponen: el gráfico de clasificación CAP de los apuntes es **idéntico** al de [T13, p. 18], lo que confirma que siguen el mismo material una cursada antes.
- Se crearon dos páginas temáticas nuevas, ambas con aviso de origen: [HBase](../../wiki/temas/29-hbase.md) y [PostGIS](../../wiki/temas/30-postgis.md).
- Se creó el espacio [practica/final](../../practica/final/README.md) con las consignas transcriptas, una tabla de recurrencia de temas y la caracterización del formato del examen. `solucion.md` queda vacío, como en el resto de la práctica.
- Se actualizaron el [glosario](../../wiki/glosario.md) (14 términos de HBase y PostGIS en una sección aparte), [dudas y conflictos](../../wiki/dudas-y-conflictos.md), el índice de la wiki con su tabla de cobertura, y los índices de material, figuras y práctica.

## Conflictos y vacíos

Se registraron en dos bloques nuevos de [dudas y conflictos](../../wiki/dudas-y-conflictos.md):

- [HBase y PostGIS sin clase oficial](../../wiki/dudas-y-conflictos.md#hbase-y-postgis-temas-sin-clase-oficial-en-el-material-cargado). Los apuntes dedican una unidad entera a HBase y otra a PostGIS, y ninguno de los dos temas está en el material de cátedra cargado. No hay guía de comandos de HBase en ninguna fuente; la única sintaxis disponible viene de la reconstrucción de un examen.

  **Corrección del mismo día.** Al cerrar la incorporación se atribuyó este vacío a una «Clase 19» faltante. Es falso: el usuario mostró el campus y entregó el PDF de la Unidad 6, `BD2_Clase 19 - Amazon DynamoDB.pdf`, cuyo SHA-256 coincide con el de T20 (nombre recibido `BD2_Clase 20 - Amazon DynamoDB.pdf`, 34 páginas). Es el mismo archivo renumerado, así que no falta ninguna clase. El usuario confirmó además que HBase no se dictó en 2026. Conclusión corregida: HBase y PostGIS estaban en el programa de 2Q 2025 y salieron del de 2026; las páginas quedan como referencia de baja prioridad y se retiró el pedido de «pedir la Clase 19».
- [Finales reconstruidos: alcance y temas fuera del material](../../wiki/dudas-y-conflictos.md#finales-reconstruidos-alcance-y-temas-fuera-del-material). Los tres son reconstrucciones de memoria y las respuestas de X02 son de estudiante. Se registraron: la confusión entre «recibió una actualización» y «es eventualmente consistente» en la respuesta del náufrago, el supuesto no declarado del mandato de 4 años, el caso de sensores de logística que ninguna fuente resuelve de forma unívoca, la salvedad del motor de almacenamiento en la respuesta sobre índices hash, y el alcance de X01 frente a la wiki.

Vacío de cobertura de X01: no desarrolla consultas SQL (T05A–T05C), alteración de tablas y DML (T04), derivación a esquema lógico (T03) ni recovery con WAL (T12). Complementa la wiki en HBase y PostGIS; no la reemplaza.

## Cierre

`material/entrada/` quedó sin archivos pendientes (solo `.gitkeep`). Antes de incorporar se hizo `git pull --rebase --autostash`: el remoto ya estaba al día y se conservó la edición local pendiente de `wiki/dudas-y-conflictos.md` sobre Dynamo frente a DynamoDB. Se ejecutó `./scripts/verificar-repo.sh`. No se hizo commit ni push.

## Continuidad: 2026-12-04

- Se incorporó **X04**, un cuarto final reconstruido, pegado como texto por el usuario (sin archivo de origen) y guardado como `material/externo/x04-final-reconstruido-sin-fecha.md`. Siete consignas, sin fecha declarada. Su consigna 5 es un multiple choice de PostGIS, lo que permite datarlo: **es anterior a la cursada 2026**.
- Se registró el **anuncio oficial de la cátedra sobre el final** como nota procesada `N-2026-12-04-anuncio-final`, transcripto de una captura del campus. Fija que el examen es escrito, en papel, más corto que los parciales, de respuestas breves, sin queries largas, que pide relacionar los temas y que **hace un recorrido por todos los conceptos vistos**. Es la fuente oficial de alcance y desplaza lo inferido de los finales viejos.
- Se corrigió en `wiki/dudas-y-conflictos.md` la afirmación de que PostGIS no aparecía en ningún final. Aparece en X04, y aun así **queda fuera de alcance**: el usuario confirmó que no se dictó en 2026 y el anuncio acota el final a lo visto en la cursada.
- Se reescribió `practica/final/plan-de-estudio.md`: barrido de toda la mitad relacional, sección de hilos transversales y cronograma rehecho a 11 días.
