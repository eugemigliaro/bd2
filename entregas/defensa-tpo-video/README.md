# Video de preparación para la defensa del TPO FarmaRed

Video narrado, al estilo 3Blue1Brown, que recorre el diseño y la implementación del TPO ([`../TPO-BD2/`](../TPO-BD2/)) y justifica cada decisión frente a sus alternativas. Dura unos 26 minutos y tiene 16 capítulos y subtítulos en español. Cierra con un repaso de diez preguntas probables de la defensa.

El contenido sale del informe (`TPO-BD2/docs/informe.md`) y del código del repositorio entregable. Las citas en pantalla («Clase 17, p. 31») siguen la convención del informe. Lo marcado como «complemento» remite a la documentación oficial de cada motor.

## Archivos

| Archivo | Qué es |
|---|---|
| `farmared-defensa.mp4` | El video final, 1080p30, con capítulos y una pista de subtítulos (se activa desde el reproductor). |
| `farmared-defensa.srt` | Los mismos subtítulos, aparte. |
| `comun.py` | Estilo, componentes visuales (cilindros, documentos, tablas, lotes) y la narración sincronizada. |
| `c1_arquitectura.py` … `c6_cierre.py` | Las escenas, una clase por tramo del video, con el texto narrado junto a cada animación. |
| `construir.py` | Renderiza las escenas en paralelo y arma el mp4 con subtítulos, capítulos y volumen normalizado. |
| `herramientas/hoja.sh` | Hoja de contactos de un video, para revisar el layout sin mirarlo entero. |

`build/`, `media/`, el `.mp4` y el `.srt` están en `.gitignore`: se regeneran.

## Capítulos

0. Introducción: una venta, tres efectos y ninguna transacción común.
1. Arquitectura políglota y motores descartados (Cassandra, DynamoDB, Neo4j, stock en MongoDB).
2. Modelo de datos: embebido y referencias en MongoDB, y claves y sorted sets en Redis.
3. Entorno (replica set y `appendfsync always`) y carga idempotente.
4. Consultas 1 a 12: decisiones de q05, q12, q07, q04, q03, q11, q08 y q10.
5. ABM de clientes (q13): índice único, reactivación y concurrencia optimista.
6. Venta y stock (q14 y q15): script Lua en dos pasadas, Lua frente a MULTI, orden de las operaciones, compensación y detalles.
7. Concurrencia (stock, receta, ids) y pruebas de consistencia.
8. Limitaciones, conclusiones y repaso de preguntas.

## Regenerarlo

Requiere Manim Community 0.22 (no usa LaTeX), ffmpeg y Piper con la voz `es_AR-daniela-high` en `~/.local/share/piper/voces/`.

```bash
python3 construir.py --borrador          # 480p15, para revisar rápido
python3 construir.py                     # 1080p30, el video final
python3 construir.py --solo ScriptLua    # re-renderiza una escena y vuelve a armar el video
```

Para cambiar lo que se dice, editá el texto de los `with self.voz("..."):` de cada escena: el audio se resintetiza solo y queda en caché en `build/voz/`. La sintaxis `{lo que se muestra|lo que se dice}` y la tabla `_PRONUNCIACION` de `comun.py` corrigen cómo pronuncia la voz los términos en inglés.

El render corre siempre con `--disable_caching`: con animaciones cacheadas, Manim no avanza el reloj de la escena y los audios quedan apilados al principio.
