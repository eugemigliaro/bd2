"""Estilo, componentes y narración compartidos por todas las escenas.

La narración se sintetiza con Piper (voz es_AR) en el momento de renderizar y
queda en caché en build/voz/. Cada `with self.voz("..."):` agrega el audio en
el instante actual de la escena y, al salir del bloque, espera lo que falte
para que termine de hablar. Así las animaciones del bloque quedan sincronizadas
con lo que se dice. Los subtítulos de cada escena se guardan en build/subs/.

Sintaxis del texto narrado: `{lo que se muestra|lo que se dice}` permite que el
subtítulo diga "ZRANGEBYSCORE" y la voz lo pronuncie bien.
"""

import hashlib
import json
import os
import re
import subprocess
import wave
from pathlib import Path

from manim import *

RAIZ = Path(__file__).resolve().parent
BUILD = RAIZ / "build"
AUDIO = BUILD / "voz"
SUBS = BUILD / "subs"
MODELO_VOZ = Path.home() / ".local/share/piper/voces/es_AR-daniela-high.onnx"
PIPER = Path.home() / ".local/bin/piper"
VELOCIDAD = 0.94  # length_scale de Piper: < 1 habla más rápido
PAUSA_ORACION = 0.22
PAUSA_SEGMENTO = 0.3

# ---------------------------------------------------------------- estilo

FONDO = "#0E1117"
TEXTO = "#ECEFF4"
TENUE = "#8B93A7"
MUY_TENUE = "#4C5466"
MONGO = "#62C370"
REDIS = "#EF6A5E"
AMARILLO = "#F4C95D"
AZUL = "#58C4DD"
VIOLETA = "#B79CED"
NARANJA = "#F0A35E"
VERDE = "#7FD48A"
ROJO = "#EF6A5E"

SERIF = "P052"
MONO = "Ubuntu Mono"
SIMBOLOS = "DejaVu Sans"

config.background_color = FONDO


def T(texto, size=36, color=TEXTO, **kw):
    """Texto de prosa."""
    return Text(texto, font=SERIF, font_size=size, color=color, **kw)


def M(texto, size=28, color=TEXTO, **kw):
    """Texto monoespaciado (claves, comandos, ids)."""
    return Text(texto, font=MONO, font_size=size, color=color, **kw)


def tilde(size=40, color=VERDE):
    return Text("✔", font=SIMBOLOS, font_size=size, color=color)


def cruz(size=40, color=ROJO):
    return Text("✘", font=SIMBOLOS, font_size=size, color=color)


def apagado(color, factor=0.18):
    return interpolate_color(ManimColor(FONDO), ManimColor(color), factor)


def caja(mob, color=TEXTO, buff=0.25, relleno=0.12, radio=0.15, grosor=2):
    return SurroundingRectangle(mob, color=color, buff=buff, corner_radius=radio,
                                stroke_width=grosor, fill_color=color, fill_opacity=relleno)


def cita(texto):
    """Referencia al material de la cátedra, abajo a la derecha."""
    return T(texto, 20, TENUE, slant=ITALIC).to_corner(DR, buff=0.3)


def complemento(texto="complemento: documentación oficial"):
    return T(texto, 20, TENUE, slant=ITALIC).to_corner(DR, buff=0.3)


