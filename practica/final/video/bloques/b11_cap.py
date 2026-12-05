from manim import *

from estilo import *

ARENA = "#C9A66B"
MADERA = "#8B6B4A"


def servidor(color: str, escala: float = 1.0) -> VGroup:
    cuerpo = RoundedRectangle(corner_radius=0.1, width=1.0, height=1.4, stroke_color=color,
                              fill_color=color, fill_opacity=0.15)
    ranuras = VGroup(*[Line(LEFT * 0.3, RIGHT * 0.3, color=color, stroke_width=3) for _ in range(3)])
    ranuras.arrange(DOWN, buff=0.28).move_to(cuerpo)
    return VGroup(cuerpo, ranuras).scale(escala)


def venn() -> tuple[VGroup, Circle, Circle, Circle]:
    c = Circle(radius=1.8, color=TEXTO, stroke_width=3).move_to(UP * 1.0)
    a = Circle(radius=1.8, color=TEXTO, stroke_width=3).move_to(LEFT * 1.1 + DOWN * 0.9)
    p = Circle(radius=1.8, color=TEXTO, stroke_width=3).move_to(RIGHT * 1.1 + DOWN * 0.9)
    etiquetas = VGroup(
        texto("Consistencia", 24).move_to(c.get_center() + UP * 0.8),
        texto("Disponibilidad", 24).move_to(a.get_center() + LEFT * 0.62 + DOWN * 0.62),
        texto("Partición", 24).move_to(p.get_center() + RIGHT * 0.66 + DOWN * 0.62),
    )
    return VGroup(c, a, p, etiquetas), c, a, p


def persona() -> VGroup:
    cabeza = Circle(radius=0.17, color=TEXTO, stroke_width=4)
    cuerpo = Line(ORIGIN, DOWN * 0.55, color=TEXTO, stroke_width=4).next_to(cabeza, DOWN, buff=0)
    brazos = Line(LEFT * 0.28, RIGHT * 0.28, color=TEXTO, stroke_width=4).move_to(cuerpo.get_top() + DOWN * 0.18)
    cadera = cuerpo.get_bottom()
    piernas = VGroup(Line(cadera, cadera + DL * 0.3, color=TEXTO, stroke_width=4),
                     Line(cadera, cadera + DR * 0.3, color=TEXTO, stroke_width=4))
    return VGroup(cabeza, cuerpo, brazos, piernas)


def isla() -> VGroup:
    arena = Ellipse(width=3.2, height=0.8, stroke_width=0, fill_color=ARENA, fill_opacity=0.85)
    base = arena.get_top() + LEFT * 0.6
    tope = base + UP * 1.7 + RIGHT * 0.25
    tronco = ArcBetweenPoints(base, tope, angle=-0.3, color=MADERA, stroke_width=9)
    hojas = VGroup(*[
        ArcBetweenPoints(tope, tope + direccion, angle=angulo, color=BIEN, stroke_width=7)
        for direccion, angulo in [(LEFT * 0.9 + DOWN * 0.3, 0.8), (RIGHT * 0.9 + DOWN * 0.3, -0.8),
                                  (LEFT * 0.5 + UP * 0.35, 0.5), (RIGHT * 0.5 + UP * 0.35, -0.5)]
    ])
    naufrago = persona().next_to(arena.get_top() + RIGHT * 0.55, UP, buff=-0.05)
    return VGroup(arena, tronco, hojas, naufrago)


def ciudad() -> VGroup:
    edificios = VGroup(*[
        Rectangle(width=0.5, height=h, stroke_color=RELACIONAL, fill_color=RELACIONAL, fill_opacity=0.2)
        for h in (1.0, 1.6, 1.2, 2.0, 0.8)
    ]).arrange(RIGHT, buff=0.08, aligned_edge=DOWN)
    return VGroup(edificios, texto("el mundo", 24, TENUE).next_to(edificios, DOWN, buff=0.2))


