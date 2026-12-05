from manim import *

from estilo import *

IZQUIERDA = [(-3.4, 0.1), (-2.2, 0.45), (-1.3, -0.4), (-2.0, -1.5), (-3.3, -1.3), (-2.5, -0.55)]
DERECHA = [(3.3, 0.2), (2.1, 0.35), (1.35, -0.55), (2.2, -1.45), (3.4, -1.2), (2.6, -0.5)]
VINCULOS = [(0, 1), (1, 2), (2, 3), (3, 4), (4, 0), (5, 0), (5, 2), (5, 3), (1, 5)]
CRUCES = [(1, 1), (2, 2), (3, 3)]
RADIO_COMUNIDAD = 0.17


def servidor(color: str, escala: float = 1.0) -> VGroup:
    cuerpo = RoundedRectangle(corner_radius=0.1, width=1.0, height=1.4, stroke_color=color,
                              fill_color=color, fill_opacity=0.15)
    ranuras = VGroup(*[Line(LEFT * 0.3, RIGHT * 0.3, color=color, stroke_width=3) for _ in range(3)])
    ranuras.arrange(DOWN, buff=0.28).move_to(cuerpo)
    return VGroup(cuerpo, ranuras).scale(escala)


def arista(desde: Mobject, hasta: Mobject, color: str = TEXTO, buff: float = 0.8) -> Arrow:
    return Arrow(desde.get_center(), hasta.get_center(), buff=buff, color=color, stroke_width=5)


def enlace(desde: Mobject, hasta: Mobject, radio: float, color: str = TENUE) -> Line:
    return Line(desde.get_center(), hasta.get_center(), buff=radio, color=color, stroke_width=3)


def propiedad(s: str) -> VGroup:
    valor = mono(s, 22)
    marco = RoundedRectangle(corner_radius=0.08, width=valor.width + 0.3, height=0.45,
                             stroke_color=TENUE, stroke_width=2).move_to(valor)
    return VGroup(marco, valor)


def tilde(color: str = BIEN) -> VMobject:
    return VMobject(stroke_color=color, stroke_width=6).set_points_as_corners(
        [LEFT * 0.16 + UP * 0.02, DOWN * 0.14, RIGHT * 0.2 + UP * 0.24]
    )


def resaltar(m: Mobject, relleno: float = 0.25):
    return m.animate.set_stroke(ACENTO).set_fill(ACENTO, relleno)


def tablita(nombre: str, filas: int, color: str, ancho: float = 1.5) -> VGroup:
    cabeza = texto(nombre, 22, color, BOLD)
    renglones = VGroup(*[
        Rectangle(width=ancho, height=0.2, stroke_color=color, stroke_width=1.5, fill_color=color, fill_opacity=0.12)
        for _ in range(filas)
    ]).arrange(DOWN, buff=0.06)
    return VGroup(cabeza, renglones.next_to(cabeza, DOWN, buff=0.15))


def mitad(posiciones: list[tuple[float, float]]) -> VGroup:
    """Media comunidad: `mitad[0]` son las relaciones y `mitad[1]` los nodos."""
    nodos = VGroup(*[
        Circle(radius=RADIO_COMUNIDAD, stroke_color=NEO4J, fill_color=NEO4J, fill_opacity=0.5).move_to([x, y, 0])
        for x, y in posiciones
    ])
    lineas = VGroup(*[enlace(nodos[i], nodos[j], RADIO_COMUNIDAD) for i, j in VINCULOS])
    return VGroup(lineas, nodos)


def cruces(izq: VGroup, der: VGroup, color: str = TENUE) -> VGroup:
    return VGroup(*[enlace(izq[1][i], der[1][j], RADIO_COMUNIDAD, color) for i, j in CRUCES])