def cilindro(nombre, color, ancho=2.6, alto=2.6, sub=None, size=34):
    """Ícono de base de datos: cilindro con nombre."""
    eh = ancho * 0.3
    relleno = apagado(color, 0.22)
    cuerpo = Rectangle(width=ancho, height=alto, stroke_width=0, fill_color=relleno, fill_opacity=1)
    fondo = Ellipse(width=ancho, height=eh, stroke_width=0, fill_color=relleno, fill_opacity=1)
    fondo.move_to(cuerpo.get_bottom())
    lados = VGroup(Line(cuerpo.get_corner(UL), cuerpo.get_corner(DL)),
                   Line(cuerpo.get_corner(UR), cuerpo.get_corner(DR)))
    lados.set_stroke(color, 3)

    def arco_inferior(y):
        a = Arc(radius=ancho / 2, start_angle=PI, angle=PI)
        a.stretch_to_fit_height(eh / 2)
        a.move_to([cuerpo.get_x(), y, 0], aligned_edge=UP)
        return a

    base = arco_inferior(cuerpo.get_bottom()[1]).set_stroke(color, 3)
    anillos = VGroup(*(arco_inferior(cuerpo.get_bottom()[1] + alto * f) for f in (1 / 3, 2 / 3)))
    anillos.set_stroke(color, 2, opacity=0.45)
    tapa = Ellipse(width=ancho, height=eh, stroke_color=color, stroke_width=3,
                   fill_color=apagado(color, 0.38), fill_opacity=1).move_to(cuerpo.get_top())
    etiqueta = T(nombre, size, color).move_to(cuerpo.get_center() + DOWN * 0.05)
    if etiqueta.width > ancho * 0.9:
        etiqueta.scale_to_fit_width(ancho * 0.9)
    grupo = VGroup(cuerpo, fondo, anillos, base, lados, tapa, etiqueta)
    if sub:
        s = T(sub, size * 0.55, TENUE).next_to(etiqueta, DOWN, buff=0.15)
        if s.width > ancho * 0.92:
            s.scale_to_fit_width(ancho * 0.92)
        grupo.add(s)
    grupo.etiqueta = etiqueta
    return grupo


ANCHO_MAX = 13.4


def codigo(texto, lenguaje="python", size=22, borde=MUY_TENUE, numeros=False, desde=1):
    """Bloque de código con resaltado de sintaxis."""
    c = Code(code_string=texto.strip("\n"), language=lenguaje, formatter_style="monokai",
             add_line_numbers=numeros, line_numbers_from=desde,
             background_config={"stroke_color": borde, "stroke_width": 2, "fill_color": "#161A22",
                                "fill_opacity": 1, "corner_radius": 0.15, "buff": 0.25},
             paragraph_config={"font": MONO, "font_size": size, "line_spacing": 0.6})
    if c.width > ANCHO_MAX:
        c.scale_to_fit_width(ANCHO_MAX)
    return c


def marco_lineas(code, desde, hasta=None, color=AMARILLO):
    """Rectángulo que abarca las líneas [desde, hasta] (0-indexadas) de un `codigo`."""
    hasta = desde if hasta is None else hasta
    lineas = VGroup(*code.code_lines[desde:hasta + 1])
    ancho = code.background.width - 0.12
    r = Rectangle(width=ancho, height=lineas.height + 0.14, stroke_color=color, stroke_width=2,
                  fill_color=color, fill_opacity=0.1)
    r.move_to([code.background.get_x(), lineas.get_y(), 0])
    return r


def documento(texto, color=MONGO, size=22, titulo=None):
    """Documento JSON de MongoDB como bloque de código con borde de color."""
    d = codigo(texto, "javascript", size=size, borde=color)
    if titulo:
        t = M(titulo, size * 0.9, color).next_to(d, UP, buff=0.12, aligned_edge=LEFT)
        return VGroup(t, d)
    return d


def tabla(encabezado, filas, anchos, size=24, alto=0.55, color_enc=AMARILLO, mono=None):
    """Tabla simple: VGroup con .enc, .filas (lista de VGroup) y .lineas.

    `mono` es el conjunto de índices de columna en monoespaciado.
    """
    mono = mono or set()
    xs = [0]
    for a in anchos[:-1]:
        xs.append(xs[-1] + a)
    total = sum(anchos)

    def celda(texto, j, color=TEXTO, enc=False):
        if isinstance(texto, Mobject):
            m = texto
        elif texto == "":
            return VectorizedPoint()
        elif j in mono and not enc:
            m = M(texto, size, color)
        else:
            m = T(texto, size, color, weight=BOLD if enc else NORMAL)
        if m.width > anchos[j] - 0.2:
            m.scale_to_fit_width(anchos[j] - 0.2)
        return m

    def fila(valores, y, color=TEXTO, enc=False):
        g = VGroup()
        for j, v in enumerate(valores):
            m = celda(v, j, color, enc)
            m.move_to([xs[j] + 0.1, y, 0], aligned_edge=LEFT)
            m.set_y(y)
            g.add(m)
        return g

    enc = fila(encabezado, 0, color_enc, enc=True)
    lineas = VGroup(Line([0, -alto / 2, 0], [total, -alto / 2, 0], stroke_width=2, color=TENUE))
    cuerpo = []
    for i, valores in enumerate(filas):
        cuerpo.append(fila(valores, -(i + 1) * alto))
    t = VGroup(enc, lineas, *cuerpo)
    t.enc, t.filas, t.lineas = enc, cuerpo, lineas
    t.move_to(ORIGIN)
    return t