def barco() -> VGroup:
    casco = Polygon(LEFT * 0.75, RIGHT * 0.75, RIGHT * 0.5 + DOWN * 0.35, LEFT * 0.5 + DOWN * 0.35,
                    stroke_width=0, fill_color=MADERA, fill_opacity=1)
    mastil = Line(ORIGIN, UP * 1.1, color=TEXTO, stroke_width=3)
    vela = Polygon(UP * 1.05, UP * 0.15, RIGHT * 0.6 + UP * 0.15, stroke_width=0, fill_color=TEXTO, fill_opacity=0.85)
    return VGroup(casco, mastil, vela)


def botella() -> VGroup:
    cuerpo = RoundedRectangle(corner_radius=0.08, width=0.42, height=0.2, stroke_color=BIEN,
                              fill_color=BIEN, fill_opacity=0.3)
    pico = Rectangle(width=0.14, height=0.08, stroke_color=BIEN).next_to(cuerpo, RIGHT, buff=0)
    return VGroup(cuerpo, pico)


class Bloque(EscenaBD2):
    def construct(self):
        self.tarjeta("II · Escalar rompe cosas", "CAP y BASE")
        self.precio()
        self.tres_propiedades()
        self.dos_nodos()
        self.clasificacion()
        self.naufrago()
        self.acid_base()

    def precio(self):
        uno = servidor(RELACIONAL, 1.3)
        muchos = VGroup(*[servidor(NEO4J, 0.75) for _ in range(5)]).arrange(RIGHT, buff=0.6)
        cap = texto("CAP", 110, ACENTO, BOLD)
        with self.voiceover(
            text="Hasta acá, una sola base de datos nos daba todas las garantías. "
            "<bookmark mark='M'/>Pero cuando los datos ya no entran en una máquina, los repartimos en muchas. "
            "<bookmark mark='P'/>Y repartir tiene un precio. Ese precio tiene nombre: el teorema CAP."
        ):
            self.play(FadeIn(uno, scale=0.9))
            self.wait_until_bookmark("M")
            self.play(ReplacementTransform(VGroup(*[uno.copy() for _ in range(5)]), muchos), FadeOut(uno))
            self.wait_until_bookmark("P")
            self.play(muchos.animate.to_edge(DOWN, buff=1.0), FadeIn(cap, scale=1.2))
        self.limpiar()

    def tres_propiedades(self):
        grupo, c, a, p = venn()
        grupo.shift(DOWN * 0.3)
        centro = Intersection(Intersection(c, a), p, stroke_width=0, fill_color=MAL, fill_opacity=0.7)
        cruz = Cross(stroke_color=MAL, scale_factor=0.35).next_to(centro, RIGHT, buff=0.15)
        titulo_cap = titulo("Teorema CAP")
        with self.voiceover(
            text="CAP habla de tres propiedades. "
            "<bookmark mark='C'/>Consistencia: una vez que un dato se escribe, todos los usuarios lo ven actualizado. "
            "<bookmark mark='A'/>Disponibilidad: el sistema responde siempre, sin interrupciones. "
            "<bookmark mark='P'/>Y tolerancia a particiones: la operación se completa aunque falle parte de la red. "
            "<bookmark mark='T'/>El teorema dice que, en un sistema distribuido, no se pueden garantizar las tres a la vez."
        ):
            self.play(Write(titulo_cap))
            for marca, circulo, etiqueta in zip("CAP", (c, a, p), grupo[3]):
                self.wait_until_bookmark(marca)
                self.play(Create(circulo), FadeIn(etiqueta))
            self.wait_until_bookmark("T")
            self.play(FadeIn(centro), Create(cruz))
        self.limpiar()

    def dos_nodos(self):
        nodo_a = nodo("A", NEO4J, 0.55, 32).move_to(LEFT * 3.2)
        nodo_b = nodo("B", NEO4J, 0.55, 32).move_to(RIGHT * 3.2)
        enlace = Line(nodo_a.get_right(), nodo_b.get_left(), color=TENUE, stroke_width=4)
        valor_a = mono("x = 1", 28).next_to(nodo_a, DOWN, buff=0.3)
        valor_b = mono("x = 1", 28).next_to(nodo_b, DOWN, buff=0.3)
        cliente_1 = caja("cliente", TENUE, 1.8, 0.7, 24).move_to(LEFT * 3.2 + UP * 2.4)
        cliente_2 = caja("cliente", TENUE, 1.8, 0.7, 24).move_to(RIGHT * 3.2 + UP * 2.4)
        escritura = Arrow(cliente_1.get_bottom(), nodo_a.get_top(), buff=0.1, color=ACENTO, stroke_width=4)
        nuevo_a = mono("x = 2", 28, ACENTO).move_to(valor_a)
        mensaje = Dot(nodo_a.get_right(), color=ACENTO, radius=0.09)
        corte = Cross(stroke_color=MAL, scale_factor=0.25).move_to(enlace.get_center())
        rotulo_corte = texto("partición", 24, MAL).next_to(corte, DOWN, buff=0.25)
        pregunta = Arrow(cliente_2.get_bottom(), nodo_b.get_top(), buff=0.1, color=TEXTO, stroke_width=4)
        signo = mono("¿x?", 26).next_to(pregunta, RIGHT, buff=0.15)
        respuesta = mono("x = 1", 26, COLOR_AP).next_to(pregunta, LEFT, buff=0.15)
        sello_ap = sello("AP", COLOR_AP).next_to(cliente_2, RIGHT, buff=0.3)
        espera = mono("…", 40, COLOR_CP).next_to(pregunta, LEFT, buff=0.2)
        sello_cp = sello("CP", COLOR_CP).next_to(cliente_2, RIGHT, buff=0.3)

        with self.voiceover(
            text="Veámoslo con dos nodos que guardan una copia del mismo dato: equis vale uno. "
            "<bookmark mark='W'/>Un cliente escribe equis igual a dos en el nodo A. "
            "<bookmark mark='R'/>A intenta avisarle a B, <bookmark mark='X'/>pero justo se corta la red. "
            "<bookmark mark='Q'/>Ahora otro cliente le pregunta a B cuánto vale equis."
        ):
            self.play(FadeIn(nodo_a), FadeIn(nodo_b), Create(enlace), FadeIn(valor_a), FadeIn(valor_b))
            self.wait_until_bookmark("W")
            self.play(FadeIn(cliente_1), GrowArrow(escritura))
            self.play(ReplacementTransform(valor_a, nuevo_a))
            self.wait_until_bookmark("R")
            self.play(FadeIn(mensaje), mensaje.animate.move_to(enlace.get_center() + LEFT * 0.4), run_time=0.8)
            self.wait_until_bookmark("X")
            self.play(Create(corte), enlace.animate.set_color(MAL), FadeOut(mensaje), FadeIn(rotulo_corte))
            self.wait_until_bookmark("Q")
            self.play(FadeIn(cliente_2), GrowArrow(pregunta), FadeIn(signo))

        with self.voiceover(
            text="B tiene dos opciones. "
            "<bookmark mark='AP'/>Puede responder uno: está disponible, pero el dato es viejo. Eso es AP. "
            "<bookmark mark='CP'/>O puede no responder hasta que vuelva la conexión: es consistente, "
            "pero no está disponible. Eso es CP."
        ):
            self.play(Indicate(nodo_b, color=ACENTO))
            self.wait_until_bookmark("AP")
            self.play(FadeIn(respuesta, shift=UP * 0.3), FadeIn(sello_ap))
            self.wait_until_bookmark("CP")
            self.play(FadeOut(respuesta), FadeOut(sello_ap))
            self.play(FadeIn(espera), FadeIn(sello_cp))
        self.limpiar()

        unico = servidor(COLOR_CA, 1.3)
        sello_ca = sello("CA", COLOR_CA).next_to(unico, RIGHT, buff=0.4)
        with self.voiceover(
            text="¿Y CA? Solo es posible si la red nunca se parte. "
            "<bookmark mark='U'/>En la práctica, eso es no distribuir: un único servidor."
        ):
            self.wait_until_bookmark("U")
            self.play(FadeIn(unico, scale=0.9), FadeIn(sello_ca))
        self.limpiar()

    def clasificacion(self):
        grupo, c, a, p = venn()
        regiones = VGroup(
            Intersection(c, a, stroke_width=0, fill_color=COLOR_CA, fill_opacity=0.6),
            Intersection(c, p, stroke_width=0, fill_color=COLOR_CP, fill_opacity=0.6),
            Intersection(a, p, stroke_width=0, fill_color=COLOR_AP, fill_opacity=0.6),
        )
        siglas = VGroup(*[
            texto(s, 30, TEXTO, BOLD).move_to(r.get_center() + desvio)
            for s, r, desvio in zip(("CA", "CP", "AP"), regiones, (LEFT * 0.2 + UP * 0.15, RIGHT * 0.2 + UP * 0.15, DOWN * 0.3))
        ])
        diagrama = VGroup(regiones, grupo, siglas).scale(0.72).move_to(UP * 0.35)
        motores_ca = VGroup(texto("MySQL", 30, COLOR_CA), texto("PostgreSQL", 30, COLOR_CA)).arrange(DOWN, aligned_edge=RIGHT)
        motores_cp = VGroup(texto("MongoDB", 30, COLOR_CP), texto("Redis", 30, COLOR_CP)).arrange(DOWN, aligned_edge=LEFT)
        motores_ap = VGroup(texto("Cassandra", 30, COLOR_AP), texto("DynamoDB", 30, COLOR_AP)).arrange(RIGHT, buff=0.6)
        motores_ca.next_to(diagrama, LEFT, buff=0.6).shift(UP * 0.4)
        motores_cp.next_to(diagrama, RIGHT, buff=0.6).shift(UP * 0.4)
        motores_ap.next_to(diagrama, DOWN, buff=0.3)
        matices = texto("Redis · DynamoDB · Neo4j: con matices", 24, TENUE).to_edge(DOWN, buff=0.35)

        with self.voiceover(
            text="Así clasifica la cátedra a los motores que vimos. "
            "<bookmark mark='CA'/>MySQL y PostgreSQL, en CA. "
            "<bookmark mark='CP'/>MongoDB y Redis, en CP. "
            "<bookmark mark='AP'/>Cassandra y DynamoDB, en AP. "
            "<bookmark mark='N'/>Ojo: Redis, DynamoDB y Neo4j tienen matices según cómo se despliegan. Los vemos en cada motor."
        ):
            self.play(FadeIn(grupo), FadeIn(siglas))
            for marca, region, motores in zip(("CA", "CP", "AP"), regiones, (motores_ca, motores_cp, motores_ap)):
                self.wait_until_bookmark(marca)
                self.play(FadeIn(region), FadeIn(motores, shift=UP * 0.2))
            self.wait_until_bookmark("N")
            self.play(FadeIn(matices))
        self.limpiar()

    def naufrago(self):
        escena_isla = isla().move_to(LEFT * 3.4 + DOWN * 1.2)
        mundo = ciudad().move_to(RIGHT * 4.4 + DOWN * 0.9)
        canal = DashedLine(escena_isla.get_right() + LEFT * 0.3, mundo.get_left() + DOWN * 0.3, dash_length=0.15, color=TENUE)
        corte = Cross(stroke_color=MAL, scale_factor=0.2).move_to(canal.get_center())
        nave = barco().move_to(LEFT * 8.5 + DOWN * 1.3)
        globo = RoundedRectangle(corner_radius=0.2, width=4.4, height=0.8, stroke_color=TEXTO)
        globo_texto = texto("¿Quién es el presidente?", 28).move_to(globo)
        dialogo = VGroup(globo, globo_texto).move_to(LEFT * 3.6 + UP * 2.0)

        with self.voiceover(
            text="Ahora, la consigna que apareció en tres finales. "
            "<bookmark mark='I'/>Un náufrago vive hace años en una isla, <bookmark mark='P'/>sin ningún contacto con el mundo. "
            "<bookmark mark='B'/>Un día llega un barco, y alguien le pregunta: ¿quién es el presidente?"
        ):
            self.wait_until_bookmark("I")
            self.play(FadeIn(escena_isla, shift=UP * 0.3))
            self.wait_until_bookmark("P")
            self.play(FadeIn(mundo), Create(canal))
            self.play(Create(corte))
            self.wait_until_bookmark("B")
            self.play(nave.animate.move_to(LEFT * 6.0 + DOWN * 1.3), run_time=1.5)
            self.play(FadeIn(dialogo, shift=UP * 0.2))

        afirmaciones = [
            ("A", "Está particionado del mundo."),
            ("B", "Responde el presidente de hace 4 años: es consistente."),
            ("C", "Responde el presidente de hace 4 años: es disponible."),
            ("D", "Hace 2 años le llegó una botella: es eventualmente consistente."),
            ("E", "Hace 2 años le llegó una botella: es disponible."),
        ]
        items = VGroup(*[
            VGroup(texto(letra, 26, ACENTO, BOLD), texto(frase, 24)).arrange(RIGHT, buff=0.3)
            for letra, frase in afirmaciones
        ]).arrange(DOWN, aligned_edge=LEFT, buff=0.62)
        items.scale_to_fit_width(min(items.width, 9.0)).to_edge(RIGHT, buff=0.5).shift(UP * 0.4)

        with self.voiceover(text="Cinco afirmaciones. Pausá el video y decidí cuáles son verdaderas."):
            self.play(
                FadeOut(mundo), FadeOut(canal), FadeOut(corte), FadeOut(dialogo),
                VGroup(escena_isla, nave).animate.scale(0.6).to_corner(DL, buff=0.5),
            )
            self.play(LaggedStart(*[FadeIn(i, shift=RIGHT * 0.2) for i in items], lag_ratio=0.15))
        self.pausa_y_pensa(5)

        respuestas = [
            ("A. Verdadero: entre el náufrago y el resto del sistema no hay comunicación. Eso es una partición.",
             veredicto(True), "sin comunicación con el resto"),
            ("B. Falso. Su dato puede estar desactualizado: si hubo un cambio de presidente, no devuelve la última "
             "escritura. Consistencia no es responder; es responder lo actualizado.",
             veredicto(False), "su dato puede ser viejo"),
            ("C. Verdadero. Responde algo, aunque sea viejo. Eso es disponibilidad: el comportamiento AP.",
             veredicto(True), "responde algo: AP"),
            ("D. Cuidado con esta. <bookmark mark='BOT'/>La consistencia eventual es una garantía: si los cambios se siguen "
             "propagando, todas las copias terminan coincidiendo. Una botella suelta muestra que hay un canal, "
             "no que haya convergencia. Si suponés que las botellas siguen llegando, es verdadero. Escribí el supuesto.",
             sello("V*", ACENTO), "solo si las botellas siguen llegando"),
            ("E. Verdadero. Con botella o sin botella, sigue respondiendo: está disponible.",
             veredicto(True), "sigue respondiendo"),
        ]
        for item, (narracion, marca, motivo) in zip(items, respuestas):
            marca.scale(0.8).next_to(item, LEFT, buff=0.3)
            razon = texto(motivo, 20, TENUE).next_to(item[1], DOWN, buff=0.1, aligned_edge=LEFT)
            with self.voiceover(text=narracion):
                self.play(*[i.animate.set_opacity(1 if i is item else 0.4) for i in items])
                if "BOT" in narracion:
                    envase = botella().move_to(RIGHT * 7.5 + DOWN * 3.2)
                    self.wait_until_bookmark("BOT")
                    self.play(MoveAlongPath(envase, ArcBetweenPoints(envase.get_center(), escena_isla.get_right() + DOWN * 0.3, angle=0.4)),
                              run_time=2.0)
                    self.play(FadeOut(envase))
                self.play(FadeIn(marca, scale=1.3), FadeIn(razon, shift=UP * 0.1))
        self.play(items.animate.set_opacity(1))
        self.wait(0.5)
        self.limpiar()

    def acid_base(self):
        pivote = DOWN * 1.2
        apoyo = Triangle(color=TENUE, fill_color=TENUE, fill_opacity=0.4).scale(0.35)
        apoyo.next_to(pivote, DOWN, buff=0)
        barra = Line(LEFT * 3.6, RIGHT * 3.6, color=TEXTO, stroke_width=5).move_to(pivote)
        peso_c = caja("Consistencia", RELACIONAL, 2.8, 0.75, 26).next_to(barra.get_left(), UP, buff=0).shift(RIGHT * 1.4)
        peso_a = caja("Disponibilidad", BIEN, 2.8, 0.75, 26).next_to(barra.get_right(), UP, buff=0).shift(LEFT * 1.4)
        balanza = VGroup(barra, peso_c, peso_a)
        acid = texto("ACID", 54, RELACIONAL, BOLD).move_to(LEFT * 3.6 + UP * 2.4)
        base = texto("BASE", 54, BIEN, BOLD).move_to(RIGHT * 3.6 + UP * 2.6)
        siglas = VGroup(
            texto("Basically Available", 26), texto("Soft state", 26), texto("Eventual consistency", 26)
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.15).next_to(base, DOWN, buff=0.3)
        for linea in siglas:
            linea[0].set_color(ACENTO)

        with self.voiceover(
            text="Este dilema da origen a dos filosofías. "
            "<bookmark mark='ACID'/>Las bases relacionales son ACID: fuerzan la consistencia en todo momento, "
            "aunque eso cueste disponibilidad. "
            "<bookmark mark='BASE'/>Muchas NoSQL son BASE: <bookmark mark='B'/>básicamente disponibles, "
            "<bookmark mark='S'/>con estado flexible <bookmark mark='E'/>y consistencia eventual. "
            "En un momento dado las copias pueden no coincidir, pero con el tiempo convergen."
        ):
            self.play(FadeIn(apoyo), FadeIn(balanza))
            self.wait_until_bookmark("ACID")
            self.play(Rotate(balanza, 0.2, about_point=pivote), FadeIn(acid, shift=DOWN * 0.2))
            self.wait_until_bookmark("BASE")
            self.play(Rotate(balanza, -0.4, about_point=pivote), FadeIn(base, shift=DOWN * 0.2))
            for marca, linea in zip("BSE", siglas):
                self.wait_until_bookmark(marca)
                self.play(FadeIn(linea, shift=RIGHT * 0.2), run_time=0.6)
        self.limpiar()

        motores = VGroup(*[
            texto(n, 38, c, BOLD)
            for n, c in (("MongoDB", MONGO), ("Cassandra", CASSANDRA), ("Neo4j", NEO4J), ("Redis", REDIS), ("DynamoDB", DYNAMO))
        ]).arrange(RIGHT, buff=0.55)
        with self.voiceover(text="Cada motor NoSQL que vamos a ver es una forma distinta de pagar este precio."):
            self.play(LaggedStart(*[FadeIn(m, shift=UP * 0.3) for m in motores], lag_ratio=0.2))
        self.wait(0.5)
        self.limpiar()
