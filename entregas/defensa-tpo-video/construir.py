"""Renderiza todas las escenas y arma el video final con subtítulos y capítulos.

Uso:
    python3 construir.py                 # 1080p30, todas las escenas
    python3 construir.py --borrador      # 480p15, para revisar rápido
    python3 construir.py --solo ScriptLua Orquestacion   # re-renderiza solo esas
    python3 construir.py --sin-render    # solo vuelve a armar el video final

Requiere manim (CE 0.22), ffmpeg y la voz de Piper (ver comun.py).
"""

import argparse
import json
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

RAIZ = Path(__file__).resolve().parent
BUILD = RAIZ / "build"
MANIM = Path.home() / ".local/bin/manim"

# (archivo, escena, capítulo que empieza en esta escena o None)
ESCENAS = [
    ("c1_arquitectura.py", "Intro", "Introducción"),
    ("c1_arquitectura.py", "Arquitectura", "1. Arquitectura políglota"),
    ("c1_arquitectura.py", "Descartados", None),
    ("c2_modelo.py", "ModeloMongo", "2. Modelo de datos: MongoDB"),
    ("c2_modelo.py", "ModeloRedis", "2. Modelo de datos: Redis"),
    ("c3_carga.py", "EntornoCarga", "3. Entorno y carga"),
    ("c4_consultas.py", "ConsultasA", "4. Consultas 1 a 12"),
    ("c4_consultas.py", "ConsultasB", None),
    ("c4_consultas.py", "ABM", "5. ABM de clientes (consulta 13)"),
    ("c5_venta.py", "Problema", "6. Venta y stock (consultas 14 y 15)"),
    ("c5_venta.py", "ScriptLua", "6.1 El script Lua"),
    ("c5_venta.py", "LuaVsMulti", "6.2 Lua y no MULTI"),
    ("c5_venta.py", "Orquestacion", "6.3 Orquestación y compensación"),
    ("c5_venta.py", "Detalles", "6.4 Detalles finos"),
    ("c6_cierre.py", "Concurrencia", "7. Concurrencia"),
    ("c6_cierre.py", "Pruebas", "7.1 Pruebas de consistencia"),
    ("c6_cierre.py", "Limitaciones", "8. Limitaciones y cierre"),
    ("c6_cierre.py", "Repaso", "Repaso para la defensa"),
]


def duracion(video: Path) -> float:
    salida = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                             str(video)], capture_output=True, text=True, check=True).stdout
    return float(salida)


def video_de(archivo: str, escena: str, carpeta: str) -> Path:
    return BUILD / "media" / "videos" / Path(archivo).stem / carpeta / f"{escena}.mp4"


def renderizar(archivo: str, escena: str, flags: list[str]) -> tuple[str, int]:
    log = BUILD / "logs" / f"{escena}.txt"
    log.parent.mkdir(parents=True, exist_ok=True)
    with open(log, "w") as f:
        r = subprocess.run([str(MANIM), "render", *flags, "--media_dir", str(BUILD / "media"), archivo, escena],
                           cwd=RAIZ, stdout=f, stderr=subprocess.STDOUT)
    return escena, r.returncode


