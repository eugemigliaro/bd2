from manim import *

from estilo import *

GANA = ["Escrituras masivas", "Sin punto único de falla", "Consistencia ajustable"]
RESIGNA = ["Consultas no previstas", "Joins y filtros libres", "Datos duplicados"]
USALO = ["Series temporales", "Eventos a gran escala"]
EVITALO = ["Consultas ad hoc", "Transacciones"]


def disco(color: str = CASSANDRA, radio: float = 0.3) -> VGroup:
    """Nodo opaco: tapa las líneas que pasan por detrás."""
    fondo = Circle(radius=radio, stroke_width=0, fill_color=FONDO, fill_opacity=1)
    aro = Circle(radius=radio, stroke_color=color, stroke_width=4, fill_color=color, fill_opacity=0.25)
    return VGroup(fondo, aro)


def anillo(n: int = 6, radio: float = 2.3) -> VGroup:
    """`anillo[1][k]` es el nodo a 60·k grados: 0 a la derecha, 3 a la izquierda."""
    pista = Circle(radius=radio, color=TENUE, stroke_width=3)
    nodos = VGroup(*[
        disco().move_to(radio * np.array([np.cos(TAU * k / n), np.sin(TAU * k / n), 0])) for k in range(n)
    ])
    return VGroup(pista, nodos)


def pintar(nodo_: VGroup, color: str, opacidad: float = 0.4):
    return nodo_[1].animate.set_stroke(color).set_fill(color, opacidad)


def tablita(filas: int = 3, columnas: int = 3) -> VGroup:
    celdas = VGroup(*[
        Rectangle(width=0.55, height=0.32, stroke_color=CASSANDRA, stroke_width=2,
                  fill_color=CASSANDRA, fill_opacity=0.35 if f == 0 else 0.05)
        for f in range(filas) for _ in range(columnas)
    ])
    return celdas.arrange_in_grid(rows=filas, cols=columnas, buff=0)


def ficha_particion(nombre: str) -> VGroup:
    rotulo = mono(nombre, 22)
    marco = RoundedRectangle(corner_radius=0.08, width=rotulo.width + 0.3, height=0.42, stroke_color=CASSANDRA,
                             fill_color=CASSANDRA, fill_opacity=0.35)
    return VGroup(marco, rotulo.move_to(marco))


def sstable(nombre: str = "SSTable", ancho: float = 1.9, alto: float = 1.6) -> VGroup:
    """`sstable[2]` son los renglones."""
    marco = RoundedRectangle(corner_radius=0.12, width=ancho, height=alto, stroke_color=CASSANDRA,
                             fill_color=CASSANDRA, fill_opacity=0.12)
    rotulo = texto(nombre, 22).next_to(marco.get_top(), DOWN, buff=0.15)
    renglones = VGroup(*[
        Line(LEFT * (ancho / 2 - 0.3), RIGHT * (ancho / 2 - 0.3), color=TENUE, stroke_width=3) for _ in range(3)
    ]).arrange(DOWN, buff=0.24).next_to(rotulo, DOWN, buff=0.22)
    return VGroup(marco, rotulo, renglones)


def vector_bits(bits: list[int]) -> VGroup:
    """`vector[0][i]` es la celda i y `vector[1][i]` su índice."""
    celdas = VGroup()
    for b in bits:
        cuadro = Square(0.6, stroke_color=TENUE, stroke_width=2, fill_color=ACENTO, fill_opacity=0.25 if b else 0)
        celdas.add(VGroup(cuadro, mono(str(b), 26).move_to(cuadro)))
    celdas.arrange(RIGHT, buff=0)
    indices = VGroup(*[mono(str(i), 18, TENUE).next_to(c, DOWN, buff=0.12) for i, c in enumerate(celdas)])
    return VGroup(celdas, indices)


def en_renglon(s: str, tam: float, color: str, centro: np.ndarray, peso: str = NORMAL) -> Text:
    """Texto centrado en `centro` con la línea de base fija: un puntal «Ág» fija la caja y después se quita."""
    t = texto(s + "Ág", tam, color, peso).move_to(centro)
    t.remove(*t.submobjects[-2:])
    return t.set_x(centro[0])


