"""Estilo común del video: paleta, tipografías, piezas reutilizables y escena base."""

from pathlib import Path

from manim import (
    BOLD,
    DOWN,
    LEFT,
    NORMAL,
    ORIGIN,
    RIGHT,
    TAU,
    UL,
    UP,
    DR,
    Arc,
    Arrow,
    Circle,
    FadeIn,
    FadeOut,
    GrowFromCenter,
    Line,
    Mobject,
    RoundedRectangle,
    Table,
    Text,
    ValueTracker,
    VGroup,
    Write,
    config,
    linear,
)
from manim_voiceover import VoiceoverScene

from voz import VozArgentina

FONDO = "#0E1015"
TEXTO = "#ECE7DC"
TENUE = "#7D8597"
ACENTO = "#F7D96F"
BIEN = "#83C167"
MAL = "#FC6255"

RELACIONAL = "#58C4DD"
MONGO = "#83C167"
CASSANDRA = "#A98BD3"
NEO4J = "#5CD0B3"
REDIS = "#E07AA5"
DYNAMO = "#FF9F43"

COLOR_CA = "#3F8FD2"
COLOR_CP = "#E5735C"
COLOR_AP = "#83C167"

FUENTE = "Avenir Next"
MONO = "Menlo"


def texto(s: str, tam: float = 34, color: str = TEXTO, peso: str = NORMAL) -> Text:
    return Text(s, font=FUENTE, font_size=tam, color=color, weight=peso)


def mono(s: str, tam: float = 26, color: str = TEXTO) -> Text:
    return Text(s, font=MONO, font_size=tam, color=color)


def titulo(s: str, color: str = TEXTO) -> Text:
    return texto(s, 40, color, BOLD).to_corner(UL, buff=0.55)


def caja(etiqueta: str, color: str, ancho: float = 2.6, alto: float = 1.0, tam: float = 28) -> VGroup:
    rect = RoundedRectangle(
        corner_radius=0.15, width=ancho, height=alto, stroke_color=color, fill_color=color, fill_opacity=0.15
    )
    return VGroup(rect, texto(etiqueta, tam).move_to(rect))


def nodo(etiqueta: str, color: str, radio: float = 0.45, tam: float = 26) -> VGroup:
    circulo = Circle(radius=radio, stroke_color=color, fill_color=color, fill_opacity=0.2)
    return VGroup(circulo, texto(etiqueta, tam).move_to(circulo))


def flecha(desde: Mobject, hasta: Mobject, color: str = TENUE) -> Arrow:
    return Arrow(desde.get_center(), hasta.get_center(), buff=0.55, color=color, stroke_width=4)


def sello(letra: str, color: str, tam: float = 30) -> VGroup:
    signo = texto(letra, tam, color, BOLD)
    marco = RoundedRectangle(
        corner_radius=0.1, width=max(0.6, signo.width + 0.3), height=0.6, stroke_color=color
    ).move_to(signo)
    return VGroup(marco, signo)


def veredicto(verdadero: bool, tam: float = 30) -> VGroup:
    return sello("V" if verdadero else "F", BIEN if verdadero else MAL, tam)


def tabla(filas: list[list[str]], tam: float = 24, color_encabezado: str = ACENTO) -> Table:
    """La primera fila es el encabezado."""
    t = Table(
        filas[1:],
        col_labels=[texto(c, tam, color_encabezado, BOLD) for c in filas[0]],
        element_to_mobject=lambda s: texto(s, tam),
        line_config={"stroke_color": TENUE, "stroke_width": 1.5},
        h_buff=0.6,
        v_buff=0.3,
    )
    return t


def _en_renglon(s: str, tam: float, color: str, peso: str, x_izq: float, y: float) -> Text:
    """Texto ubicado por su renglón y no por su contorno, para que todos compartan la línea de base.

    Un puntal «Ág» (acento y descendente) fija la altura de la caja mientras se ubica, y después se quita.
    """
    t = texto(s + "Ág", tam, color, peso)
    t.move_to([x_izq, y, 0], aligned_edge=LEFT)
    t.remove(*t.submobjects[-2:])
    return t


