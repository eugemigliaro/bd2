# HBase y el ecosistema Hadoop

> **Tema de una cursada anterior.** Todo el contenido de esta página proviene de **X01**, los apuntes de un estudiante de la cursada **2Q 2025**, donde HBase era la Unidad 12. **En la cursada 2026 no se dictó**: el usuario confirmó que no lo vieron, y el campus cierra con la Unidad 6 — Amazon DynamoDB. No hay material de cátedra de HBase en este repositorio.
>
> Se conserva como referencia porque dos consignas del final del 1Dic2023 preguntan por HBase, de una época en que sí se dictaba; el final más reciente que tenemos, el del 1Dic2025, no lo menciona. **No es prioridad de estudio.** Lo útil frente a un multiple choice: ubicarlo en CP, recordar que el **versionado por marca de tiempo** es su rasgo distintivo, y su relación con HDFS y con Cassandra. Ver [el registro](../dudas-y-conflictos.md#hbase-y-postgis-temas-sin-clase-oficial-en-el-material-cargado). [X01, Unidad 12; X02, 1Dic2023 — consignas 2 y 4]

## Qué es

HBase es una base de datos NoSQL distribuida, orientada a columnas, pensada para conjuntos de datos muy grandes con alta disponibilidad y escalabilidad horizontal, apoyada en el ecosistema Hadoop. No trabaja con tablas rígidas ni relaciones complejas, sino con **tablas esparcidas (*sparse*)**: cada fila puede tener un conjunto distinto de columnas, y esas columnas se agrupan en **familias de columnas** que se almacenan juntas físicamente para optimizar lecturas masivas sobre rangos. [X01, Unidad 12]

Dentro de la taxonomía NoSQL, cae en la familia de **familias de columnas**, junto con Cassandra. [T13, p. 21] El gráfico de clasificación CAP de la cátedra lo ubica en **CP**, junto con MongoDB, Redis y Memcache; los apuntes llegan a la misma conclusión por su cuenta. [T13, p. 18; X01, Unidad 12]

## HDFS: el sistema de archivos que tiene debajo

La [arquitectura de HDFS](../../material/figuras/X01-u12-arquitectura-hdfs.png) separa la coordinación de los metadatos del almacenamiento físico:

| Componente | Rol |
|---|---|
| **NameNode** | Nodo maestro. No guarda los datos: mantiene el *namespace* (rutas, permisos), qué archivos existen, cómo se dividen en bloques y en qué nodos está cada bloque. |
| **Secondary NameNode** | No es un reemplazo en caliente. Toma periódicamente el estado del NameNode y genera respaldos del *namespace*, para que no se corrompa ni crezca sin control. |
| **DataNode** | Máquinas que almacenan los bloques en **disco local**. Sirven los datos al cliente y reciben del NameNode las órdenes de guardar, replicar o mover bloques. |

El cliente habla **primero** con el NameNode para crear, leer o borrar; con esa información sabe a qué DataNodes ir a buscar o escribir los bloques reales. Los DataNodes mandan *heartbeats* al NameNode para avisar que siguen vivos, y reportes de bloques para que sepa qué copias existen dónde; con eso el NameNode decide balanceo y replicación. [X01, Unidad 12]

El punto clave: los nodos escriben en su propio disco local, **no** en un almacenamiento compartido centralizado. La tolerancia a fallas se consigue replicando cada bloque en varios DataNodes. Si uno cae, el NameNode lo detecta porque dejan de llegar sus *heartbeats* y ordena regenerar en otros nodos las réplicas faltantes, sin interrumpir el servicio. [X01, Unidad 12]

### HDFS frente a HBase

Resuelven problemas distintos del mismo ecosistema:

- **HDFS** guarda volúmenes enormes en bloques grandes repartidos entre muchas máquinas. Está optimizado para lecturas y escrituras **secuenciales** de datos masivos y procesamiento por lotes de alta latencia: trabajos que leen archivos completos pero no necesitan respuesta inmediata. Pedirle «dame exactamente esta fila» no es eficiente.
- **HBase** se construye encima y agrega acceso **rápido y directo**: lecturas y escrituras de filas individuales con baja latencia, incluso con tablas de miles de millones de registros. Para eso organiza la información en estructuras indexadas y usa tablas hash internamente para ubicar una fila, pero sigue apoyándose en HDFS para el almacenamiento físico y la tolerancia a fallos.

[X01, Unidad 12]

## Arquitectura: regiones, HMaster y ZooKeeper

En la [arquitectura de HBase](../../material/figuras/X01-u12-arquitectura-hbase.png):

- Los datos de cada tabla se dividen en **regiones**, y cada región es un **rango continuo de claves de fila**.
- Las regiones se alojan en **Region Servers**, que atienden las lecturas y escrituras de las filas que les tocan y guardan en memoria lo recién escrito para responder rápido. A medida que la tabla crece, las regiones se dividen y se redistribuyen entre servidores, repartiendo la carga horizontalmente.
- El **HMaster** es el plano de control: no atiende lecturas ni escrituras de datos de usuario. Decide qué Region Server es responsable de qué región, detecta desequilibrios y reubica regiones. Hay más de un HMaster posible y solo uno está **activo**; si cae, otro toma el rol (el diagrama muestra justamente un HMaster activo tachado y uno inactivo listo para reemplazarlo).
- **ZooKeeper** es el servicio de coordinación distribuida: mantiene qué servidores están vivos y disponibles, quién es el HMaster activo y dónde está cada región, y **notifica las fallas**. Los servidores le mandan *heartbeats*; si deja de recibir el de uno, lo marca como caído y se dispara la redistribución de sus regiones.

[X01, Unidad 12]

## Camino de una escritura

La [secuencia de escritura](../../material/figuras/X01-u12-escritura-hbase.png) numera cuatro pasos:

1. El cliente escribe y la operación se registra primero en el **WAL** (*write-ahead log*), una bitácora persistente.
2. El dato se guarda en el **MemStore**, un buffer ordenado en RAM donde se acumulan las últimas escrituras de esa región.
3. Recién ahí HBase le devuelve el **ACK** al cliente. Todavía no se escribió a los archivos definitivos, pero ya es seguro: se puede reconstruir desde el WAL.
4. Cuando el MemStore supera cierto umbral, vuelca su contenido a un **HFile**, un archivo inmutable que se guarda en HDFS y mantiene las claves ordenadas como *KeyValue*. Más adelante, varios HFiles chicos se **compactan** para sostener el rendimiento de lectura.

Así combina baja latencia de escritura (primero va a memoria) con durabilidad (quedó en el WAL y después persiste en HDFS). [X01, Unidad 12]

Es el mismo patrón de *commit log* + *memtable* + *SSTable* + compactación que usa Cassandra; conviene estudiarlos juntos y notar que ahí el log se llama commit log y el archivo en disco, SSTable. [T16, pp. 30–32]

### Tolerancia a fallos

HBase asume que los nodos se caen, los discos fallan y la red tiene problemas: la idea no es evitar la falla sino seguir funcionando y recuperarse sin perder datos. El WAL es el mecanismo central — actúa como «caja negra»: si un nodo se cae, al volver reconstruye su estado leyendo el log en lugar de depender de lo que había en memoria. Además, la configuración y la responsabilidad de los datos están distribuidas entre varios nodos, que pueden asumir el trabajo del que falló. [X01, Unidad 12]

## Modos de ejecución

| Modo | Qué implica |
|---|---|
| **Standalone** | Todo en una sola máquina, sin Hadoop ni HDFS. Guarda los datos en el sistema de archivos local. Es la forma simple de desarrollar o probar. |
| **Distribuido, pseudo-distribuido** | Todos los servicios en una misma máquina, simulando nodos distintos. |
| **Distribuido, totalmente distribuido** | Cada servicio en máquinas separadas. Pensado para producción, alto volumen y tolerancia a fallas. |

En modo distribuido sí se apoya en HDFS para el almacenamiento. [X01, Unidad 12]

## Modelo de datos

HBase habla de «tablas», «filas» y «columnas», pero eso no la vuelve relacional. En una relacional todas las filas comparten estructura y el esquema declara de antemano qué columnas existen, de qué tipo y cuáles son obligatorias. En HBase una tabla es más bien un **contenedor de pares clave-valor enriquecidos**: cada fila puede tener columnas distintas, y las columnas van apareciendo **dinámicamente** sin declararlas antes. [X01, Unidad 12]

Características que trae de fábrica:

- **Versionado.** Cada celda guarda **múltiples versiones del mismo valor** asociadas a marcas de tiempo. Permite leer no solo el último valor sino historiales, auditar y recuperar estados anteriores. Es la respuesta a una consigna de final sobre qué motor da versionado de sus datos. [X01, Unidad 12; X02, 1Dic2023 — consigna 2]
- **Compresión transparente** sobre los datos en disco, con algoritmos como Gzip o LZO. Reduce el espacio y hace más eficiente el I/O.
- **Recolección de basura** de datos expirados: se define una política de retención y HBase descarta automáticamente versiones viejas o datos vencidos.
- **Tablas o familias de columnas en memoria**, para que las lecturas muy frecuentes (configuraciones críticas, datos calientes) se resuelvan sin ir a disco.

[X01, Unidad 12]

### Tipos: bytes que entran, bytes que salen

HBase no impone un tipo de dato para los valores. Lo que se almacena es un **arreglo de bytes**, y al leer devuelve esos bytes tal cual. Mientras se pueda serializar a bytes, se puede guardar: texto, números, objetos, imágenes. La interpretación la hace la aplicación, no HBase; la responsabilidad de definir y mantener el formato de codificación queda del lado del programador. [X01, Unidad 12]

Los apuntes repiten acá la definición de **filtro de Bloom**: estructura probabilística de Burton Howard Bloom (1970) para verificar la pertenencia a un conjunto, donde los falsos positivos son posibles y los falsos negativos no; si devuelve falso, el elemento con seguridad no está. Es el mismo concepto desarrollado para Cassandra. Ver [almacenamiento de Cassandra](21-cassandra-almacenamiento-y-bloom.md). [X01, Unidad 12; C04]

## Operaciones

El material cargado no incluye una guía de comandos de HBase. La única sintaxis disponible viene de un final reconstruido: para crear una tabla se nombra la tabla seguida de **todas las familias de columnas**, y la clave de fila es un componente implícito que **no** se declara como argumento. [X02, 1Dic2023 — consigna 4]

```
create 'formas', 'colores', 'figura'
```

Ver la [salvedad sobre esta sintaxis](../dudas-y-conflictos.md#hbase-y-postgis-temas-sin-clase-oficial-en-el-material-cargado): proviene de la reconstrucción de un examen, no de una fuente oficial.

## Fortalezas y debilidades

| Fortalezas | Debilidades |
|---|---|
| Maneja volúmenes masivos permitiendo lecturas y escrituras **aleatorias** casi en tiempo real sobre filas individuales, en vez de obligar a leer archivos completos. | No es «liviana»: está pensada para clústeres y recién tiene sentido con varias máquinas. Más costosa de operar y administrar que una base tradicional. |
| Aloja tablas enormes repartidas entre muchas máquinas de *hardware commodity*, sin servidores especiales caros. | Casi nunca se usa sola: necesita HDFS, ZooKeeper y procesamiento distribuido. Mucha potencia, pero alta barrera de entrada. |
| Escala horizontalmente agregando nodos, y trae versionado y compresión de fábrica. | No entiende tipos de alto nivel: todo son bytes. El programador serializa, deserializa e impone su propio esquema lógico. |

[X01, Unidad 12]

## Por qué sigue en la wiki

Dos consignas del final del 1Dic2023 son directamente sobre HBase (el versionado y el `create` de familias de columnas), y la respuesta reconstruida de otra consigna lo nombra junto con Cassandra como la alternativa escalable frente a Neo4j para redes sociales. [X02, 1Dic2023 — consignas 2 y 4; 1Jul2025 — consigna 3] Eran cursadas en las que el tema se dictaba; en 2026 no. Se conserva para que un multiple choice que lo liste como opción no agarre desprevenido, no como unidad a estudiar. Ver los [finales](../../practica/final/README.md).