def flecha(a, b, color=TEXTO, buff=0.1, **kw):
    return Arrow(a, b, buff=buff, color=color, stroke_width=4, max_tip_length_to_length_ratio=0.15, **kw)


def lote_visual(id_lote, vence, unidades, escala=0.04, color=REDIS, vencido=False, ancho_max=None):
    """Lote como fila: id, vencimiento y barra de unidades."""
    color_barra = MUY_TENUE if vencido else color
    nombre = M(id_lote, 26, TENUE if vencido else TEXTO)
    fecha = M(vence, 22, ROJO if vencido else TENUE)
    ancho = max(unidades * escala, 0.02)
    barra = Rectangle(width=ancho, height=0.32, stroke_width=0, fill_color=color_barra, fill_opacity=0.85)
    numero = M(str(unidades), 24, TEXTO)
    g = VGroup(nombre, fecha, barra, numero)
    nombre.move_to(ORIGIN, aligned_edge=LEFT)
    fecha.next_to(nombre, RIGHT, buff=0.35)
    barra.next_to(fecha, RIGHT, buff=0.35)
    numero.next_to(barra, RIGHT, buff=0.15)
    g.nombre, g.fecha, g.barra, g.numero = nombre, fecha, barra, numero
    g.unidades, g.escala = unidades, escala
    return g


# ---------------------------------------------------------------- narración

_MARCA = re.compile(r"\{([^|}]*)\|([^}]*)\}")

# Pronunciación: Piper fonetiza en español, así que los términos en inglés se
# escriben como suenan. Se aplican en orden, solo a lo que se dice.
_PRONUNCIACION = [
    (r"\$\$NOW", "náu"),
    (r"\$lookup|\blookup\b", "lúcap"),
    (r"\$unionWith", "iúnion uíz"),
    (r"\$setWindowFields", "set uíndou fíilds"),
    (r"\$dateFromParts", "déit from parts"),
    (r"\$jsonSchema", "yéison esquema"),
    (r"\$limit", "límit"),
    (r"\$size", "sáiz"),
    (r"\$unwind", "anuáind"),
    (r"\$group", "grup"),
    (r"\$inc\b", "inc"),
    (r"\$rank", "rank"),
    (r"\$in\b", "in"),
    (r"\$match", "match"),
    (r"\$", ""),
    (r"\bMongoDB\b", "Mongo de be"),
    (r"\bDynamoDB\b", "Dínamo de be"),
    (r"\bNeo4j\b", "Neo for yei"),
    (r"\bLua\b", "Lúa"),
    (r"\bscripts\b", "escrips"),
    (r"\bscript\b", "escrip"),
    (r"\bsorted sets\b", "sórted sets"),
    (r"\bsorted set\b", "sórted set"),
    (r"\bhashes\b", "jashes"),
    (r"\bhash tags\b", "jash tags"),
    (r"\bhash\b", "jash"),
    (r"\bpipelines\b", "páiplains"),
    (r"\bpipeline\b", "páiplain"),
    (r"\bcommit\b", "cómit"),
    (r"\bAOF\b", "a o efe"),
    (r"\bappendfsync\b", "ápend efe sinc"),
    (r"\bfsync\b", "efe sinc"),
    (r"\balways\b", "ólgueis"),
    (r"\beverysec\b", "évri sec"),
    (r"\breplica set\b", "réplica set"),
    (r"\bZRANGEBYSCORE\b", "zeta range bai escór"),
    (r"\bHINCRBY\b", "jache incr bai"),
    (r"\bHGET\b", "jache get"),
    (r"\bEXEC\b", "exec"),
    (r"\bWATCH\b", "uátch"),
    (r"\brollback\b", "rólbac"),
    (r"\bleft outer join\b", "left áuter yóin"),
    (r"\bjoins\b", "yóins"),
    (r"\bjoin\b", "yóin"),
    (r"\bUNION ALL\b", "iúnion ol"),
    (r"\bunion all\b", "iúnion ol"),
    (r"\bRANK\b", "rank"),
    (r"\bPython\b", "Páizon"),
    (r"\bpymongo\b", "pai mongo"),
    (r"\bCodespaces\b", "Cóudspeisis"),
    (r"\bDocker Compose\b|\bdocker compose\b", "dóquer compóus"),
    (r"\bhealthcheck\b", "jelz chec"),
    (r"\bwith_transaction\b", "uíz tránsacshon"),
    (r"\bCluster\b", "clóster"),
    (r"\bscore\b", "escór"),
    (r"\bACID\b", "ácid"),
    (r"\bABM\b", "a be eme"),
    (r"\bCSV\b", "ce ese ve"),
    (r"\bUTC\b", "u te ce"),
    (r"\bSQL\b", "ese cu ele"),
    (r"\bFEFO\b", "fefo"),
    (r"\bmock\b", "moc"),
    (r"\bupdate\b", "ápdeit"),
    (r"\binsert\b", "ínsert"),
    (r"\bfind\b", "fáind"),
    (r"\bviews?\b", "viú"),
    (r"\bset\b", "set"),
    (r"\bsets\b", "sets"),
    (r"\bmatchea\b", "mátchea"),
    (r"\bbatch\b", "batch"),
    (r"\babort\b", "abort"),
    (r"\bDate\b", "déit"),
    (r"\bnull\b", "nal"),
    (r"\bthrottling\b", "zróttling"),
    (r"\bid\b", "aidí"),
    (r"\bids\b", "aidís"),
    (r"\b_id\b", "anderscor aidí"),
    (r"--hoy", "guión guión hoy"),
    (r"\+inf\b", "más infinito"),
    (r"-inf\b", "menos infinito"),
    (r"→", ", "),
    (r"—", ", "),
    (r"\bMB\b", "megas"),
]


