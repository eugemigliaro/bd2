from manim import *

from estilo import *

GANA = ["Velocidad de memoria", "Estructuras con operaciones", "Expiración (TTL)"]
RESIGNA = ["Datos limitados por la RAM", "Consultas por valor", "Durabilidad estricta"]
USALO = ["Sesiones y carritos", "Rankings y contadores", "Caché"]
EVITALO = ["Relaciones entre datos", "Consultas por contenido"]


def tilde(color: str = BIEN) -> VMobject:
    marca = VMobject(stroke_color=color, stroke_width=6)
    marca.set_points_as_corners([LEFT * 0.17 + UP * 0.02, DOWN * 0.15 + LEFT * 0.03, RIGHT * 0.2 + UP * 0.22])
    return marca


def rayo(color: str = MAL) -> VMobject:
    zigzag = VMobject(stroke_color=color, stroke_width=7)
    zigzag.set_points_as_corners([UP * 0.38 + RIGHT * 0.1, LEFT * 0.08 + UP * 0.02, RIGHT * 0.08 + DOWN * 0.02,
                                  DOWN * 0.38 + LEFT * 0.1])
    return zigzag


def alerta() -> VGroup:
    circulo = Circle(radius=0.22, stroke_color=MAL, fill_color=MAL, fill_opacity=0.3)
    return VGroup(circulo, texto("!", 26, MAL, BOLD).move_to(circulo))


def valor_opaco() -> VGroup:
    rect = RoundedRectangle(corner_radius=0.1, width=2.2, height=0.6, stroke_color=TENUE,
                            fill_color=TENUE, fill_opacity=0.45)
    return VGroup(rect, mono("?", 26, FONDO).move_to(rect))


def par_opaco(clave: str, y: float) -> VGroup:
    llave = mono(clave, 26).move_to([-0.7, y, 0], aligned_edge=RIGHT)
    signo = mono("→", 26, TENUE).move_to([0.0, y, 0])
    return VGroup(llave, signo, valor_opaco().move_to([1.7, y, 0]))


def par_tipado(tipo: str, clave: str, valor: str, y: float) -> VGroup:
    nombre = texto(tipo, 26, REDIS).move_to([-3.4, y, 0], aligned_edge=RIGHT)
    llave = mono(clave, 24).move_to([-3.0, y, 0], aligned_edge=LEFT)
    signo = mono("→", 24, TENUE).move_to([-0.6, y, 0])
    contenido = mono(valor, 24).move_to([-0.1, y, 0], aligned_edge=LEFT)
    return VGroup(nombre, llave, signo, contenido)


