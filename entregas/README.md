# Entregas

Trabajos evaluados, finales o grupales. Las guías TP 1–13 son individuales y no entregables, por lo que sus resoluciones permanecen en `practica/`.

Para cada entrega conviene conservar consigna, decisiones, código o documento fuente, instrucciones de reproducción y versión final. El enunciado se incorpora como cualquier fuente, en `material/catedra/practica/`, y su resumen para estudiar va en una página de `wiki/temas/`.

Las entregas que tienen su propio repositorio git se clonan acá y quedan ignoradas por este repositorio (ver `.gitignore`). Se entregan por separado, así que **su contenido no debe citar ni referenciar material de este repositorio**.

## TPO — FarmaRed

- **Repositorio:** [`franciscocostaa/TPO-BD2`](https://github.com/franciscocostaa/TPO-BD2), clonado en `entregas/TPO-BD2/`.
- **Integrantes (Grupo 9):** Franco Branda (65404), Román Salerno (65145), Eugenio Migliaro (65508) y Francisco Costa (65202).
- **Entrega:** link al repositorio más informe PDF; la fecha la define la cátedra. [P19, p. 1]

### Cómo replicar el entorno

```shell
cd bd2/entregas
git clone git@github.com:franciscocostaa/TPO-BD2.git
```

El entorno del TP (MongoDB, Redis y la aplicación en Python) se levanta con el devcontainer del propio repositorio; ver su README.

En los commits del repositorio entregable figura sólo el integrante que commitea: no se agregan líneas de coautoría de agentes.

### Dónde está cada cosa

| Qué | Dónde |
|---|---|
| Enunciado | `material/catedra/practica/tpo-farmared.pdf` (P19; texto en `material/extraido/P19.txt`) |
| Datasets provistos | P19A–P19I en `material/catedra/practica/recursos/`; el repositorio entregable tiene su copia en `datos/provistos/` |
| Resumen de la consigna | [`wiki/temas/28-tpo-farmared.md`](../wiki/temas/28-tpo-farmared.md) |
| Teoría | [Persistencia políglota](../wiki/temas/07-persistencia-poliglota-y-docker.md), [MongoDB](../wiki/temas/16-mongodb-modelado.md) ([agregaciones y vistas](../wiki/temas/18-mongodb-agregaciones-y-vistas.md)) y [Redis](../wiki/temas/25-clave-valor-y-redis.md) |
| Vacíos de la consigna y cómo los resolvimos | [Dudas y conflictos](../wiki/dudas-y-conflictos.md#tpo-farmared-vacíos-de-la-consigna-y-de-los-datos) |
| Arquitectura, modelo, consultas, consistencia | `TPO-BD2/docs/informe.md` y `TPO-BD2/docs/informe.pdf` (se regenera con `docs/generar_pdf.sh`) |
| División del trabajo | `TPO-BD2/docs/division.md` |

### Decisiones

El detalle y su justificación están en el informe (secciones 1, 2 y 6). En resumen:

- **MongoDB es el sistema de registro**, con los ítems embebidos en la venta. **Redis guarda solo el stock por lote:** un hash por lote, un sorted set por sucursal y producto con el vencimiento como score (FEFO) y otro con las unidades como score (stock bajo).
- **14 + 15 sin transacción común:** se abre la transacción de MongoDB (validar, insertar la venta, actualizar la receta), un script Lua descuenta todo o nada y recién después se confirma. Solo si falla la confirmación se devuelve el stock con otro script. Lua y no `MULTI`, porque `MULTI` no decide según lo leído ni tiene rollback, y un script es atómico [T18, pp. 12, 31; T19, p. 7].
- **Redis con `appendfsync always`**, para que un descuento ya confirmado no se pierda si Redis se cae [T18, pp. 21, 23].
- **Vacíos:** una venta es una dispensa; la consulta 12 cuenta ventas en cualquier estado; "Bajo receta archivada" exige una receta de tipo "Archivada"; los registros adicionales tienen fechas fijas de noviembre de 2026 y las consultas aceptan `--hoy`.

### Estado

Al 15/11/2026: listo para entregar. En `main` están las 15 consultas, la carga idempotente con validación de reglas de negocio, las pruebas de consistencia (`python -m farmared.pruebas`) y el informe en Markdown y PDF. Todo se probó desde cero en un clon limpio.

Pendiente: probarlo en un Codespace real y que el grupo revise el informe.

### Preparación para la defensa

[`defensa-tpo-video/`](defensa-tpo-video/) tiene un video narrado de unos 26 minutos, hecho con Manim, que recorre el diseño y la implementación y justifica cada decisión frente a sus alternativas. Termina con un repaso de preguntas probables. Es material de estudio personal, no parte de la entrega. El código fuente está versionado; el mp4 y los subtítulos se regeneran con `python3 construir.py` (ver su README).