def mostrar(texto: str) -> str:
    return _MARCA.sub(r"\1", texto)


def decir(texto: str) -> str:
    t = _MARCA.sub(r"\2", texto)
    for patron, reemplazo in _PRONUNCIACION:
        t = re.sub(patron, reemplazo, t)
    return re.sub(r"\s+", " ", t).strip()


def _oraciones(texto: str) -> list[str]:
    """Separa en oraciones sin cortar dentro de una marca {a|b}."""
    partes, actual, profundidad = [], "", 0
    i = 0
    while i < len(texto):
        ch = texto[i]
        actual += ch
        profundidad += ch == "{"
        profundidad -= ch == "}"
        if ch in ".?!:" and profundidad == 0 and (i + 1 == len(texto) or texto[i + 1] == " "):
            partes.append(actual.strip())
            actual = ""
        i += 1
    if actual.strip():
        partes.append(actual.strip())
    # Une fragmentos muy cortos con el siguiente para que el subtítulo no parpadee.
    unidas = []
    for p in partes:
        if unidas and len(mostrar(unidas[-1])) < 18:
            unidas[-1] += " " + p
        else:
            unidas.append(p)
    return unidas


def _sintetizar(frase: str) -> Path:
    clave = hashlib.sha1(f"{VELOCIDAD}|{frase}".encode()).hexdigest()[:16]
    destino = AUDIO / f"o_{clave}.wav"
    if not destino.exists():
        AUDIO.mkdir(parents=True, exist_ok=True)
        tmp = AUDIO / f"tmp_{clave}_{os.getpid()}.wav"
        subprocess.run([str(PIPER), "-m", str(MODELO_VOZ), "-f", str(tmp), "--length-scale", str(VELOCIDAD)],
                       input=frase.encode(), check=True, capture_output=True)
        tmp.replace(destino)
    return destino


def _leer(path: Path):
    with wave.open(str(path)) as w:
        return w.getparams(), w.readframes(w.getnframes())