class Bloque(EscenaBD2):
    def construct(self):
        self.tarjeta("III · Qué resigna cada motor", "Redis")
        self.clave_valor()
        self.persistencia()
        self.replicacion()
        self.sentinel()
        self.consigna()
        self.ficha()

    def clave_valor(self):
        encabezado = titulo("Clave-valor")
        operaciones = VGroup(*[caja(op, REDIS, 1.5, 0.6, 24) for op in ("PUT", "GET", "DEL")])
        operaciones.arrange(RIGHT, buff=0.5).move_to(UP * 1.9)
        filas = [par_opaco(k, y) for k, y in (("sesion:9f", 0.5), ("user:42", -0.4), ("carrito:7", -1.3))]

        with self.voiceover(
            text="Clave-valor es una tabla hash: todo se accede por clave. "
            "<bookmark mark='P'/>Put guarda, <bookmark mark='G'/>get lee <bookmark mark='D'/>y del borra. "
            "<bookmark mark='BLOB'/>En el modelo puro, la base no ve qué hay en el valor."
        ):
            self.play(Write(encabezado), FadeIn(filas[0]), FadeIn(filas[1]))
            self.wait_until_bookmark("P")
            self.play(FadeIn(operaciones[0]), FadeIn(filas[2], shift=RIGHT * 0.4), run_time=0.6)
            self.wait_until_bookmark("G")
            self.play(FadeIn(operaciones[1]), Indicate(filas[0][2], color=ACENTO), run_time=0.6)
            self.wait_until_bookmark("D")
            self.play(FadeIn(operaciones[2]), FadeOut(filas[1], shift=LEFT * 0.4), run_time=0.6)
            self.wait_until_bookmark("BLOB")
            self.play(*[Indicate(f[2][1], color=ACENTO, scale_factor=1.6) for f in (filas[0], filas[2])])

        tipados = VGroup(*[
            par_tipado(tipo, clave, valor, y)
            for (tipo, clave, valor), y in zip(
                (("string", "saludo", '"hola"'),
                 ("hash", "user:42", "{nombre: Ana, edad: 30}"),
                 ("list", "cola", "[a, b, c, d]"),
                 ("set", "colores", "{rojo, azul, verde}"),
                 ("sorted set", "ranking", "ana:950  bob:720  eva:610")),
                (1.5, 0.7, -0.1, -0.9, -1.7),
            )
        ])
        tipados.set_x(0)
        reloj = mono("TTL 3", 22, ACENTO).next_to(tipados[0], RIGHT, buff=0.5)
        cuenta = [mono(f"TTL {n}", 22, ACENTO).move_to(reloj) for n in (2, 1)]
        memoria = SurroundingRectangle(tipados[1:], color=REDIS, buff=0.4, corner_radius=0.15, stroke_width=4)
        rotulo_ram = texto("RAM", 28, REDIS, BOLD).next_to(memoria, UP, buff=0.12, aligned_edge=LEFT)
        estructuras = titulo("Valores con estructura")

        with self.voiceover(
            text="Redis matiza eso: el valor tiene estructura, con operaciones propias. "
            "<bookmark mark='TTL'/>Además, una clave puede vencer sola. "
            "<bookmark mark='RAM'/>Y todo vive en memoria: de ahí la velocidad, <bookmark mark='LIM'/>y también el límite."
        ):
            self.play(FadeOut(operaciones), *[FadeOut(f) for f in (filas[0], filas[2])],
                      ReplacementTransform(encabezado, estructuras), run_time=0.6)
            self.play(LaggedStart(*[FadeIn(f, shift=UP * 0.2) for f in tipados], lag_ratio=0.25), run_time=2.0)
            self.wait_until_bookmark("TTL")
            self.play(FadeIn(reloj), run_time=0.3)
            for siguiente in cuenta:
                self.play(Transform(reloj, siguiente), run_time=0.35)
            self.play(FadeOut(reloj), FadeOut(tipados[0]), run_time=0.4)
            self.wait_until_bookmark("RAM")
            self.play(Create(memoria), FadeIn(rotulo_ram))
            self.wait_until_bookmark("LIM")
            self.play(memoria.animate.set_stroke(MAL), rotulo_ram.animate.set_color(MAL))
        self.limpiar()

    def persistencia(self):
        encabezado = titulo("Persistencia")
        xs = [-3.8 + 0.6 * i for i in range(13)] + [3.8]
        caida = 4.1

        def linea_de_tiempo(nombre: str, y: float) -> tuple[Arrow, Text, VGroup]:
            eje = Arrow([-4.3, y, 0], [5.2, y, 0], buff=0, color=TENUE, stroke_width=3,
                        max_tip_length_to_length_ratio=0.03)
            rotulo = texto(nombre, 32, REDIS, BOLD).next_to(eje, LEFT, buff=0.35)
            puntos = VGroup(*[Dot([x, y, 0], radius=0.07, color=TEXTO) for x in xs])
            return eje, rotulo, puntos

        def perdida(desde: float, y: float, etiqueta: str) -> VGroup:
            zona = Rectangle(width=caida - desde, height=0.7, stroke_width=0, fill_color=MAL, fill_opacity=0.25)
            zona.move_to([(desde + caida) / 2, y, 0])
            return VGroup(zona, texto(etiqueta, 26, MAL, BOLD).next_to(zona, DOWN, buff=0.15))

        y_rdb, y_aof = 1.0, -1.6
        eje_rdb, rotulo_rdb, puntos_rdb = linea_de_tiempo("RDB", y_rdb)
        eje_aof, rotulo_aof, puntos_aof = linea_de_tiempo("AOF", y_aof)
        fotos = VGroup(*[
            Square(0.32, stroke_color=REDIS, fill_color=REDIS, fill_opacity=0.5).move_to([x, y_rdb, 0])
            for x in (-1.1, 1.9)
        ])
        registro = Line([xs[0] - 0.1, y_aof + 0.3, 0], [xs[-2] + 0.1, y_aof + 0.3, 0], color=REDIS, stroke_width=10)
        perdida_rdb = perdida(2.06, y_rdb, "minutos")
        perdida_aof = perdida(3.6, y_aof, "≤ 1 s")
        rayo_rdb = rayo().move_to([caida, y_rdb, 0])
        rayo_aof = rayo().move_to([caida, y_aof, 0])
        perdidos_rdb = [p for p in puntos_rdb if p.get_x() > 1.9]

        with self.voiceover(
            text="Si se corta la luz, ¿qué se pierde? "
            "<bookmark mark='RDB'/>Con erre de be, Redis saca una foto cada tanto: "
            "<bookmark mark='C1'/>perdés lo posterior a la última, pueden ser minutos. "
            "<bookmark mark='AOF'/>Con a o efe, anota cada escritura y la reproduce al arrancar: "
            "<bookmark mark='C2'/>por defecto, perdés como mucho un segundo."
        ):
            self.play(Write(encabezado), GrowArrow(eje_rdb), GrowArrow(eje_aof),
                      FadeIn(rotulo_rdb), FadeIn(rotulo_aof))
            self.play(LaggedStart(*[FadeIn(p, scale=0.5) for p in (*puntos_rdb, *puntos_aof)], lag_ratio=0.04),
                      run_time=1.0)
            self.wait_until_bookmark("RDB")
            self.play(LaggedStart(*[FadeIn(f, scale=1.4) for f in fotos], lag_ratio=0.5))
            self.wait_until_bookmark("C1")
            self.play(FadeIn(rayo_rdb, scale=1.5), FadeIn(perdida_rdb), *[p.animate.set_color(MAL) for p in perdidos_rdb])
            self.wait_until_bookmark("AOF")
            self.play(Create(registro), run_time=1.5, rate_func=linear)
            self.wait_until_bookmark("C2")
            self.play(FadeIn(rayo_aof, scale=1.5), FadeIn(perdida_aof), puntos_aof[-1].animate.set_color(MAL))
        self.limpiar()

    def replicacion(self):
        encabezado = titulo("Replicación")
        cliente = caja("cliente", TENUE, 1.8, 0.7, 24).move_to(LEFT * 4.8)
        maestro = nodo("M", REDIS, 0.55, 30).move_to(LEFT * 1.0)
        replicas = VGroup(nodo("R", REDIS, 0.5, 28).move_to(RIGHT * 3.6 + UP * 1.4),
                          nodo("R", REDIS, 0.5, 28).move_to(RIGHT * 3.6 + DOWN * 1.4))
        enlaces = VGroup(*[flecha(maestro, r) for r in replicas])
        escritura = Arrow(cliente.get_right(), maestro.get_left(), buff=0.15, color=ACENTO, stroke_width=4)
        orden = mono("SET x 2", 22, ACENTO).next_to(escritura, UP, buff=0.15)
        ok = mono("OK", 26, BIEN).next_to(cliente, DOWN, buff=0.3)
        copias = VGroup(*[Dot(maestro.get_center(), radius=0.09, color=ACENTO) for _ in replicas])

        with self.voiceover(
            text="El maestro copia sus escrituras <bookmark mark='REP'/>a réplicas que solo leen, "
            "<bookmark mark='OK'/>y confirma sin esperarlas."
        ):
            self.play(Write(encabezado), FadeIn(cliente), FadeIn(maestro))
            self.play(GrowArrow(escritura), FadeIn(orden))
            self.wait_until_bookmark("REP")
            self.play(FadeIn(replicas), *[GrowArrow(e) for e in enlaces])
            self.wait_until_bookmark("OK")
            self.play(FadeIn(ok, shift=UP * 0.2), run_time=0.5)
            self.add(copias)
            self.play(*[c.animate.move_to(e.get_end()) for c, e in zip(copias, enlaces)], run_time=1.5)
            self.play(FadeOut(copias), *[Indicate(r, color=ACENTO, scale_factor=1.1) for r in replicas], run_time=0.5)
        self.limpiar()

        transaccion = titulo("Transacciones")
        comandos = VGroup(*[mono(c, 28) for c in ("MULTI", "SET a 1", "INCR b", "EXEC")])
        comandos.arrange(DOWN, aligned_edge=LEFT, buff=0.25)
        for extremo in (comandos[0], comandos[-1]):
            extremo.set_color(REDIS)
        lote = SurroundingRectangle(comandos, color=REDIS, buff=0.35, corner_radius=0.15)
        bloque = VGroup(lote, comandos).move_to(LEFT * 1.6)
        sin_rollback = texto("sin rollback", 30, MAL, BOLD).next_to(bloque, RIGHT, buff=1.0)

        with self.voiceover(
            text="Multi y exec corren varios comandos en bloque, sin que otro cliente se meta. "
            "<bookmark mark='RB'/>Pero no hay rollback."
        ):
            self.play(Write(transaccion), FadeIn(comandos, lag_ratio=0.2), Create(lote))
            self.wait_until_bookmark("RB")
            self.play(FadeIn(sin_rollback, shift=LEFT * 0.2))
        self.limpiar()

    def sentinel(self):
        encabezado = titulo("Sentinel")
        servidores = VGroup(nodo("R", REDIS, 0.5, 28), nodo("M", REDIS, 0.55, 30), nodo("R", REDIS, 0.5, 28))
        for s, x in zip(servidores, (-2.4, 0.6, 3.6)):
            s.move_to([x, -1.9, 0])
        replica_nueva, maestro, _ = servidores
        enlaces = VGroup(flecha(maestro, servidores[0]), flecha(maestro, servidores[2]))
        centinelas = VGroup(*[nodo("S", ACENTO, 0.4, 26).move_to([x, 1.0, 0]) for x in (-2.4, 0.6, 3.6)])
        vigilancia = VGroup(*[
            DashedLine(c.get_bottom(), s.get_top(), buff=0.12, dash_length=0.12, color=ACENTO, stroke_width=3)
            for c, s in zip(centinelas, servidores)
        ])
        cliente = caja("cliente", TENUE, 1.8, 0.7, 24).move_to([-5.6, 1.0, 0])
        consulta = Arrow(cliente.get_right(), centinelas[0].get_left(), buff=0.12, color=TEXTO, stroke_width=4)
        pregunta = mono("¿M?", 24).next_to(consulta, UP, buff=0.12)
        conexion = Line(cliente.get_bottom(), maestro.get_left(), buff=0.12, color=ACENTO, stroke_width=4)
        aviso = alerta().next_to(centinelas[2], RIGHT, buff=0.35)
        cruz = Cross(stroke_color=MAL, scale_factor=0.45).move_to(maestro)
        votos = VGroup(*[tilde().next_to(c, UR, buff=0.02) for c in centinelas[:2]])
        quorum = mono("quórum 2", 24, ACENTO).next_to(centinelas[2], RIGHT, buff=0.5)
        nueva_m = texto("M", 30).move_to(replica_nueva)
        conexion_nueva = Line(cliente.get_bottom(), replica_nueva.get_left(), buff=0.12, color=BIEN, stroke_width=4)

        with self.voiceover(
            text="¿Y si cae el maestro? <bookmark mark='ENT'/>Entra Sentinel: procesos que "
            "<bookmark mark='MON'/>vigilan maestro y réplicas, <bookmark mark='NOT'/>avisan si algo falla "
            "<bookmark mark='CFG'/>y le dicen al cliente dónde está el maestro. "
            "<bookmark mark='CAE'/>Si el maestro cae, <bookmark mark='VOT'/>los Sentinels votan y, "
            "con quórum, <bookmark mark='PRO'/>promueven una réplica."
        ):
            self.play(Write(encabezado), FadeIn(servidores), *[GrowArrow(e) for e in enlaces], FadeIn(cliente))
            self.wait_until_bookmark("ENT")
            self.play(LaggedStart(*[FadeIn(c, shift=DOWN * 0.2) for c in centinelas], lag_ratio=0.2))
            self.wait_until_bookmark("MON")
            self.play(LaggedStart(*[Create(v) for v in vigilancia], lag_ratio=0.2))
            self.wait_until_bookmark("NOT")
            self.play(FadeIn(aviso, scale=1.4), run_time=0.5)
            self.play(FadeOut(aviso, shift=RIGHT * 0.6), run_time=0.5)
            self.wait_until_bookmark("CFG")
            self.play(GrowArrow(consulta), FadeIn(pregunta))
            self.play(Create(conexion))
            self.wait_until_bookmark("CAE")
            self.play(Create(cruz), maestro.animate.set_opacity(0.3), conexion.animate.set_color(MAL),
                      FadeOut(consulta), FadeOut(pregunta), FadeOut(vigilancia[1]), FadeOut(enlaces))
            self.wait_until_bookmark("VOT")
            self.play(LaggedStart(*[Create(v) for v in votos], lag_ratio=0.4), FadeIn(quorum))
            self.wait_until_bookmark("PRO")
            self.play(Transform(replica_nueva[1], nueva_m), replica_nueva[0].animate.set_stroke(width=8),
                      FadeOut(conexion), Create(conexion_nueva))
        self.limpiar()

    def consigna(self):
        encabezado = titulo("Redis Sentinel: ¿V o F?")
        afirmaciones = [
            ("A", "Es un proveedor de configuración: informa dónde está el master."),
            ("B", "Vigila el estado de los master nodes y slave nodes."),
            ("C", "Si un master falla, el administrador de Sentinel inicia el failover."),
        ]
        items = VGroup(*[
            VGroup(texto(letra, 28, ACENTO, BOLD), texto(frase, 26)).arrange(RIGHT, buff=0.3)
            for letra, frase in afirmaciones
        ]).arrange(DOWN, aligned_edge=LEFT, buff=0.95)
        items.scale_to_fit_width(min(items.width, 11.0)).move_to(RIGHT * 0.5 + DOWN * 0.2)

        with self.voiceover(text="Esta salió en dos finales. Pausá y decidí."):
            self.play(Write(encabezado))
            self.play(LaggedStart(*[FadeIn(i, shift=RIGHT * 0.2) for i in items], lag_ratio=0.2))
        self.pausa_y_pensa(5)

        respuestas = [
            ("A. Verdadera: el cliente le pregunta a Sentinel dónde está el maestro.",
             veredicto(True), "el cliente pregunta dónde está el maestro"),
            ("B. Verdadera: vigila maestro y réplicas.",
             veredicto(True), "monitorea maestro y réplicas"),
            ("C. Falsa. No lo inicia un administrador: lo inician los propios Sentinels, cuando se ponen de acuerdo.",
             veredicto(False), "lo inician los Sentinels, por quórum"),
        ]
        for item, (narracion, marca, motivo) in zip(items, respuestas):
            marca.scale(0.8).next_to(item, LEFT, buff=0.3)
            razon = texto(motivo, 22, TENUE).next_to(item[1], DOWN, buff=0.12, aligned_edge=LEFT)
            with self.voiceover(text=narracion):
                self.play(*[i.animate.set_opacity(1 if i is item else 0.4) for i in items], run_time=0.5)
                self.play(FadeIn(marca, scale=1.3), FadeIn(razon, shift=UP * 0.1))
        self.play(items.animate.set_opacity(1))
        self.wait(0.5)
        self.limpiar()

    def ficha(self):
        nombre = texto("Redis", 72, REDIS, BOLD).move_to(LEFT * 1.0)
        sello_cp = sello("CP", COLOR_CP, 40).next_to(nombre, RIGHT, buff=0.6)
        sello_ca = sello("CA", COLOR_CA, 28).next_to(sello_cp, DOWN, buff=0.5)
        otra = texto("otra clase", 22, TENUE).next_to(sello_ca, RIGHT, buff=0.25)

        with self.voiceover(
            text="La cátedra pone a Redis en CP. "
            "<bookmark mark='CA'/>Otra clase, en CA, porque no reparte datos entre nodos."
        ):
            self.play(FadeIn(nombre), FadeIn(sello_cp, scale=1.2))
            self.wait_until_bookmark("CA")
            self.play(FadeIn(sello_ca), FadeIn(otra))

        encabezado = titulo("Redis", REDIS)
        pros = balance(GANA, RESIGNA).next_to(encabezado, DOWN, buff=0.6).set_x(0)
        usos = cuando(USALO, EVITALO).next_to(pros, DOWN, buff=0.7).set_x(0)

        with self.voiceover(
            text="La ficha. <bookmark mark='GAN'/>Gana <bookmark mark='G0'/>velocidad de memoria, "
            "<bookmark mark='G1'/>estructuras con operaciones <bookmark mark='G2'/>y expiración. "
            "<bookmark mark='RES'/>Resigna <bookmark mark='R0'/>tamaño, porque todo debe entrar en la RAM, "
            "<bookmark mark='R1'/>consultas por valor, porque solo busca por clave, "
            "<bookmark mark='R2'/>y durabilidad estricta."
        ):
            self.play(FadeOut(sello_cp), FadeOut(sello_ca), FadeOut(otra), ReplacementTransform(nombre, encabezado))
            self.wait_until_bookmark("GAN")
            self.play(FadeIn(pros[0][0]), run_time=0.4)
            for k, item in enumerate(pros[0][1:]):
                self.wait_until_bookmark(f"G{k}")
                self.play(FadeIn(item, shift=RIGHT * 0.2), run_time=0.4)
            self.wait_until_bookmark("RES")
            self.play(FadeIn(pros[1][0]), run_time=0.4)
            for k, item in enumerate(pros[1][1:]):
                self.wait_until_bookmark(f"R{k}")
                self.play(FadeIn(item, shift=RIGHT * 0.2), run_time=0.4)

        with self.voiceover(
            text="<bookmark mark='USA'/>Usalo para <bookmark mark='S0'/>sesiones y carritos, "
            "<bookmark mark='S1'/>para rankings y contadores, como el juego del final: puntaje por usuario "
            "y millones de escrituras por segundo. <bookmark mark='S2'/>Y como caché. "
            "<bookmark mark='EVI'/>Evitalo <bookmark mark='N0'/>si importan las relaciones entre datos "
            "<bookmark mark='N1'/>o si buscás por el contenido."
        ):
            self.wait_until_bookmark("USA")
            self.play(FadeIn(usos[0][0]), run_time=0.4)
            for k, item in enumerate(usos[0][1:]):
                self.wait_until_bookmark(f"S{k}")
                self.play(FadeIn(item, shift=RIGHT * 0.2), run_time=0.4)
            self.wait_until_bookmark("EVI")
            self.play(FadeIn(usos[1][0]), run_time=0.4)
            for k, item in enumerate(usos[1][1:]):
                self.wait_until_bookmark(f"N{k}")
                self.play(FadeIn(item, shift=RIGHT * 0.2), run_time=0.4)

        with self.voiceover(
            text="Redis cambia tamaño y durabilidad por velocidad. "
            "El próximo motor también es clave-valor, pero administrado: DynamoDB."
        ):
            self.wait(0.1)
        self.wait(0.5)
        self.limpiar()
