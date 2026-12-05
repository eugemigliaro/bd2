"""Renderiza los bloques y los une en un solo video con capítulos, más un .srt de subtítulos.

Uso:
    python armar.py                 # calidad final, todos los bloques
    python armar.py --borrador      # 480p, para revisar rápido
    python armar.py b11_cap b12_mongodb   # solo esos bloques, en ese orden
    python armar.py --sin-render    # une lo ya renderizado
"""

import argparse
import os
import re
import subprocess
from pathlib import Path

RAIZ = Path(__file__).resolve().parent
SALIDA = (RAIZ / "../../../output/video").resolve()
MEDIA = SALIDA / "media"

BLOQUES = [
    ("b01_sgbd", "Por qué un SGBD"),
    ("b02_mer", "Del MER al esquema lógico"),
    ("b03_sql_nulos", "SQL y NULL"),
    ("b04_vistas", "Vistas"),
    ("b05_indices", "Índices y planes"),
    ("b06_integridad", "Integridad, triggers y procedimientos"),
    ("b07_seguridad", "Seguridad"),
    ("b08_transacciones", "Transacciones y concurrencia"),
    ("b09_recovery", "Recovery y WAL"),
    ("b10_escalar", "Escalar"),
    ("b11_cap", "CAP, el náufrago y BASE"),
    ("b12_mongodb", "MongoDB"),
    ("b13_cassandra", "Cassandra"),
    ("b14_neo4j", "Neo4j"),
    ("b15_redis", "Redis"),
    ("b16_dynamodb", "DynamoDB"),
    ("b17_hilos", "Hilos que conectan todo"),
    ("b18_elegir", "Cómo elegir motor"),
]

CALIDADES = {"final": ("-qh", "1080p30"), "borrador": ("-ql", "480p30")}
TIEMPO_SRT = re.compile(r"(\d+):(\d+):(\d+),(\d+)")


def renderizar(bloque: str, calidad: str) -> None:
    bandera, _ = CALIDADES[calidad]
    subprocess.run(
        [str(RAIZ / ".venv/bin/manim"), bandera, "--fps", "30", f"bloques/{bloque}.py", "Bloque"],
        cwd=RAIZ,
        env={**os.environ, "PYTHONPATH": str(RAIZ)},
        check=True,
    )


def video(bloque: str, calidad: str) -> Path:
    return MEDIA / "videos" / bloque / CALIDADES[calidad][1] / "Bloque.mp4"


def duracion(ruta: Path) -> float:
    salida = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(ruta)],
        capture_output=True, text=True, check=True,
    )
    return float(salida.stdout)


def a_segundos(marca: str) -> float:
    h, m, s, ms = map(int, TIEMPO_SRT.fullmatch(marca).groups())
    return h * 3600 + m * 60 + s + ms / 1000


def a_marca(segundos: float) -> str:
    ms = round(segundos * 1000)
    return f"{ms // 3_600_000:02}:{ms // 60_000 % 60:02}:{ms // 1000 % 60:02},{ms % 1000:03}"


def subtitulos(srts: list[tuple[Path, float]]) -> str:
    """Une los .srt de cada bloque desplazándolos por el inicio del bloque."""
    entradas = []
    for ruta, inicio in srts:
        for entrada in ruta.read_text(encoding="utf-8").strip().split("\n\n"):
            lineas = entrada.splitlines()
            if len(lineas) < 3:
                continue
            desde, hasta = (a_marca(a_segundos(t.strip()) + inicio) for t in lineas[1].split("-->"))
            entradas.append(f"{desde} --> {hasta}\n" + "\n".join(lineas[2:]))
    return "\n\n".join(f"{i}\n{e}" for i, e in enumerate(entradas, 1)) + "\n"


def capitulos(titulos: list[str], duraciones: list[float]) -> str:
    partes = [";FFMETADATA1", "title=Bases de Datos II — repaso para el final"]
    inicio = 0.0
    for nombre, dur in zip(titulos, duraciones):
        partes += ["[CHAPTER]", "TIMEBASE=1/1000", f"START={round(inicio * 1000)}",
                   f"END={round((inicio + dur) * 1000)}", f"title={nombre}"]
        inicio += dur
    return "\n".join(partes) + "\n"


def unir(bloques: list[tuple[str, str]], calidad: str) -> Path:
    videos = [video(b, calidad) for b, _ in bloques]
    duraciones = [duracion(v) for v in videos]
    inicios = [sum(duraciones[:i]) for i in range(len(videos))]

    lista = SALIDA / "lista.txt"
    lista.write_text("".join(f"file '{v}'\n" for v in videos), encoding="utf-8")
    metadatos = SALIDA / "capitulos.txt"
    metadatos.write_text(capitulos([t for _, t in bloques], duraciones), encoding="utf-8")
    destino = SALIDA / ("bd2-final-repaso.mp4" if calidad == "final" else "bd2-final-repaso-borrador.mp4")
    # Los subtítulos van como .srt aparte: en MP4, ffmpeg pierde la pista de capítulos de QuickTime
    # cuando también hay una pista de subtítulos.
    destino.with_suffix(".srt").write_text(
        subtitulos([(v.with_suffix(".srt"), i) for v, i in zip(videos, inicios)]), encoding="utf-8"
    )
    subprocess.run(
        ["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(lista), "-i", str(metadatos),
         "-map", "0:v", "-map", "0:a", "-map_metadata", "1", "-map_chapters", "1", "-c", "copy", str(destino)],
        check=True,
    )
    return destino


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("bloques", nargs="*", help="bloques a incluir; por defecto, todos")
    parser.add_argument("--borrador", action="store_true")
    parser.add_argument("--sin-render", action="store_true")
    args = parser.parse_args()

    calidad = "borrador" if args.borrador else "final"
    titulos = dict(BLOQUES)
    elegidos = [(b, titulos[b]) for b in args.bloques] if args.bloques else BLOQUES

    if not args.sin_render:
        for bloque, _ in elegidos:
            renderizar(bloque, calidad)
    destino = unir(elegidos, calidad)
    print(f"{destino}  ({duracion(destino) / 60:.1f} min)")


if __name__ == "__main__":
    main()