def rotulo_sobre(flecha_: Arrow, s: str, lado: float = 1.0, tam: float = 22, fuente=texto) -> Mobject:
    """Rótulo paralelo a una flecha, corrido hacia un costado."""
    r = fuente(s, tam, TENUE)
    angulo = flecha_.get_angle()
    normal = np.array([-np.sin(angulo), np.cos(angulo), 0])
    return r.rotate(angulo).move_to(flecha_.get_center() + normal * 0.28 * lado)


class Bloque(EscenaBD2):
    def construct(self):
        self.tarjeta("III · Qué resigna cada motor", "Cassandra")
        aro, cabeza = self.arquitectura()
        self.modelado(aro, cabeza)
        self.escritura()
        self.bloom()
        self.falsos()
        self.replicacion()
        self.lectura()
        self.cap()
        self.ficha()
        self.cierre()

    def arquitectura(self):
        cabeza = titulo("Un anillo de pares")
        aro = anillo().move_to(RIGHT * 0.8 + DOWN * 0.4)
        nodos = aro[1]
        enlaces = VGroup(*[
            Line(a.get_center(), b.get_center(), color=TENUE, stroke_width=1.5, stroke_opacity=0.6)
            for i, a in enumerate(nodos) for b in nodos[i + 1:]
        ]).set_z_index(-1)
        cliente = caja("cliente", TENUE, 1.8, 0.7, 24).move_to(LEFT * 5.2 + DOWN * 0.4)
        coord = nodos[3]
        pedido = Arrow(cliente.get_right(), coord.get_left(), buff=0.1, color=ACENTO, stroke_width=4)
        rotulo = texto("coordinador", 24, ACENTO).next_to(coord, LEFT, buff=0.2).shift(UP * 0.5)
        reenvios = VGroup(*[
            Arrow(coord.get_center(), nodos[k].get_center(), buff=0.35, color=ACENTO, stroke_width=3) for k in (0, 1, 5)
        ])

        with self.voiceover(
            text="Cassandra reparte los datos en un anillo de nodos. "
            "<bookmark mark='PARES'/>Todos son pares: no hay maestro, ni punto único de falla. "
            "<bookmark mark='CLIENTE'/>El cliente le habla a cualquier nodo, "
            "<bookmark mark='COORD'/>y ese nodo coordina: averigua qué nodos tienen el dato."
        ):
            self.play(Write(cabeza), Create(aro[0]), LaggedStart(*[FadeIn(n, scale=0.6) for n in nodos], lag_ratio=0.1))
            self.wait_until_bookmark("PARES")
            self.play(Create(enlaces), run_time=1.2)
            self.wait_until_bookmark("CLIENTE")
            self.play(FadeIn(cliente, shift=RIGHT * 0.2), GrowArrow(pedido))
            self.wait_until_bookmark("COORD")
            self.play(pintar(coord, ACENTO), FadeIn(rotulo))
            self.play(LaggedStart(*[GrowArrow(f) for f in reenvios], lag_ratio=0.2))

        aro.generate_target()
        aro.target[1][3][1].set_stroke(CASSANDRA).set_fill(CASSANDRA, 0.25)
        aro.target.scale(0.8).move_to(RIGHT * 3.9 + DOWN * 0.3)
        self.play(
            FadeOut(VGroup(cliente, pedido, rotulo, reenvios, enlaces)),
            MoveToTarget(aro),
            Transform(cabeza, titulo("Modelar desde las consultas")),
        )
        return aro, cabeza

    def modelado(self, aro: VGroup, cabeza: Mobject):
        nodos = aro[1]
        consultas = VGroup(caja("por sensor", TENUE, 2.4, 0.7, 24), caja("por camión", TENUE, 2.4, 0.7, 24))
        consultas.arrange(DOWN, buff=1.6).move_to(LEFT * 4.6 + DOWN * 0.3)
        tablas = VGroup(*[tablita().move_to([-1.2, c.get_y(), 0]) for c in consultas])
        flechas = VGroup(*[
            Arrow(c.get_right(), t.get_left(), buff=0.2, color=TENUE, stroke_width=4) for c, t in zip(consultas, tablas)
        ])
        copias = VGroup(tablas[0][4], tablas[1][8])

        with self.voiceover(
            text="Se diseña al revés que en relacional: "
            "<bookmark mark='CONSULTAS'/>primero las consultas, y una tabla para cada una. "
            "<bookmark mark='COPIA'/>No hay joins: si dos consultas usan el mismo dato, se copia."
        ):
            self.wait_until_bookmark("CONSULTAS")
            for c, f, t in zip(consultas, flechas, tablas):
                self.play(FadeIn(c, shift=RIGHT * 0.2), GrowArrow(f), FadeIn(t), run_time=0.8)
            self.wait_until_bookmark("COPIA")
            self.play(*[c.animate.set_fill(ACENTO, 0.8) for c in copias])
            self.play(*[Indicate(c, color=ACENTO, scale_factor=1.4) for c in copias])
        self.play(FadeOut(VGroup(consultas, flechas, tablas)), run_time=0.5)

        declaracion = mono("PRIMARY KEY (sensor, fecha)", 28).move_to(LEFT * 3.3 + UP * 1.9)
        particion, clustering = declaracion[11:17], declaracion[18:23]
        raya_p = Underline(particion, color=CASSANDRA, buff=0.08)
        raya_c = Underline(clustering, color=ACENTO, buff=0.08)
        rot_p = texto("partition key", 22, CASSANDRA).next_to(raya_p, DOWN, buff=0.12).align_to(raya_p, RIGHT)
        rot_c = texto("clustering key", 22, ACENTO).next_to(raya_c, DOWN, buff=0.12).align_to(raya_c, LEFT)

        marco = RoundedRectangle(corner_radius=0.15, width=2.2, height=2.4, stroke_color=CASSANDRA,
                                 fill_color=CASSANDRA, fill_opacity=0.1).move_to(LEFT * 3.3 + DOWN * 1.5)
        nombre = mono("s7", 26, CASSANDRA).move_to(marco.get_top() + DOWN * 0.38)
        ranuras = [marco.get_center() + d for d in (UP * 0.2, DOWN * 0.35, DOWN * 0.9)]
        horas = VGroup(*[mono(h, 26).move_to(r) for h, r in zip(("10:02", "10:00", "10:01"), ranuras)])
        tarjeta = VGroup(marco, nombre, horas)

        via = Arrow(marco.get_right(), [0.9, marco.get_y(), 0], buff=0.15, color=TENUE, stroke_width=4)
        hash_ = mono("hash", 22, TENUE).next_to(via, UP, buff=0.1)
        destinos = {"s7": 1, "s3": 3, "s9": 5}
        fichas = VGroup(*[ficha_particion(n).move_to(via.get_end()) for n in destinos])
        lugares = []
        for k in destinos.values():
            centro = aro[0].get_center()
            radial = nodos[k].get_center() - centro
            lugares.append(nodos[k].get_center() + radial / np.linalg.norm(radial) * 0.62)

        with self.voiceover(
            text="La partition key pasa por un hash, <bookmark mark='HASH'/>y eso decide en qué nodo vive la partición. "
            "<bookmark mark='CK'/>La clustering key ordena las filas dentro de la partición. "
            "<bookmark mark='UNA'/>Una buena consulta lee una sola partición, ya ordenada."
        ):
            self.play(FadeIn(declaracion), Create(raya_p), Create(raya_c), FadeIn(rot_p), FadeIn(rot_c),
                      FadeIn(tarjeta), run_time=0.8)
            self.play(GrowArrow(via), FadeIn(hash_), run_time=0.6)
            self.wait_until_bookmark("HASH")
            self.play(LaggedStart(*[
                f.animate.move_to(lugar) for f, lugar in zip(fichas, lugares)
            ], lag_ratio=0.3), *[pintar(nodos[k], CASSANDRA, 0.55) for k in destinos.values()], run_time=1.6)
            self.wait_until_bookmark("CK")
            self.play(Indicate(clustering, color=ACENTO))
            self.play(*[h.animate.move_to(ranuras[j]).set_color(ACENTO) for h, j in zip(horas, (2, 0, 1))])
            self.wait_until_bookmark("UNA")
            self.play(Indicate(tarjeta, color=ACENTO, scale_factor=1.05), Indicate(fichas[0], color=ACENTO))
        self.limpiar()

    def escritura(self):
        cabeza = titulo("Escribir es agregar")
        memoria = RoundedRectangle(corner_radius=0.2, width=12.6, height=1.9, stroke_color=TENUE, stroke_width=2)
        memoria.move_to(UP * 1.3)
        disco_ = RoundedRectangle(corner_radius=0.2, width=12.6, height=2.9, stroke_color=TENUE, stroke_width=2)
        disco_.move_to(DOWN * 1.8)
        rot_mem = texto("memoria", 22, TENUE).next_to(memoria.get_corner(UR), DL, buff=0.15)
        rot_dis = texto("disco", 22, TENUE).next_to(disco_.get_corner(UR), DL, buff=0.15)

        log = Rectangle(width=1.5, height=1.9, stroke_color=TEXTO, stroke_width=2).move_to(LEFT * 4.8 + DOWN * 2.05)
        rot_log = texto("commit log", 22).next_to(log, UP, buff=0.12)
        renglones_log = [
            Line(LEFT * 0.5, RIGHT * 0.5, stroke_width=3).move_to(log.get_top() + DOWN * (0.3 + 0.3 * i)) for i in range(4)
        ]

        memtable = RoundedRectangle(corner_radius=0.1, width=2.2, height=1.3, stroke_color=CASSANDRA,
                                    fill_color=CASSANDRA, fill_opacity=0.12).move_to(LEFT * 1.0 + UP * 1.25)
        rot_memtable = texto("memtable", 22).next_to(memtable, LEFT, buff=0.25)
        lugares = [memtable.get_center() + UP * (0.35 - 0.35 * i) for i in range(3)]

        def ranura(i: int, color: str) -> Rectangle:
            return Rectangle(width=1.8, height=0.24, stroke_width=0, fill_color=color, fill_opacity=0.7).move_to(lugares[i])

        def token_escritura(color: str) -> Square:
            return Square(0.32, stroke_width=0, fill_color=color, fill_opacity=0.9).move_to(LEFT * 6.0 + UP * 1.3)

        tablas = VGroup(*[sstable() for _ in range(3)]).arrange(RIGHT, buff=0.5).move_to(RIGHT * 0.6 + DOWN * 1.85)

        with self.voiceover(
            text="Adentro de cada nodo, escribir es barato. "
            "<bookmark mark='LOG'/>La escritura se anota en el commit log, por si el nodo se cae, "
            "<bookmark mark='MEM'/>y va a la memtable, en memoria. "
            "<bookmark mark='FLUSH'/>Cuando se llena, se vuelca a disco como una SSTable, que nunca se modifica. "
            "<bookmark mark='TOMB'/>Hasta borrar es escribir: se agrega una marca, el tombstone. "
            "<bookmark mark='LEER'/>Leer cuesta más: una partición puede quedar en varias SSTables."
        ):
            self.play(Write(cabeza), Create(memoria), Create(disco_), FadeIn(rot_mem), FadeIn(rot_dis))
            self.play(FadeIn(log), FadeIn(rot_log), FadeIn(memtable), FadeIn(rot_memtable), run_time=0.6)
            self.wait_until_bookmark("LOG")
            token = token_escritura(ACENTO)
            self.play(FadeIn(token, shift=RIGHT * 0.4), run_time=0.3)
            self.play(ReplacementTransform(token.copy(), renglones_log[0]), run_time=0.6)
            self.wait_until_bookmark("MEM")
            llenas = [ranura(0, ACENTO)]
            self.play(ReplacementTransform(token, llenas[0]), run_time=0.6)
            for i in (1, 2):
                token = token_escritura(ACENTO)
                self.play(FadeIn(token, shift=RIGHT * 0.4), run_time=0.25)
                llenas.append(ranura(i, ACENTO))
                self.play(ReplacementTransform(token.copy(), renglones_log[i]),
                          ReplacementTransform(token, llenas[i]), run_time=0.5)
            self.wait_until_bookmark("FLUSH")
            primera = tablas[0]
            self.play(FadeIn(primera[0]), FadeIn(primera[1]), ReplacementTransform(VGroup(*llenas), primera[2]))
            self.play(LaggedStart(FadeIn(tablas[1], shift=UP * 0.2), FadeIn(tablas[2], shift=UP * 0.2), lag_ratio=0.4))
            self.wait_until_bookmark("TOMB")
            token = token_escritura(MAL)
            marca = ranura(0, MAL)
            rot_tumba = texto("tombstone", 22, MAL).next_to(memtable, RIGHT, buff=0.3)
            self.play(FadeIn(token, shift=RIGHT * 0.4), run_time=0.3)
            self.play(ReplacementTransform(token.copy(), renglones_log[3].set_color(MAL)),
                      ReplacementTransform(token, marca), FadeIn(rot_tumba), run_time=0.7)
            self.wait_until_bookmark("LEER")
            partes = [t[2][k] for t, k in zip(tablas, (0, 2, 1))]
            self.play(*[p.animate.set_stroke(ACENTO, width=7) for p in partes])
            self.play(*[Indicate(t[0], color=ACENTO, scale_factor=1.05) for t in tablas])
        self.limpiar()

    def bloom(self):
        cabeza = titulo("Bloom filter")
        tablas = VGroup(*[sstable(f"SSTable {i}", 2.0, 1.3) for i in range(1, 6)]).arrange(RIGHT, buff=0.3)
        tablas.move_to(DOWN * 1.0)
        vector = vector_bits([0, 0, 1, 0, 0, 1, 0, 0, 1, 0]).move_to(UP * 1.15)
        clave = mono("Pedro", 28).move_to(UP * 2.75)
        hashes = VGroup(*[
            Arrow(clave.get_bottom(), vector[0][i].get_top(), buff=0.1, color=TENUE, stroke_width=3) for i in (2, 4, 8)
        ])
        descartes = (0, 1, 3)
        veredictos = VGroup(*[
            texto("NO", 24, MAL, BOLD) if i in descartes else texto("TAL VEZ", 24, ACENTO, BOLD) for i in range(5)
        ])
        for v, t in zip(veredictos, tablas):
            v.next_to(t, DOWN, buff=0.25)
        regla_no = en_renglon("NO → definitivo", 28, TEXTO, LEFT * 3.2 + DOWN * 3.15)
        regla_talvez = en_renglon("TAL VEZ → comprobar", 28, TEXTO, RIGHT * 3.2 + DOWN * 3.15)
        regla_no[:2].set_color(MAL)
        regla_talvez[:6].set_color(ACENTO)

        with self.voiceover(
            text="Para no abrirlas todas, cada una tiene un Bloom filter: "
            "<bookmark mark='VECTOR'/>un vector de bits y varias funciones de hash. "
            "<bookmark mark='NO'/>Si dice que la clave no está, es definitivo: se descarta. "
            "<bookmark mark='TALVEZ'/>Si dice que puede estar, hay que comprobar."
        ):
            self.play(Write(cabeza), LaggedStart(*[FadeIn(t, shift=UP * 0.2) for t in tablas], lag_ratio=0.15))
            self.wait_until_bookmark("VECTOR")
            self.play(FadeIn(vector), FadeIn(clave))
            self.play(LaggedStart(*[GrowArrow(h) for h in hashes], lag_ratio=0.2))
            self.wait_until_bookmark("NO")
            cero = vector[0][4]
            self.play(cero[0].animate.set_stroke(MAL, width=6), cero[1].animate.set_color(MAL))
            self.play(Indicate(cero, color=MAL))
            self.play(*[tablas[i].animate.set_opacity(0.3) for i in descartes],
                      *[FadeIn(veredictos[i]) for i in descartes], FadeIn(regla_no))
            self.wait_until_bookmark("TALVEZ")
            self.play(*[tablas[i][0].animate.set_stroke(ACENTO, width=6) for i in (2, 4)],
                      *[FadeIn(veredictos[i]) for i in (2, 4)], FadeIn(regla_talvez))
        self.limpiar()

    def falsos(self):
        pregunta = VGroup(
            texto("¿Por qué se aceptan falsos positivos", 38),
            texto("pero no falsos negativos?", 38),
        ).arrange(DOWN, buff=0.25).move_to(UP * 1.2)
        filas = VGroup()
        for k, (falso, color, efecto) in enumerate((("falso positivo", ACENTO, "lentitud"), ("falso negativo", MAL, "error"))):
            y = DOWN * (0.9 + 1.0 * k)
            a = en_renglon(falso, 32, color, y, BOLD)
            a.shift(RIGHT * (-0.6 - a.get_right()[0]))
            signo = en_renglon("→", 32, TENUE, y)
            b = en_renglon(efecto, 32, TEXTO, y)
            b.shift(RIGHT * (0.6 - b.get_left()[0]))
            filas.add(VGroup(a, signo, b))

        with self.voiceover(
            text="La pregunta de la cátedra: ¿por qué se aceptan falsos positivos, pero no falsos negativos?"
        ):
            self.play(FadeIn(pregunta, shift=UP * 0.2))
        self.pausa_y_pensa(5)

        with self.voiceover(
            text="<bookmark mark='FP'/>Un falso positivo cuesta una búsqueda de más. "
            "<bookmark mark='FN'/>Un falso negativo descartaría la SSTable que tiene el dato. "
            "<bookmark mark='FIN'/>Uno es lentitud; el otro, un error."
        ):
            self.wait_until_bookmark("FP")
            self.play(FadeIn(filas[0][0], shift=RIGHT * 0.2))
            self.wait_until_bookmark("FN")
            self.play(FadeIn(filas[1][0], shift=RIGHT * 0.2))
            self.wait_until_bookmark("FIN")
            self.play(FadeIn(filas[0][1:], shift=RIGHT * 0.2))
            self.play(FadeIn(filas[1][1:], shift=RIGHT * 0.2))
        self.limpiar()

    def replicacion(self):
        cabeza = titulo("Replicar no es confirmar")
        aro = anillo(radio=2.2).move_to(LEFT * 1.2 + DOWN * 0.4)
        nodos = aro[1]
        coord = nodos[3]
        cliente = caja("cliente", TENUE, 1.8, 0.7, 24).move_to(LEFT * 5.5 + DOWN * 0.4)
        pedido = Arrow(cliente.get_right(), coord.get_left(), buff=0.1, color=ACENTO, stroke_width=4)
        replicas = [nodos[k] for k in (1, 0, 5)]
        envios = VGroup(*[
            Arrow(coord.get_center(), r.get_center(), buff=0.35, color=CASSANDRA, stroke_width=4) for r in replicas
        ])

        x0 = 2.4
        rf = mono("RF = 3", 32, CASSANDRA).move_to([x0, 2.0, 0], aligned_edge=LEFT)
        cl = mono("CL", 32, ACENTO).move_to([x0, 0.95, 0], aligned_edge=LEFT)
        niveles = VGroup()
        for k, nombre in enumerate(("ONE", "QUORUM", "ALL")):
            y = 0.1 - 0.8 * k
            fila = VGroup(mono(nombre, 28).move_to([x0, y, 0], aligned_edge=LEFT))
            for j in range(3):
                lleno = j <= k
                fila.add(Circle(radius=0.13, stroke_color=BIEN, stroke_width=3, fill_color=BIEN,
                                fill_opacity=0.9 if lleno else 0).move_to([x0 + 3.0 + 0.45 * j, y, 0]))
            niveles.add(fila)

        with self.voiceover(
            text="El factor de replicación dice cuántas copias hay: "
            "<bookmark mark='RF'/>con tres, la escritura va a tres nodos. "
            "<bookmark mark='CL'/>El nivel de consistencia dice cuántas tienen que confirmar, y se elige por consulta: "
            "<bookmark mark='ONE'/>una, "
            "<bookmark mark='QUORUM'/>la mayoría, que es el quórum, "
            "<bookmark mark='ALL'/>o todas. "
            "<bookmark mark='DIF'/>Replicar no es confirmar."
        ):
            self.play(Write(cabeza), FadeIn(aro), FadeIn(cliente), GrowArrow(pedido), pintar(coord, ACENTO))
            self.wait_until_bookmark("RF")
            self.play(LaggedStart(*[GrowArrow(e) for e in envios], lag_ratio=0.2),
                      *[pintar(r, CASSANDRA, 0.6) for r in replicas], FadeIn(rf))
            self.wait_until_bookmark("CL")
            self.play(FadeIn(cl))
            for k, marca in enumerate(("ONE", "QUORUM", "ALL")):
                self.wait_until_bookmark(marca)
                self.play(FadeIn(niveles[k], shift=RIGHT * 0.2), pintar(replicas[k], BIEN, 0.6), run_time=0.6)
            self.wait_until_bookmark("DIF")
            self.play(Indicate(rf, color=CASSANDRA), Indicate(cl, color=ACENTO))
        self.limpiar()

    def lectura(self):
        cabeza = titulo("Lectura y read repair")
        coord = disco(ACENTO, 0.45).move_to(LEFT * 4.3 + DOWN * 0.3)
        rot_coord = texto("coordinador", 24, ACENTO).next_to(coord, DOWN, buff=0.2)
        replicas = VGroup(*[
            VGroup(disco(CASSANDRA, 0.45), texto(n, 28, TEXTO, BOLD)).move_to([2.4, y, 0])
            for n, y in (("A", 1.9), ("B", -0.3), ("C", -2.5))
        ])
        for r in replicas:
            r[1].move_to(r[0])
        horas = VGroup(*[mono(h, 28, TENUE).next_to(r, RIGHT, buff=0.35) for h, r in zip(("10:00", "10:05", "09:58"), replicas)])
        pedidos = VGroup(*[Arrow(coord.get_center(), r.get_center(), buff=0.6, color=TENUE, stroke_width=4) for r in replicas])
        rot_completo = rotulo_sobre(pedidos[0], "dato completo", 1)
        rot_hash_b = rotulo_sobre(pedidos[1], "digest", 1, fuente=mono)
        rot_hash_c = rotulo_sobre(pedidos[2], "digest", -1, fuente=mono)
        nuevas = VGroup(*[mono("10:05", 28, BIEN).move_to(horas[i]) for i in (0, 2)])

        with self.voiceover(
            text="Al leer, <bookmark mark='DIRECT'/>el coordinador pide el dato completo a una réplica, "
            "<bookmark mark='DIGEST'/>y a las otras, solo un resumen: el digest. "
            "<bookmark mark='COMPARA'/>Si no coinciden, gana el timestamp más reciente, "
            "<bookmark mark='REPAIR'/>y las copias viejas se corrigen: eso es el read repair."
        ):
            self.play(Write(cabeza), FadeIn(coord), FadeIn(rot_coord), FadeIn(replicas), FadeIn(horas))
            self.wait_until_bookmark("DIRECT")
            self.play(GrowArrow(pedidos[0]), pedidos[0].animate.set_color(CASSANDRA), FadeIn(rot_completo))
            self.wait_until_bookmark("DIGEST")
            self.play(GrowArrow(pedidos[1]), GrowArrow(pedidos[2]), FadeIn(rot_hash_b), FadeIn(rot_hash_c))
            self.wait_until_bookmark("COMPARA")
            self.play(horas[1].animate.set_color(ACENTO).scale(1.2), horas[0].animate.set_color(MAL),
                      horas[2].animate.set_color(MAL))
            self.wait_until_bookmark("REPAIR")
            self.play(ReplacementTransform(horas[0], nuevas[0]), ReplacementTransform(horas[2], nuevas[1]),
                      pintar(replicas[0][0], BIEN), pintar(replicas[2][0], BIEN))
        self.limpiar()

    def cap(self):
        cabeza = titulo("Cassandra en CAP")
        marca = sello("AP", COLOR_AP, 30).scale(1.8).move_to(UP * 1.4)
        regla = Line(LEFT * 4.0, RIGHT * 4.0, color=TENUE, stroke_width=4).move_to(DOWN * 1.1)
        posiciones = [regla.point_from_proportion(p) for p in (0.08, 0.5, 0.92)]
        marcas = VGroup(*[Line(UP * 0.15, DOWN * 0.15, color=TENUE, stroke_width=4).move_to(p) for p in posiciones])
        nombres = VGroup(*[mono(n, 26).next_to(p, DOWN, buff=0.3) for n, p in zip(("ONE", "QUORUM", "ALL"), posiciones)])
        extremos = VGroup(
            en_renglon("disponibilidad", 26, COLOR_AP, posiciones[0] + UP * 0.55),
            en_renglon("consistencia", 26, ACENTO, posiciones[2] + UP * 0.55),
        )
        cursor = Dot(posiciones[0], radius=0.14, color=ACENTO)

        with self.voiceover(
            text="La cátedra la ubica en AP: ante una partición sigue respondiendo, "
            "y las copias convergen con el tiempo. "
            "<bookmark mark='AJUSTE'/>Pero cada consulta puede pedir más consistencia, a costa de disponibilidad."
        ):
            self.play(Write(cabeza), FadeIn(marca, scale=1.3))
            self.wait_until_bookmark("AJUSTE")
            self.play(Create(regla), FadeIn(marcas), FadeIn(nombres), FadeIn(extremos), FadeIn(cursor))
            self.play(cursor.animate.move_to(posiciones[2]), run_time=1.5)
        self.limpiar()

    def ficha(self):
        cabeza = titulo("Cassandra", CASSANDRA)
        arriba = balance(GANA, RESIGNA)
        abajo = cuando(USALO, EVITALO)
        # Las cuatro columnas comparten los mismos dos bordes izquierdos.
        abajo[0].shift(RIGHT * (arriba[0].get_left()[0] - abajo[0].get_left()[0]))
        x_derecha = max(arriba[1].get_left()[0], abajo[0].get_right()[0] + 1.2)
        for columna_ in (arriba[1], abajo[1]):
            columna_.shift(RIGHT * (x_derecha - columna_.get_left()[0]))
        abajo.shift(UP * (arriba.get_bottom()[1] - 0.8 - abajo.get_top()[1]))
        VGroup(arriba, abajo).move_to(DOWN * 0.35)

        with self.voiceover(
            text="<bookmark mark='G1'/>Gana escrituras masivas: agregar es barato, y el anillo crece sumando nodos. "
            "<bookmark mark='G2'/>No tiene punto único de falla. "
            "<bookmark mark='G3'/>Y ajusta la consistencia por consulta. "
            "<bookmark mark='R1'/>Resigna las consultas que no previste, "
            "<bookmark mark='R2'/>los joins y los filtros libres, "
            "<bookmark mark='R3'/>y duplica datos."
        ):
            self.play(Write(cabeza), FadeIn(arriba[0][0]), FadeIn(arriba[1][0]))
            for k, marca in enumerate(("G1", "G2", "G3")):
                self.wait_until_bookmark(marca)
                self.play(FadeIn(arriba[0][k + 1], shift=RIGHT * 0.2), run_time=0.6)
            for k, marca in enumerate(("R1", "R2", "R3")):
                self.wait_until_bookmark(marca)
                self.play(FadeIn(arriba[1][k + 1], shift=RIGHT * 0.2), run_time=0.6)

        with self.voiceover(
            text="<bookmark mark='S1'/>Conviene para series temporales, como los sensores de una flota de camiones: "
            "una partición por sensor, ordenada por fecha. "
            "<bookmark mark='S2'/>Y para eventos a gran escala, como logs. "
            "<bookmark mark='N1'/>No conviene para consultas ad hoc, "
            "<bookmark mark='N2'/>ni para transacciones ACID."
        ):
            self.play(FadeIn(abajo[0][0]), FadeIn(abajo[1][0]))
            for k, marca in enumerate(("S1", "S2")):
                self.wait_until_bookmark(marca)
                self.play(FadeIn(abajo[0][k + 1], shift=RIGHT * 0.2), run_time=0.6)
            for k, marca in enumerate(("N1", "N2")):
                self.wait_until_bookmark(marca)
                self.play(FadeIn(abajo[1][k + 1], shift=RIGHT * 0.2), run_time=0.6)
        self.wait(1.5)
        self.limpiar()

    def cierre(self):
        aro = anillo(radio=1.4).move_to(LEFT * 3.6 + UP * 0.2)
        rot_aro = texto("Cassandra", 34, CASSANDRA, BOLD).next_to(aro, DOWN, buff=0.45)
        puntos = [RIGHT * 2.2 + UP * 1.3, RIGHT * 4.6 + UP * 1.1, RIGHT * 3.3 + UP * 0.0,
                  RIGHT * 2.0 + DOWN * 1.0, RIGHT * 4.8 + DOWN * 1.1]
        vertices = VGroup(*[disco(NEO4J, 0.3).move_to(p) for p in puntos])
        aristas = VGroup(*[
            Line(puntos[i], puntos[j], color=NEO4J, stroke_width=4).set_z_index(-1)
            for i, j in ((0, 1), (0, 2), (1, 2), (2, 3), (2, 4), (3, 4), (1, 4))
        ])
        rot_grafo = texto("Neo4j", 34, NEO4J, BOLD).move_to([3.4, rot_aro.get_y(), 0])

        with self.voiceover(
            text="Cassandra resigna consistencia inmediata y consultas libres para poder crecer. "
            "<bookmark mark='NEO'/>Neo4j pone en el centro justo lo que Cassandra evita: las relaciones."
        ):
            self.play(FadeIn(aro), FadeIn(rot_aro))
            self.wait_until_bookmark("NEO")
            self.play(FadeIn(vertices), FadeIn(rot_grafo))
            self.play(LaggedStart(*[Create(a) for a in aristas], lag_ratio=0.15), run_time=1.5)
        self.wait(0.5)
        self.limpiar()
