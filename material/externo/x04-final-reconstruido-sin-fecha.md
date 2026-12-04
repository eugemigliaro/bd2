# Final reconstruido (fecha no indicada)

Transcripción entregada por el usuario el 2026-12-04, en dos bloques. **Reconstrucción de memoria, no enunciado oficial.** Siete consignas; el texto se conserva tal como fue recibido.

**Fecha: no indicada, pero es anterior a la cursada 2026.** La consigna 5 es un multiple choice de PostGIS, tema que no se dictó en 2026 (el usuario lo confirmó). Por lo tanto este final corresponde a una cursada que sí vio PostGIS, como la 2Q 2025 de los apuntes [X01], donde PostGIS era la Unidad 14. **La consigna 5 está fuera del alcance del final de Franco**; las otras seis siguen siendo válidas.

---

1. Marcar cuál DB era la mejor opción. Te pedían hacer un sistema que soporte guardar archivos XML q no tenian relación uno con el otro, y que puedas acceder a un campo específico del XML para modificar. Las opciones eran bases de grafos, de documento, key value o columnar families

2. V o F.
   a. El escalamiento horizontal refiere a realizar mejoras en equipos de hardware existentes para agregar poder de cómputo
   b. Las bases SQL son utilizadas cuando se requieren esquemas más estrictos y son ampliamanente usadas por empresas comerciales

3. Tenes que implementar un sistema de un juego a nivel mundial que requiere almacenar puntajes de todos los usuarios, almacenando user_id y score. Tiene que poder soportar 1.000.000 escrituras por segundo. Que base usarías para esto y desarrollar el motivo técnico

4. Marcar cuál opción de DB era la mejor. Tenes que hacer un sistema de sensores distribuidos por Brasil donde cada sensor físico está conectado con otro y tiene etiquetas asociadas (id, location, etc). Los clientes van a requerir consultar por vínculos entre los sensores y conocer distancias entre ellos y caminos más cortos para llegar de uno al otro. Las opciones eran base de datos de documentos, de grafos, key-value, columnar families

5. Un MC de PostGIS
   a. El punto POINT(-53.27, -35.12) está en WTC (opciones: v o f)
   b. Que comando se utiliza para obtener la coordenada x de una geometria? (opciones: ST_X(geom), getX(geom), regex, ninguna)
   c. La siguiente consulta devuelve valores en que sistema? ST_distance(PointA, PointB) (opciones: grados, metros, kilómetros)
   d. La siguiente consulta devuelve valores en que sistema? ST_distance(PointA::geography, PointB::geography) ) (opciones: grados, metros, kilómetros)

6. En un diagrama DER derivado a su esquema lógico, como puede uno darse cuenta a simple vista que existe una jerarquía excluyente entre dos entidades?

7. Tenías que realizar dos comandos derivado DynamoDB. Tenías una tabla de Clientes y te pedían
   a. Realizar la inserción de un nuevo cliente con sus detalles
   b. Recuperar todos los clientes de categoría gold