class Bloque(EscenaBD2):
    def construct(self):
        self.tarjeta("III · Qué resigna cada motor", "Neo4j")
        self.grafo_y_cypher()
        self.recorrer()
        self.cluster()
        self.instagram()
        self.ficha()

    def grafo_y_cypher(self):
        cabeza = titulo("Grafo de propiedades")
        ana = nodo("Ana", NEO4J, 0.75, 30).move_to(LEFT * 3.2 + UP * 0.6)
        vino = nodo("Malbec", NEO4J, 0.75, 26).move_to(RIGHT * 3.2 + UP * 0.6)
        relacion = arista(ana, vino)
        tipo = mono(":LIKES", 26, ACENTO).next_to(relacion, UP, buff=0.15)
        propiedades = VGroup(
            propiedad("edad: 30").next_to(ana, DOWN, buff=0.3),
            propiedad("desde: 2024").next_to(relacion, DOWN, buff=0.2),
            propiedad("cosecha: 2015").next_to(vino, DOWN, buff=0.3),
        )
        etiquetas = VGroup(
            mono(":Persona", 26, NEO4J).next_to(ana, UP, buff=0.25),
            mono(":Vino", 26, NEO4J).next_to(vino, UP, buff=0.25),
        )

        with self.voiceover(
            text="Neo4j guarda los datos como un grafo. "
            "<bookmark mark='N'/>Los nodos son las cosas: una persona, un vino. "
            "<bookmark mark='R'/>Las relaciones los unen, con dirección y tipo. "
            "<bookmark mark='P'/>Nodos y relaciones llevan propiedades. "
            "<bookmark mark='L'/>Y las etiquetas dicen qué es cada nodo."
        ):
            self.play(Write(cabeza))
            self.wait_until_bookmark("N")
            self.play(FadeIn(ana, scale=0.8), FadeIn(vino, scale=0.8))
            self.wait_until_bookmark("R")
            self.play(GrowArrow(relacion), FadeIn(tipo, shift=DOWN * 0.15))
            self.wait_until_bookmark("P")
            self.play(LaggedStart(*[FadeIn(p, shift=UP * 0.15) for p in propiedades], lag_ratio=0.25))
            self.wait_until_bookmark("L")
            self.play(LaggedStart(*[FadeIn(e, shift=DOWN * 0.15) for e in etiquetas], lag_ratio=0.25))

        patron = mono("(a)-[:LIKES]->(b)", 36).move_to(DOWN * 2.3)
        patron[0:3].set_color(NEO4J)
        patron[3:14].set_color(ACENTO)
        patron[14:17].set_color(NEO4J)
        merge = mono("MERGE (a)-[:LIKES]->(b)", 36).move_to(DOWN * 2.3)
        destino = merge[5:].get_center()
        nueva = arista(ana, vino, BIEN)

        with self.voiceover(
            text="Cypher lo consulta dibujando el patrón: <bookmark mark='A'/>nodos entre paréntesis, "
            "<bookmark mark='B'/>relación entre corchetes, con flecha. "
            "<bookmark mark='M'/>Y Merge busca el patrón completo: <bookmark mark='X'/>si no existe, "
            "<bookmark mark='K'/>lo crea."
        ):
            self.play(ReplacementTransform(cabeza, titulo("Cypher")), FadeOut(propiedades))
            self.wait_until_bookmark("A")
            self.play(TransformFromCopy(ana[0], patron[0:3]), TransformFromCopy(vino[0], patron[14:17]))
            self.wait_until_bookmark("B")
            self.play(TransformFromCopy(VGroup(relacion, tipo), patron[3:14]))
            self.wait_until_bookmark("M")
            self.play(patron.animate.move_to(destino), Write(merge[0:5]))
            self.play(Circumscribe(VGroup(ana, vino, tipo), color=ACENTO, buff=0.15))
            self.wait_until_bookmark("X")
            self.play(relacion.animate.set_opacity(0.15), tipo.animate.set_opacity(0.3))
            self.wait_until_bookmark("K")
            self.play(GrowArrow(nueva), tipo.animate.set_opacity(1).set_color(BIEN))
        self.limpiar()

    def recorrer(self):
        cabeza = titulo("Recorrer frente a join")
        rotulos = VGroup(
            texto("Neo4j", 28, NEO4J, BOLD).move_to(LEFT * 3.7 + UP * 2.2),
            texto("Relacional", 28, RELACIONAL, BOLD).move_to(RIGHT * 3.0 + UP * 2.2),
        )
        separador = DashedLine(UP * 2.4, DOWN * 3.2, color=TENUE, dash_length=0.12).set_opacity(0.5)
        nombres = ["Patty", "Alice", "Tom", "Ahmed", "Kofi"]
        lugares = [(-5.4, 0.2), (-3.7, 1.2), (-3.7, -1.0), (-2.0, 1.2), (-2.0, -1.0)]
        amigos = VGroup(*[nodo(n, NEO4J, 0.56, 20).move_to([x, y, 0]) for n, (x, y) in zip(nombres, lugares)])
        lazos = VGroup(*[enlace(amigos[i], amigos[j], 0.56) for i, j in [(0, 1), (0, 2), (1, 3), (2, 4)]])
        pasos = VGroup(
            texto("1 paso", 24, ACENTO).move_to(LEFT * 3.7 + DOWN * 2.1),
            texto("2 pasos", 24, ACENTO).move_to(LEFT * 2.0 + DOWN * 2.1),
        )

        persona = tablita("Persona", 5, RELACIONAL).move_to(RIGHT * 1.5 + UP * 0.85, aligned_edge=UP)
        amistad = tablita("Amistad", 7, RELACIONAL).move_to(RIGHT * 4.5 + UP * 0.85, aligned_edge=UP)
        persona.align_to(rotulos[1], UP).shift(DOWN * 0.6)
        amistad.align_to(persona, UP)
        operador = mono("JOIN", 26, ACENTO).move_to((persona[1].get_center() + amistad[1].get_center()) / 2)
        combinada = VGroup(*[
            Rectangle(width=3.2, height=0.15, stroke_color=RELACIONAL, stroke_width=1.5,
                      fill_color=RELACIONAL, fill_opacity=0.12)
            for _ in range(12)
        ]).arrange(DOWN, buff=0.04).move_to(RIGHT * 3.0 + DOWN * 2.0)
        elegidas = [3, 8]

        with self.voiceover(
            text="Recorrerlo es barato. <bookmark mark='S'/>Desde Patty, cada amigo está a un paso, "
            "<bookmark mark='D'/>y los amigos de sus amigos, a dos. "
            "<bookmark mark='J'/>Un join, en cambio, combina valores en bloque <bookmark mark='F'/>y después filtra."
        ):
            self.play(Write(cabeza), FadeIn(rotulos), Create(separador),
                      FadeIn(amigos), Create(lazos), FadeIn(persona), FadeIn(amistad))
            self.wait_until_bookmark("S")
            self.play(resaltar(amigos[0][0]))
            self.paso([(amigos[0], amigos[1]), (amigos[0], amigos[2])], pasos[0])
            self.wait_until_bookmark("D")
            self.paso([(amigos[1], amigos[3]), (amigos[2], amigos[4])], pasos[1])
            self.wait_until_bookmark("J")
            self.play(Write(operador), resaltar(persona[1]), resaltar(amistad[1]))
            self.play(TransformFromCopy(VGroup(*persona[1], *amistad[1]), combinada), run_time=1.2)
            self.wait_until_bookmark("F")
            self.play(*[
                resaltar(r, 0.5) if k in elegidas else r.animate.set_opacity(0.1) for k, r in enumerate(combinada)
            ])
        self.limpiar()

    def paso(self, saltos: list[tuple[VGroup, VGroup]], rotulo: Text) -> None:
        """Un punto por salto, de cada nodo a su vecino, todos a la vez."""
        puntos = [Dot(desde.get_center(), color=ACENTO, radius=0.09) for desde, _ in saltos]
        self.play(*[p.animate.move_to(hasta.get_center()) for p, (_, hasta) in zip(puntos, saltos)], run_time=0.7)
        self.play(*[resaltar(hasta[0]) for _, hasta in saltos], *[FadeOut(p) for p in puntos],
                  FadeIn(rotulo, shift=UP * 0.15), run_time=0.5)

    def cluster(self):
        cabeza = titulo("Causal Clustering")
        primarios = VGroup(*[servidor(NEO4J, 0.75).move_to([x, 0.8, 0]) for x in (-2.0, 1.0, 4.0)])
        lider, seguidor_1, seguidor_2 = primarios
        roles = VGroup(
            texto("líder", 24, ACENTO, BOLD).next_to(lider, UP, buff=0.2),
            texto("follower", 24, TENUE).next_to(seguidor_1, UP, buff=0.2),
            texto("follower", 24, TENUE).next_to(seguidor_2, UP, buff=0.2),
        )
        raft = texto("Raft", 30, NEO4J, BOLD).move_to(RIGHT * 1.0 + UP * 2.35)
        lazos = VGroup(
            Line(lider.get_right(), seguidor_1.get_left(), color=TENUE, stroke_width=3),
            Line(seguidor_1.get_right(), seguidor_2.get_left(), color=TENUE, stroke_width=3),
        )
        cliente = caja("cliente", TENUE, 1.7, 0.7, 24).move_to(LEFT * 5.4 + UP * 0.8)
        escritura = Arrow(cliente.get_right(), lider.get_left(), buff=0.15, color=ACENTO, stroke_width=5)
        secundarios = VGroup(*[servidor(NEO4J, 0.6).move_to([x, -2.0, 0]) for x in (-0.5, 2.5)])
        secundarios.set_stroke(opacity=0.45)
        replicas = VGroup(*[
            texto("réplica", 22, TENUE).next_to(s, DOWN, buff=0.15) for s in secundarios
        ])
        asincronas = VGroup(*[
            DashedLine(lider.get_bottom(), s.get_top(), color=TENUE, dash_length=0.1, buff=0.1) for s in secundarios
        ])
        mayoria = texto("mayoría: 2 de 3", 24, BIEN).next_to(raft, RIGHT, buff=0.5)

        with self.voiceover(
            text="Con varias máquinas, Neo4j arma un clúster. "
            "<bookmark mark='P'/>Los primarios votan con Raft, y uno es el líder. "
            "<bookmark mark='E'/>Una escritura entra por el líder <bookmark mark='Y'/>y se confirma cuando la mayoría la recibió. "
            "<bookmark mark='S'/>Los secundarios solo sirven lecturas y pueden estar atrasados: "
            "<bookmark mark='B'/>con un bookmark, la lectura espera a que se pongan al día, y ves lo que escribiste."
        ):
            self.play(Write(cabeza), LaggedStart(*[FadeIn(p, shift=UP * 0.2) for p in primarios], lag_ratio=0.2))
            self.wait_until_bookmark("P")
            self.play(Create(lazos), FadeIn(raft), LaggedStart(*[FadeIn(r) for r in roles], lag_ratio=0.2))
            self.wait_until_bookmark("E")
            self.play(FadeIn(cliente), GrowArrow(escritura))
            entrada = Dot(lider.get_center(), color=ACENTO, radius=0.1)
            self.play(FadeIn(entrada, scale=2))
            self.wait_until_bookmark("Y")
            viaje_1 = Dot(lider.get_center(), color=ACENTO, radius=0.08)
            viaje_2 = Dot(lider.get_center(), color=ACENTO, radius=0.08)
            confirmados = VGroup(tilde().next_to(lider, RIGHT, buff=0.08).shift(UP * 0.5),
                                 tilde().next_to(seguidor_1, RIGHT, buff=0.08).shift(UP * 0.5))
            self.play(viaje_1.animate.move_to(seguidor_1.get_center()),
                      viaje_2.animate.move_to(seguidor_1.get_center() + RIGHT * 1.5), run_time=0.8, rate_func=linear)
            self.play(Create(confirmados[1]), FadeOut(viaje_1),
                      viaje_2.animate.move_to(seguidor_2.get_center()), run_time=0.6, rate_func=linear)
            self.play(Create(confirmados[0]), entrada.animate.set_color(BIEN), FadeIn(mayoria, shift=LEFT * 0.2),
                      FadeOut(viaje_2))
            self.wait_until_bookmark("S")
            self.play(Create(asincronas), FadeIn(secundarios, shift=UP * 0.2), FadeIn(replicas))
            atrasado = Dot(lider.get_bottom(), color=ACENTO, radius=0.08)
            self.play(atrasado.animate.move_to(interpolate(lider.get_bottom(), secundarios[0].get_top(), 0.35)),
                      run_time=1.0, rate_func=linear)
            self.wait_until_bookmark("B")
            lectura = Arrow(cliente.get_bottom(), secundarios[0].get_left(), buff=0.15, color=TEXTO, stroke_width=4)
            marca = mono("bookmark", 22, ACENTO).next_to(lectura.get_center(), DL, buff=0.1)
            espera = mono("…", 30, ACENTO).next_to(secundarios[0], RIGHT, buff=0.15)
            self.play(GrowArrow(lectura), FadeIn(marca, shift=RIGHT * 0.2))
            self.play(FadeIn(espera))
            self.play(atrasado.animate.move_to(secundarios[0].get_center()), run_time=1.0, rate_func=linear)
            listo = tilde().next_to(secundarios[0], RIGHT, buff=0.1)
            self.play(FadeOut(atrasado), ReplacementTransform(espera, listo), secundarios[0].animate.set_stroke(opacity=1))

        caidas = VGroup(*[Cross(p, stroke_color=MAL, stroke_width=6).scale(0.7) for p in (seguidor_1, seguidor_2)])
        rechazo = Cross(stroke_color=MAL, scale_factor=0.2).move_to(escritura.get_center())
        sello_cp = sello("CP", COLOR_CP).move_to(RIGHT * 5.4 + DOWN * 1.8)
        con_raft = texto("con Raft", 22, TENUE).next_to(sello_cp, DOWN, buff=0.15)

        with self.voiceover(
            text="En CAP las fuentes discrepan. <bookmark mark='NO'/>Con Raft, sin mayoría no se escribe: "
            "<bookmark mark='CP'/>se inclina a CP."
        ):
            self.play(FadeOut(VGroup(lectura, marca, listo, confirmados, mayoria, entrada)))
            self.wait_until_bookmark("NO")
            self.play(Create(caidas), lazos.animate.set_color(MAL))
            self.play(escritura.animate.set_color(MAL), Create(rechazo))
            self.wait_until_bookmark("CP")
            self.play(FadeIn(sello_cp, scale=1.2), FadeIn(con_raft))
        self.limpiar()

    def instagram(self):
        pregunta = VGroup(
            texto("Si Neo4j parece ideal para modelar comunidades,", 36),
            texto("¿por qué Instagram o Twitter no lo usan?", 36, ACENTO, BOLD),
        ).arrange(DOWN, buff=0.3)

        with self.voiceover(
            text="Ahora, una consigna que apareció en dos finales. "
            "<bookmark mark='Q'/>Si Neo4j parece ideal para modelar comunidades, "
            "¿por qué Instagram o Twitter no lo usan? Pausá y pensá."
        ):
            self.wait_until_bookmark("Q")
            self.play(FadeIn(pregunta[0], shift=UP * 0.2))
            self.play(FadeIn(pregunta[1], shift=UP * 0.2))
        self.pausa_y_pensa(5)

        izq, der = mitad(IZQUIERDA), mitad(DERECHA)
        puentes = cruces(izq, der)
        grafo = VGroup(puentes, izq, der)
        maquina = SurroundingRectangle(grafo, buff=0.35, corner_radius=0.15, color=TEXTO, stroke_width=3)
        rotulo = texto("una máquina", 22, TENUE).next_to(maquina, UP, buff=0.1, aligned_edge=LEFT)
        separacion = 0.9
        puentes_lejos = VGroup(*[
            Line(izq[1][i].get_center() + LEFT * separacion, der[1][j].get_center() + RIGHT * separacion,
                 buff=RADIO_COMUNIDAD, color=TENUE, stroke_width=3)
            for i, j in CRUCES
        ])
        maquinas = VGroup(
            SurroundingRectangle(izq, buff=0.3, corner_radius=0.15, color=TEXTO, stroke_width=3).shift(LEFT * separacion),
            SurroundingRectangle(der, buff=0.3, corner_radius=0.15, color=TEXTO, stroke_width=3).shift(RIGHT * separacion),
        )
        rotulos = VGroup(*[
            texto(f"máquina {k}", 22, TENUE).next_to(m, UP, buff=0.1, aligned_edge=LEFT)
            for k, m in zip((1, 2), maquinas)
        ])
        corte = DashedLine(UP * 1.2, DOWN * 2.4, color=MAL, dash_length=0.15, stroke_width=5)
        red = DashedLine(LEFT * 3.0 + DOWN * 3.1, RIGHT * 3.0 + DOWN * 3.1, color=TENUE, dash_length=0.12)
        rotulo_red = texto("red", 24, TENUE).next_to(red, RIGHT, buff=0.2)

        with self.voiceover(
            text="A esa escala, una máquina no alcanza: <bookmark mark='R'/>hay que repartir los datos. "
            "<bookmark mark='C'/>Pero cualquier corte del grafo atraviesa relaciones, "
            "<bookmark mark='V'/>y cada salto que cruza máquinas deja de ser un paso: <bookmark mark='W'/>es un viaje por la red."
        ):
            self.play(pregunta.animate.scale(0.6).to_edge(UP, buff=0.4))
            self.play(FadeIn(grafo), Create(maquina), FadeIn(rotulo))
            self.play(maquina.animate.set_color(MAL))
            self.play(Wiggle(maquina, scale_value=1.03))
            self.wait_until_bookmark("R")
            self.play(
                izq.animate.shift(LEFT * separacion), der.animate.shift(RIGHT * separacion),
                Transform(puentes, puentes_lejos),
                ReplacementTransform(maquina, maquinas), ReplacementTransform(rotulo, rotulos),
            )
            self.wait_until_bookmark("C")
            self.play(Create(corte), puentes.animate.set_color(MAL).set_stroke(width=5))
            self.wait_until_bookmark("V")
            local = Dot(izq[1][0].get_center(), color=ACENTO, radius=0.09)
            self.play(FadeIn(local))
            self.play(local.animate.move_to(izq[1][1].get_center()), run_time=0.4)
            self.play(FadeOut(local), Create(red), FadeIn(rotulo_red))
            self.wait_until_bookmark("W")
            inicio, fin = izq[1][2].get_center(), der[1][2].get_center()
            camino = VMobject().set_points_as_corners(
                [inicio, [inicio[0], -3.1, 0], [fin[0], -3.1, 0], fin]
            )
            viajero = Dot(inicio, color=MAL, radius=0.11)
            self.play(FadeIn(viajero))
            self.play(MoveAlongPath(viajero, camino), run_time=2.2, rate_func=linear)
            self.play(FadeOut(viajero))

        original = VGroup(cruces(mitad(IZQUIERDA), mitad(DERECHA)), mitad(IZQUIERDA), mitad(DERECHA))
        copias = VGroup(*[original.copy().scale(0.33).move_to([x, -0.9, 0]) for x in (-4.2, 0.0, 4.2)])
        cajas = VGroup(*[
            SurroundingRectangle(c, buff=0.25, corner_radius=0.12, color=TEXTO, stroke_width=3) for c in copias
        ])
        cajas[0].set_color(ACENTO)
        rotulo_lider = texto("líder", 24, ACENTO, BOLD).next_to(cajas[0], DOWN, buff=0.15)
        escribe = Arrow(cajas[0].get_top() + UP * 1.0, cajas[0].get_top(), buff=0.05, color=ACENTO, stroke_width=5)
        rotulo_escribe = texto("escrituras", 24, ACENTO).next_to(escribe, UP, buff=0.1)
        leen = VGroup(*[
            Arrow(c.get_top() + UP * 1.0, c.get_top(), buff=0.05, color=TEXTO, stroke_width=4) for c in cajas[1:]
        ])
        rotulos_leen = VGroup(*[texto("lecturas", 24).next_to(f, UP, buff=0.1) for f in leen])

        with self.voiceover(
            text="Por eso Neo4j no reparte el grafo: <bookmark mark='G'/>cada servidor guarda una copia completa, "
            "<bookmark mark='L'/>y las escrituras pasan por el líder. "
            "<bookmark mark='F'/>Suma réplicas para leer, no para escribir."
        ):
            self.play(FadeOut(VGroup(izq, der, puentes, maquinas, rotulos, corte, red, rotulo_red)))
            self.wait_until_bookmark("G")
            self.play(LaggedStart(*[FadeIn(VGroup(c, k), scale=0.9) for c, k in zip(copias, cajas)], lag_ratio=0.25))
            self.wait_until_bookmark("L")
            self.play(GrowArrow(escribe), FadeIn(rotulo_escribe), FadeIn(rotulo_lider))
            self.wait_until_bookmark("F")
            self.play(LaggedStart(*[GrowArrow(f) for f in leen], lag_ratio=0.2), FadeIn(rotulos_leen))
        self.limpiar()

    def ficha(self):
        cabeza = titulo("Neo4j", NEO4J)
        pros = balance(["Recorrer vínculos en pasos", "Agregar relaciones sin rediseñar"],
                       ["Escalar en horizontal", "Repartir el grafo"])
        usos = cuando(["Redes y recomendaciones", "Caminos más cortos"],
                      ["Datos sin vínculos", "Escrituras masivas"])
        pros.move_to(UP * 1.15)
        usos.next_to(pros, DOWN, buff=0.75).align_to(pros, LEFT)
        usos[1].shift(RIGHT * (pros[1].get_left()[0] - usos[1].get_left()[0]))

        with self.voiceover(
            text="En resumen. <bookmark mark='G1'/>Gana en recorrer vínculos <bookmark mark='G2'/>y en agregar relaciones "
            "sin rediseñar. <bookmark mark='R1'/>Resigna escalar en horizontal, salvo las lecturas, "
            "<bookmark mark='R2'/>porque no puede repartir el grafo."
        ):
            self.play(Write(cabeza))
            self.items_por_marca(pros, ("G1", "G2", "R1", "R2"))

        with self.voiceover(
            text="<bookmark mark='S1'/>Usalo para redes y recomendaciones, <bookmark mark='S2'/>o para caminos más cortos, "
            "como sensores conectados. <bookmark mark='N1'/>Evitalo para datos sin vínculos "
            "<bookmark mark='N2'/>y para escrituras masivas."
        ):
            self.items_por_marca(usos, ("S1", "S2", "N1", "N2"))

        siguiente = texto("Redis →", 30, REDIS, BOLD).to_corner(DR, buff=0.55)
        with self.voiceover(
            text="Neo4j resigna crecer en escrituras para tener cada vínculo a un paso. "
            "<bookmark mark='RD'/>Redis, el que sigue, apuesta todo a la memoria."
        ):
            self.wait_until_bookmark("RD")
            self.play(FadeIn(siguiente, shift=LEFT * 0.2))
        self.wait(0.5)
        self.limpiar()

    def items_por_marca(self, par: VGroup, marcas: tuple[str, str, str, str]) -> None:
        """Cada ítem de las dos columnas aparece en su bookmark; el encabezado, con el primer ítem."""
        for marca, (lado, fila) in zip(marcas, ((0, 1), (0, 2), (1, 1), (1, 2))):
            self.wait_until_bookmark(marca)
            nuevos = [par[lado][0], par[lado][1]] if fila == 1 else [par[lado][fila]]
            self.play(*[FadeIn(m, shift=RIGHT * 0.2) for m in nuevos], run_time=0.6)