def columna(encabezado: str, color: str, marca: str, items: list[str], tam: float = 28) -> VGroup:
    """Encabezado y una línea por ítem, a paso fijo desde y = 0.

    `columna[0]` es el encabezado y `columna[1:]` los ítems, cada uno `VGroup(marca, texto)`.
    """
    paso = tam / 28 * 0.62
    cabeza = _en_renglon(encabezado, tam + 4, color, BOLD, 0, 0)
    filas = []
    for k, item in enumerate(items):
        y = -paso * (k + 1.15)
        signo = _en_renglon(marca, tam, color, BOLD, 0.15, y)
        filas.append(VGroup(signo, _en_renglon(item, tam, TEXTO, NORMAL, 0.6, y)))
    return VGroup(cabeza, *filas)


def _dos_columnas(izquierda: VGroup, derecha: VGroup, ancho_max: float = 12.6) -> VGroup:
    derecha.shift(RIGHT * (izquierda.get_right()[0] + 1.2 - derecha.get_left()[0]))
    par = VGroup(izquierda, derecha).move_to(ORIGIN)
    if par.width > ancho_max:
        par.scale_to_fit_width(ancho_max)
    return par


def balance(gana: list[str], resigna: list[str], tam: float = 28) -> VGroup:
    """Qué gana y qué resigna un motor, en dos columnas."""
    return _dos_columnas(columna("Gana", BIEN, "+", gana, tam), columna("Resigna", MAL, "−", resigna, tam))


def cuando(si: list[str], no: list[str], tam: float = 28) -> VGroup:
    """Para qué casos conviene un motor y para cuáles no, en dos columnas."""
    return _dos_columnas(columna("Usalo para", BIEN, "●", si, tam), columna("Evitalo para", MAL, "●", no, tam))


class EscenaBD2(VoiceoverScene):
    def setup(self) -> None:
        # Cada bloque guarda su voz y sus textos en carpetas propias: las cachés de Manim y de
        # manim-voiceover no admiten varios procesos escribiendo a la vez, y así los bloques se
        # pueden renderizar en paralelo.
        bloque = Path(config.input_file).stem
        config.text_dir = str(Path(config.media_dir) / "texts" / bloque)
        self.set_speech_service(VozArgentina(cache_dir=Path(config.media_dir) / "voiceovers" / bloque))

    def tarjeta(self, acto: str, nombre: str) -> None:
        etiqueta = texto(acto, 28, TENUE)
        grande = texto(nombre, 60, TEXTO, BOLD)
        linea = Line(LEFT * 3, RIGHT * 3, color=ACENTO)
        grupo = VGroup(etiqueta, grande, linea).arrange(DOWN, buff=0.35)
        self.play(FadeIn(etiqueta, shift=UP * 0.2), Write(grande), GrowFromCenter(linea), run_time=1.5)
        self.wait(1.0)
        self.play(FadeOut(grupo), run_time=0.6)

    def pausa_y_pensa(self, segundos: float = 5) -> None:
        restante = ValueTracker(1)
        reloj = Arc(radius=0.28, start_angle=TAU / 4, angle=TAU, color=ACENTO, stroke_width=6)
        rotulo = texto("Pausá y pensá", 30, ACENTO, BOLD)
        grupo = VGroup(reloj, rotulo).arrange(RIGHT, buff=0.3).to_corner(DR, buff=0.55)
        centro = reloj.get_center()
        reloj.add_updater(
            lambda a: a.become(
                Arc(radius=0.28, start_angle=TAU / 4, angle=TAU * max(restante.get_value(), 1e-3),
                    arc_center=centro, color=ACENTO, stroke_width=6)
            )
        )
        self.play(FadeIn(grupo), run_time=0.4)
        self.play(restante.animate.set_value(0), run_time=segundos, rate_func=linear)
        reloj.clear_updaters()
        self.play(FadeOut(grupo), run_time=0.4)

    def limpiar(self, run_time: float = 0.6) -> None:
        if self.mobjects:
            self.play(*[FadeOut(m) for m in self.mobjects], run_time=run_time)