def segmento(texto: str):
    """Sintetiza `texto` oración por oración. Devuelve (wav, duración, [(ini, fin, subtítulo)])."""
    oraciones = _oraciones(texto)
    clave = hashlib.sha1(f"{VELOCIDAD}|{PAUSA_ORACION}|{texto}".encode()).hexdigest()[:16]
    destino = AUDIO / f"s_{clave}.wav"
    partes, cuadros, params = [], [], None
    t = 0.0
    for o in oraciones:
        p, datos = _leer(_sintetizar(decir(o)))
        params = params or p
        dur = len(datos) / (p.sampwidth * p.nchannels) / p.framerate
        partes.append((t, t + dur, mostrar(o)))
        cuadros.append(datos)
        t += dur
        silencio = int(PAUSA_ORACION * p.framerate) * p.sampwidth * p.nchannels
        cuadros.append(b"\x00" * silencio)
        t += PAUSA_ORACION
    if not destino.exists():
        tmp = AUDIO / f"tmp_{clave}_{os.getpid()}.wav"
        with wave.open(str(tmp), "wb") as w:
            w.setparams(params)
            w.writeframes(b"".join(cuadros[:-1]))
        tmp.replace(destino)
    return destino, t - PAUSA_ORACION, partes


class _Voz:
    def __init__(self, escena, texto):
        self.escena, self.texto = escena, texto

    def __enter__(self):
        e = self.escena
        self.wav, self.dur, partes = segmento(self.texto)
        self.t0 = e.renderer.time
        e.add_sound(str(self.wav))
        for ini, fin, sub in partes:
            e._subs.append([self.t0 + ini, self.t0 + fin, sub])
        return self

    @property
    def transcurrido(self):
        return self.escena.renderer.time - self.t0

    def resto(self, minimo=0.4):
        """Tiempo que queda de audio (para estirar la última animación del bloque)."""
        return max(minimo, self.dur - self.transcurrido)

    def __exit__(self, tipo, *_):
        if tipo is None:
            falta = self.dur - self.transcurrido
            if falta > 0.02:
                self.escena.wait(falta)
            self.escena.wait(PAUSA_SEGMENTO)
        return False


class Escena(Scene):
    """Escena narrada. Las subclases implementan `construct` usando `self.voz`."""

    def setup(self):
        self._subs = []
        # Caché de textos propia de cada escena: varias escenas se renderizan en
        # paralelo y compartir la carpeta produce condiciones de carrera.
        textos = BUILD / "textos" / type(self).__name__
        textos.mkdir(parents=True, exist_ok=True)
        config.text_dir = str(textos)

    def voz(self, texto):
        return _Voz(self, texto)

    def tear_down(self):
        SUBS.mkdir(parents=True, exist_ok=True)
        datos = {"duracion": self.renderer.time, "subs": self._subs}
        (SUBS / f"{type(self).__name__}.json").write_text(json.dumps(datos, ensure_ascii=False, indent=1))

    # -- utilidades visuales

    def titulo_capitulo(self, numero, titulo, subtitulo=None):
        """Carátula de capítulo; deja el título como encabezado arriba a la izquierda."""
        num = T(str(numero), 110, AMARILLO)
        tit = T(titulo, 60)
        grupo = VGroup(num, tit).arrange(DOWN, buff=0.4)
        if subtitulo:
            sub = T(subtitulo, 32, TENUE).next_to(tit, DOWN, buff=0.35)
            grupo.add(sub)
        grupo.move_to(ORIGIN)
        self.play(FadeIn(num, shift=UP * 0.3), Write(tit), run_time=1.4)
        if subtitulo:
            self.play(FadeIn(sub), run_time=0.6)
        self.wait(0.8)
        enc = self.encabezado(f"{numero} · {titulo}", animar=False)
        self.play(FadeOut(grupo, shift=UP * 0.3), FadeIn(enc), run_time=0.9)
        return enc

    def encabezado(self, texto, animar=True):
        t = T(texto, 30, TENUE).to_corner(UL, buff=0.4)
        linea = Line(t.get_corner(DL) + DOWN * 0.1, t.get_corner(DR) + DOWN * 0.1, stroke_width=1.5, color=MUY_TENUE)
        g = VGroup(t, linea)
        self.enc = g
        if animar:
            self.play(FadeIn(g), run_time=0.6)
        return g

    def limpiar(self, *conservar, run_time=0.8):
        familia = set()
        for c in conservar:
            familia.update(c.get_family())
        quitar = [m for m in self.mobjects if m not in familia]
        if quitar:
            self.play(*(FadeOut(m) for m in quitar), run_time=run_time)