def srt_tiempo(t: float) -> str:
    ms = int(round(t * 1000))
    h, ms = divmod(ms, 3_600_000)
    m, ms = divmod(ms, 60_000)
    s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def partir(texto: str, ancho: int = 52) -> str:
    """Subtítulo en hasta dos líneas equilibradas."""
    if len(texto) <= ancho:
        return texto
    palabras = texto.split()
    mejor, corte = None, 1
    for i in range(1, len(palabras)):
        a, b = " ".join(palabras[:i]), " ".join(palabras[i:])
        costo = abs(len(a) - len(b))
        if mejor is None or costo < mejor:
            mejor, corte = costo, i
    return " ".join(palabras[:corte]) + "\n" + " ".join(palabras[corte:])


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--borrador", action="store_true", help="480p15 en vez de 1080p30")
    p.add_argument("--solo", nargs="*", help="escenas a renderizar (por defecto, todas)")
    p.add_argument("--sin-render", action="store_true")
    p.add_argument("--jobs", type=int, default=4)
    p.add_argument("--salida", default="farmared-defensa.mp4")
    args = p.parse_args()

    # Sin caché: con animaciones cacheadas Manim no avanza el reloj de la escena
    # y los audios agregados con add_sound quedan apilados al principio.
    if args.borrador:
        flags, carpeta = ["-ql", "--disable_caching"], "480p15"
    else:
        flags, carpeta = ["-r", "1920,1080", "--fps", "30", "--disable_caching"], "1080p30"

    if not args.sin_render:
        pendientes = [(a, e) for a, e, _ in ESCENAS if not args.solo or e in args.solo]
        # Las más largas primero, para repartir mejor el trabajo.
        with ThreadPoolExecutor(args.jobs) as pool:
            for escena, codigo in pool.map(lambda ae: renderizar(*ae, flags), pendientes):
                print(f"{'✔' if codigo == 0 else '✘'} {escena}", flush=True)
                if codigo != 0:
                    print(f"  ver {BUILD / 'logs' / (escena + '.txt')}")
                    return 1

    videos = [video_de(a, e, carpeta) for a, e, _ in ESCENAS]
    faltan = [v for v in videos if not v.exists()]
    if faltan:
        print("Faltan escenas:", *faltan, sep="\n  ")
        return 1

    # Cada escena con el audio rellenado con silencio hasta el final del video,
    # para que al concatenar el audio de la siguiente no se adelante.
    parejas = BUILD / "parejas"
    parejas.mkdir(exist_ok=True)
    rellenos = []
    for v in videos:
        destino = parejas / v.name
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(v), "-c:v", "copy", "-af", "apad",
                        "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-shortest", str(destino)], check=True)
        rellenos.append(destino)
    videos = rellenos
    lista = BUILD / "concat.txt"
    lista.write_text("".join(f"file '{v}'\n" for v in videos))
    unido = BUILD / "unido.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(lista),
                    "-c:v", "copy", "-af", "loudnorm=I=-16:TP=-1.5:LRA=11", "-c:a", "aac", "-b:a", "160k",
                    "-ar", "48000", str(unido)], check=True)

    # Subtítulos y capítulos con los desfasajes reales de cada escena.
    subs, capitulos, t0 = [], [], 0.0
    for (archivo, escena, capitulo), video in zip(ESCENAS, videos):
        d = duracion(video)
        if capitulo:
            capitulos.append((t0, capitulo))
        datos = json.loads((BUILD / "subs" / f"{escena}.json").read_text())
        for ini, fin, texto in datos["subs"]:
            subs.append((t0 + ini, t0 + fin, texto))
        t0 += d
    total = t0

    srt = RAIZ / args.salida.replace(".mp4", ".srt")
    srt.write_text("".join(f"{i}\n{srt_tiempo(a)} --> {srt_tiempo(b)}\n{partir(t)}\n\n"
                           for i, (a, b, t) in enumerate(subs, 1)), encoding="utf-8")

    meta = BUILD / "capitulos.txt"
    bloques = [";FFMETADATA1", "title=FarmaRed: diseño e implementación del TPO de BD2", "language=spa"]
    for k, (inicio, titulo) in enumerate(capitulos):
        fin = capitulos[k + 1][0] if k + 1 < len(capitulos) else total
        bloques += ["[CHAPTER]", "TIMEBASE=1/1000", f"START={int(inicio * 1000)}", f"END={int(fin * 1000)}",
                    f"title={titulo}"]
    meta.write_text("\n".join(bloques) + "\n", encoding="utf-8")

    final = RAIZ / args.salida
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(unido), "-i", str(srt), "-i", str(meta),
                    "-map", "0:v", "-map", "0:a", "-map", "1:s", "-map_metadata", "2", "-map_chapters", "2",
                    "-c:v", "copy", "-c:a", "copy", "-c:s", "mov_text",
                    "-metadata:s:s:0", "language=spa", "-metadata:s:a:0", "language=spa",
                    "-movflags", "+faststart", str(final)], check=True)

    m, s = divmod(int(total), 60)
    print(f"\n{final}  ({m} min {s:02d} s, {len(capitulos)} capítulos, {len(subs)} subtítulos)")
    print(f"{srt}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
