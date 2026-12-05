# Video de repaso para el final

Un único video de ~33 minutos, estilo 3Blue1Brown, que recorre los conceptos de la cursada 2026 para el final del 15/12/2026. Las citas de cada bloque están en [fuentes.md](fuentes.md).

El video terminado queda en `output/video/bd2-final-repaso.mp4` (fuera de git), con capítulos por tema y un `.srt` de subtítulos con el mismo nombre.

## Generarlo

Requiere Python 3.13 y ffmpeg. La voz se sintetiza con edge-tts, que envía el texto de la narración al servicio de voz de Microsoft; el audio queda en caché y no se vuelve a pedir si el texto no cambia.

```bash
cd practica/final/video
python3.13 -m venv .venv && .venv/bin/pip install -r requirements.txt
.venv/bin/python armar.py --borrador          # 480p, para revisar
.venv/bin/python armar.py                     # 1080p, versión final
.venv/bin/python armar.py b11_cap b12_mongodb # solo algunos bloques
.venv/bin/python -m pytest                    # pruebas del adaptador de voz
```

Para renderizar un bloque suelto con Manim: `PYTHONPATH=. .venv/bin/manim -ql --fps 30 bloques/b11_cap.py Bloque`.

## Cómo está hecho

- `bloques/bNN_*.py`: una escena `Bloque` por tema, con su narración al lado de la animación que acompaña.
- `estilo.py`: paleta, tipografías, piezas reutilizables y la escena base `EscenaBD2`.
- `voz.py`: adaptador de edge-tts para manim-voiceover. Voz `es-AR-TomasNeural`.
- `armar.py`: renderiza, une los bloques y agrega capítulos y subtítulos.
