from manim import *

from estilo import *


def servidor(color: str, escala: float = 1.0) -> VGroup:
    cuerpo = RoundedRectangle(corner_radius=0.1, width=1.0, height=1.4, stroke_color=color,
                              fill_color=color, fill_opacity=0.15)
    ranuras = VGroup(*[Line(LEFT * 0.3, RIGHT * 0.3, color=color, stroke_width=3) for _ in range(3)])
    ranuras.arrange(DOWN, buff=0.28).move_to(cuerpo)
    return VGroup(cuerpo, ranuras).scale(escala)


def nube(color: str) -> VMobject:
    bultos = [Circle(radius=r).move_to(c) for r, c in (
        (1.15, LEFT * 2.3 + DOWN * 0.35), (1.6, LEFT * 0.6 + UP * 0.35),
        (1.35, RIGHT * 1.3 + UP * 0.15), (1.05, RIGHT * 2.75 + DOWN * 0.4),
    )]
    base = Rectangle(width=5.2, height=1.2).move_to(DOWN * 0.85 + RIGHT * 0.2)
    forma = Union(*bultos, base)
    forma.set_stroke(color, 4).set_fill(color, 0.08)
    return forma


def celda(valor: str, color: str, ancho: float | None = None, tam: float = 24, alto: float = 0.62) -> VGroup:
    etiqueta = mono(valor, tam)
    rect = RoundedRectangle(corner_radius=0.1, width=ancho or etiqueta.width + 0.5, height=alto,
                            stroke_color=color, fill_color=color, fill_opacity=0.12)
    return VGroup(rect, etiqueta.move_to(rect))


def pintar(c: VGroup, color: str, opacidad: float = 0.22) -> None:
    c[0].set_stroke(color).set_fill(color, opacidad)


def candado(abierto: bool, color: str) -> VGroup:
    cuerpo = RoundedRectangle(corner_radius=0.06, width=0.56, height=0.44, stroke_color=color,
                              fill_color=color, fill_opacity=0.3)
    arriba = cuerpo.get_top()
    arco = Arc(radius=0.17, start_angle=0, angle=PI, color=color, stroke_width=5).move_arc_center_to(arriba + UP * 0.14)
    patas = VGroup(*[Line(arriba + LEFT * 0.17 * s + UP * 0.14, arriba + LEFT * 0.17 * s, color=color, stroke_width=5)
                     for s in (1, -1)])
    asa = VGroup(arco, patas)
    if abierto:
        asa.shift(UP * 0.18)
    return VGroup(cuerpo, asa)


def codigo(fuente: str, tam: float = 23) -> Text:
    # Sin ligaduras, Text crea un submobject por carácter (los espacios son puntos vacíos), y `tramo` puede indexar.
    return Text(fuente, font=MONO, font_size=tam, color=TEXTO, line_spacing=0.9, disable_ligatures=True)


def tramo(t: Text, fuente: str, sub: str, n: int = 0) -> VGroup:
    """Glifos de la n-ésima aparición de `sub` en `fuente`."""
    inicio = -1
    for _ in range(n + 1):
        inicio = fuente.index(sub, inicio + 1)
    return VGroup(*t.submobjects[inicio:inicio + len(sub)])


PUT = """aws dynamodb put-item --table-name Usuarios \\
  --item '{"Email":  {"S": "juan@example.com"},
           "Fecha":  {"S": "2025-01-01"},
           "Nombre": {"S": "Juan Pérez"},
           "Edad":   {"N": "35"}}'"""

QUERY = """aws dynamodb query --table-name Usuarios \\
  --key-condition-expression 'Email = :e' \\
  --expression-attribute-values \\
    '{":e": {"S": "juan@example.com"}}'"""


class Bloque(EscenaBD2):
    def construct(self):
        self.tarjeta("III · Qué resigna cada motor", "DynamoDB")
        self.servicio()
        self.claves()
        self.particiones()
        self.indices()
        self.capacidad()
        self.comandos()
        self.ficha()
        self.cierre()

    def servicio(self):
        cielo = nube(DYNAMO).move_to(UP * 0.5)
        servidores = VGroup(*[servidor(DYNAMO, 0.7) for _ in range(3)]).arrange(RIGHT, buff=0.9)
        servidores.move_to(cielo.get_center() + UP * 0.05)
        datos = VGroup(*[
            Square(0.26, stroke_width=0, fill_color=c, fill_opacity=1).move_to(LEFT * 7.6 + DOWN * 0.2)
            for c in (ACENTO, BIEN, TEXTO)
        ])
        copias = VGroup(*[d.copy().set_fill(opacity=0.55) for d in datos])
        lugar = [s.get_bottom() + DOWN * 0.33 for s in servidores]
        lugar_copia = [lugar[(i + 1) % 3] + DOWN * 0.36 for i in range(3)]
        modelos = VGroup(caja("clave-valor plus", DYNAMO, 3.6, 0.75, 26), caja("documental", DYNAMO, 2.8, 0.75, 26))
        modelos.arrange(RIGHT, buff=0.8).to_edge(DOWN, buff=0.7)

        with self.voiceover(
            text="DynamoDB no se instala: es un servicio administrado de Amazon. "
            "<bookmark mark='REPARTE'/>Amazon reparte los datos entre sus servidores y los replica. "
            "<bookmark mark='KV'/>La clase lo define como clave-valor plus, "
            "<bookmark mark='DOC'/>y también se lo clasifica como documental."
        ):
            self.play(Write(titulo("Servicio administrado")), Create(cielo), run_time=1.2)
            self.play(LaggedStart(*[FadeIn(s, shift=UP * 0.2) for s in servidores], lag_ratio=0.2))
            self.wait_until_bookmark("REPARTE")
            self.play(LaggedStart(*[d.animate.move_to(p) for d, p in zip(datos, lugar)], lag_ratio=0.25), run_time=1.2)
            for c, d in zip(copias, datos):
                c.move_to(d)
            self.add(copias)
            self.play(*[c.animate(path_arc=arco).move_to(p) for c, p, arco in zip(copias, lugar_copia, (0, 0, -0.4 * PI))],
                      run_time=0.9)
            self.wait_until_bookmark("KV")
            self.play(FadeIn(modelos[0], shift=UP * 0.2))
            self.wait_until_bookmark("DOC")
            self.play(FadeIn(modelos[1], shift=UP * 0.2))
        self.limpiar()

    def claves(self):
        nombres = ["Email", "Fecha", "Nombre", "Edad"]
        valores = ["juan@example.com", "2025-01-01", "Juan Pérez", "35"]
        celdas = VGroup(*[celda(v, TENUE, ancho=None if len(v) > 2 else 1.2) for v in valores])
        celdas.arrange(RIGHT, buff=0.15).move_to(UP * 0.9)
        cabezas = VGroup(*[mono(n, 22, TENUE).next_to(c, UP, buff=0.2) for n, c in zip(nombres, celdas)])
        llave = Brace(celdas, DOWN, color=TENUE)
        item = texto("ítem", 28).next_to(llave, DOWN, buff=0.15)
        rotulo_pk = texto("partition key", 26, DYNAMO).next_to(celdas[0], DOWN, buff=0.3)
        rotulo_sk = texto("sort key", 26, ACENTO).next_to(celdas[1], DOWN, buff=0.3)

        simple = VGroup(celda("Email", DYNAMO, 1.6))
        compuesta = VGroup(celda("Email", DYNAMO, 1.6), celda("Fecha", ACENTO, 1.6)).arrange(RIGHT, buff=0.1)
        VGroup(simple, compuesta).arrange(RIGHT, buff=2.0).move_to(DOWN * 1.7)
        formas = VGroup(*[
            VGroup(clave, texto(nombre, 24, TENUE).next_to(clave, DOWN, buff=0.2))
            for clave, nombre in ((simple, "simple"), (compuesta, "compuesta"))
        ])
        formas[0][1].align_to(formas[1][1], DOWN)

        with self.voiceover(
            text="Cada registro es un ítem, con atributos. "
            "<bookmark mark='PK'/>La clave de partición es obligatoria: decide dónde vive el ítem. "
            "<bookmark mark='SK'/>La de ordenamiento es opcional: ordena los ítems dentro de la partición. "
            "<bookmark mark='FORMAS'/>Una sola clave es simple; las dos, compuesta."
        ):
            self.play(Write(titulo("Ítem y clave primaria")), FadeIn(celdas), FadeIn(cabezas),
                      GrowFromCenter(llave), FadeIn(item), run_time=1.2)
            self.wait_until_bookmark("PK")
            self.play(FadeOut(llave), FadeOut(item), cabezas[0].animate.set_color(DYNAMO), FadeIn(rotulo_pk))
            pintar(celdas[0], DYNAMO)
            self.play(Indicate(celdas[0], color=DYNAMO, scale_factor=1.05))
            self.wait_until_bookmark("SK")
            pintar(celdas[1], ACENTO)
            self.play(cabezas[1].animate.set_color(ACENTO), FadeIn(rotulo_sk), Indicate(celdas[1], color=ACENTO, scale_factor=1.05))
            self.wait_until_bookmark("FORMAS")
            self.play(FadeIn(formas[0], shift=UP * 0.2))
            self.play(FadeIn(formas[1], shift=UP * 0.2))
        self.limpiar()

    def particiones(self):
        correos = ["ana@…", "juan@…", "sol@…"]
        columnas = VGroup(*[
            RoundedRectangle(corner_radius=0.15, width=3.0, height=3.5, stroke_color=DYNAMO,
                             fill_color=DYNAMO, fill_opacity=0.06)
            for _ in correos
        ]).arrange(RIGHT, buff=1.2).move_to(DOWN * 1.05)
        cabezas = VGroup(*[mono(c, 26, DYNAMO).next_to(col, UP, buff=0.2) for c, col in zip(correos, columnas)])

        llegadas = [(1, "2025-03-15"), (0, "2025-06-30"), (1, "2024-11-02"), (2, "2025-04-05"),
                    (1, "2025-08-20"), (0, "2025-02-11"), (1, "2025-01-01")]

        def hueco(columna: int, k: int):
            return columnas[columna].get_top() + DOWN * (0.45 + 0.66 * k)

        fichas = [celda(fecha, ACENTO, 2.5, 22, 0.52) for _, fecha in llegadas]
        de_juan = [f for f, (c, fecha) in zip(fichas, llegadas) if c == 1 and fecha >= "2025-01-01"]

        velo = VGroup(*[
            Rectangle(width=3.4, height=4.6, stroke_width=0, fill_color=FONDO, fill_opacity=0.75).move_to(columnas[i].get_center() + UP * 0.35)
            for i in (0, 2)
        ])
        entrada = Arrow(UP * 3.3, cabezas[1].get_top() + UP * 0.05, buff=0.1, color=BIEN, stroke_width=5)
        rotulo_query = mono("query", 30, BIEN).next_to(entrada, RIGHT, buff=0.2).shift(UP * 0.15)
        rango = Brace(Line(hueco(1, 1) + UP * 0.26, hueco(1, 3) + DOWN * 0.26).shift(RIGHT * 1.25), RIGHT, color=BIEN)

        with self.voiceover(
            text="Así, cada ítem cae en la partición de su email "
            "y queda ordenado por fecha. "
            "<bookmark mark='QUERY'/>Una query va directo a una partición y lee un rango: es barata. "
            "<bookmark mark='SCAN'/>Un scan recorre la tabla entera, como un SELECT asterisco: es caro."
        ):
            self.play(LaggedStart(*[Create(c) for c in columnas], lag_ratio=0.2), FadeIn(cabezas), run_time=0.8)
            ubicadas: list[list[tuple[str, VGroup]]] = [[], [], []]
            for f, (col, fecha) in zip(fichas, llegadas):
                propias = ubicadas[col]
                k = sum(otra < fecha for otra, _ in propias)
                propias.insert(k, (fecha, f))
                f.move_to(hueco(col, k))
                corridas = [g.animate.move_to(hueco(col, j)) for j, (_, g) in enumerate(propias) if j > k]
                self.play(FadeIn(f, shift=DOWN * 0.2), *corridas, run_time=0.45)
            self.wait_until_bookmark("QUERY")
            for f in de_juan:
                pintar(f, BIEN)
            self.play(FadeIn(velo), GrowArrow(entrada), FadeIn(rotulo_query), GrowFromCenter(rango), run_time=0.9)
            self.wait_until_bookmark("SCAN")
            for f in de_juan:
                pintar(f, ACENTO, 0.12)
            self.play(FadeOut(velo), FadeOut(entrada), FadeOut(rotulo_query), FadeOut(rango), run_time=0.5)
            barrido = Line(UP * 1.7, DOWN * 2.95, color=MAL, stroke_width=6).move_to(LEFT * 6.6 + DOWN * 0.6)
            rotulo_scan = mono("scan", 30, MAL).next_to(barrido, UP, buff=0.15)
            escaner = VGroup(barrido, rotulo_scan)
            self.play(FadeIn(escaner), run_time=0.3)
            por_x = sorted(fichas, key=lambda f: f.get_center()[0])
            self.play(
                escaner.animate.shift(RIGHT * 13.2),
                LaggedStart(*[Indicate(f, color=MAL, scale_factor=1.08) for f in por_x], lag_ratio=0.25),
                run_time=2.4, rate_func=linear,
            )
            self.play(FadeOut(escaner), run_time=0.3)
        self.limpiar()

    def indices(self):
        x_pk, x_sk, x_fila, x_candado = -0.6, 2.4, -4.2, 4.9
        encabezado = VGroup(
            texto("partition key", 26, DYNAMO).move_to([x_pk, 2.0, 0]),
            texto("sort key", 26, ACENTO).move_to([x_sk, 2.0, 0]),
        )

        def fila(nombre: str, pk: str, sk: str, y: float, cambia: int | None) -> VGroup:
            claves = VGroup(celda(pk, DYNAMO, 2.6, 26, 0.7).move_to([x_pk, y, 0]),
                            celda(sk, ACENTO, 2.6, 26, 0.7).move_to([x_sk, y, 0]))
            if cambia is not None:
                igual = claves[1 - cambia]
                igual[0].set_stroke(opacity=0.35).set_fill(opacity=0.04)
                igual[1].set_color(TENUE)
            return VGroup(texto(nombre, 30, TEXTO, BOLD).move_to([x_fila, y, 0]), claves)

        tabla_base = fila("Tabla", "Email", "Fecha", 1.0, None)
        lsi = fila("LSI", "Email", "Edad", -0.5, 1)
        gsi = fila("GSI", "Nombre", "Fecha", -2.0, 0)
        fijo = candado(False, MAL).move_to([x_candado, -0.5, 0])
        libre = candado(True, BIEN).move_to([x_candado, -2.0, 0])
        precio = sello("+$", MAL, 28).next_to(libre, RIGHT, buff=0.35)

        with self.voiceover(
            text="Para buscar por otro atributo hay índices secundarios. "
            "<bookmark mark='LSI'/>El local cambia solo la clave de ordenamiento, y se define al crear la tabla. "
            "<bookmark mark='GSI'/>El global cambia la clave de partición, se puede modificar después "
            "<bookmark mark='COSTO'/>y se paga aparte."
        ):
            self.play(Write(titulo("Índices secundarios")), FadeIn(encabezado), FadeIn(tabla_base))
            self.wait_until_bookmark("LSI")
            self.play(FadeIn(lsi[0]), TransformFromCopy(tabla_base[1], lsi[1]))
            self.play(FadeIn(fijo, scale=1.3), run_time=0.6)
            self.wait_until_bookmark("GSI")
            self.play(FadeIn(gsi[0]), TransformFromCopy(tabla_base[1], gsi[1]))
            self.play(FadeIn(libre, scale=1.3), run_time=0.6)
            self.wait_until_bookmark("COSTO")
            self.play(FadeIn(precio, scale=1.3))
        self.limpiar()

    def capacidad(self):
        nivel = ValueTracker(0.35)
        base_y, alto = -1.2, 2.6

        def barra(x: float, factor: float) -> VGroup:
            marco = Rectangle(width=0.8, height=alto, stroke_color=TENUE).move_to([x, base_y + alto / 2, 0])
            relleno = always_redraw(lambda: Rectangle(
                width=0.8, height=max(alto * nivel.get_value() * factor, 0.01), stroke_width=0,
                fill_color=DYNAMO, fill_opacity=0.7,
            ).move_to(marco.get_bottom(), aligned_edge=DOWN))
            return VGroup(marco, relleno)

        x_izq, x_der = -3.5, 3.3
        barras = VGroup(barra(x_izq - 0.7, 1.0), barra(x_izq + 0.7, 0.7))
        siglas = VGroup(*[mono(s, 24, TENUE).next_to(b[0], DOWN, buff=0.2) for s, b in zip(("RCU", "WCU"), barras)])
        modos = VGroup(caja("provisionada", DYNAMO, 2.7, 0.65, 24), caja("bajo demanda", TENUE, 2.7, 0.65, 24))
        modos.arrange(RIGHT, buff=0.3).move_to([x_izq, -2.75, 0])

        lecturas = VGroup(caja("eventual", TEXTO, 2.8, 0.75, 28), caja("fuerte", TEXTO, 2.8, 0.75, 28))
        lecturas.arrange(DOWN, buff=0.45).move_to([x_der, 0.55, 0])
        costos = VGroup(mono("×1", 30, ACENTO), mono("×2", 30, ACENTO))
        for c, l in zip(costos, lecturas):
            c.next_to(l, RIGHT, buff=0.4)
        rotulo_lectura = texto("lectura", 26, TENUE).next_to(lecturas, UP, buff=0.3)
        sello_ap = sello("AP", COLOR_AP, 40).move_to([x_der, -1.75, 0])

        with self.voiceover(
            text="La capacidad se reserva en unidades de lectura y escritura, "
            "<bookmark mark='DEMANDA'/>o va bajo demanda. "
            "<bookmark mark='EVENTUAL'/>Cada lectura es eventual, por defecto, "
            "<bookmark mark='FUERTE'/>o fuerte, al doble de costo. "
            "<bookmark mark='AP'/>La cátedra lo pone en AP, por herencia de Dynamo; "
            "<bookmark mark='MATIZ'/>pero la lectura fuerte elige consistencia."
        ):
            self.play(Write(titulo("Capacidad y consistencia")), FadeIn(barras), FadeIn(siglas), FadeIn(modos[0]))
            self.play(nivel.animate.set_value(0.8), run_time=0.8)
            self.play(nivel.animate.set_value(0.55), run_time=0.6)
            self.wait_until_bookmark("DEMANDA")
            self.play(FadeIn(modos[1], shift=UP * 0.2))
            self.wait_until_bookmark("EVENTUAL")
            self.play(FadeIn(rotulo_lectura), FadeIn(lecturas[0]), FadeIn(costos[0]))
            self.wait_until_bookmark("FUERTE")
            self.play(FadeIn(lecturas[1]), FadeIn(costos[1]))
            self.wait_until_bookmark("AP")
            self.play(FadeIn(sello_ap, scale=1.3))
            self.wait_until_bookmark("MATIZ")
            self.play(Circumscribe(lecturas[1], color=ACENTO, buff=0.08))
        self.limpiar()

    def comandos(self):
        put = codigo(PUT)
        query = codigo(QUERY)
        bloque = VGroup(put, query).arrange(DOWN, buff=0.7, aligned_edge=LEFT).move_to(DOWN * 0.45)
        for t, fuente in ((put, PUT), (query, QUERY)):
            tramo(t, fuente, "aws dynamodb").set_color(TENUE)
            for k in range(fuente.count("\\")):
                tramo(t, fuente, "\\", k).set_color(TENUE)
        tramo(put, PUT, "put-item").set_color(DYNAMO)
        tramo(query, QUERY, "query").set_color(DYNAMO)
        tramo(put, PUT, '"Email"').set_color(DYNAMO)
        tramo(put, PUT, '"Fecha"').set_color(ACENTO)
        tipos = VGroup(*[tramo(put, PUT, '"S"', k) for k in range(3)], tramo(put, PUT, '"N"'))
        condicion = tramo(query, QUERY, "Email = :e")
        valor = VGroup(tramo(query, QUERY, ":e", 1), tramo(query, QUERY, '{"S": "juan@example.com"}'))

        with self.voiceover(
            text="Con la consigna del final: "
            "<bookmark mark='PUT'/>put ítem inserta el ítem entero, "
            "<bookmark mark='TIPO'/>y cada valor lleva su tipo: ese, texto; ene, número. "
            "<bookmark mark='QRY'/>Para traer todo lo de un email, una query con una condición sobre la clave de partición, "
            "<bookmark mark='VAL'/>y el valor aparte."
        ):
            self.play(Write(titulo("put-item y query")))
            self.wait_until_bookmark("PUT")
            self.play(FadeIn(put, shift=UP * 0.2))
            self.wait_until_bookmark("TIPO")
            self.play(tipos.animate.set_color(BIEN))
            self.play(Indicate(tipos, color=BIEN, scale_factor=1.15))
            self.wait_until_bookmark("QRY")
            self.play(FadeIn(query, shift=UP * 0.2))
            self.play(condicion.animate.set_color(DYNAMO))
            self.play(Indicate(condicion, color=DYNAMO, scale_factor=1.1))
            self.wait_until_bookmark("VAL")
            self.play(valor.animate.set_color(ACENTO))
        self.wait(1.2)
        self.limpiar()

    def ficha(self):
        gana = ["Sin servidores que operar", "Escala por partition key", "Consistencia a elección"]
        resigna = ["Consultas fuera de la clave", "Joins", "Control del motor"]
        si = ["Accesos por clave a escala", "Ingesta de sensores"]
        no = ["Consultas ad hoc y scans", "Relaciones complejas"]
        cabeza = titulo("DynamoDB", DYNAMO)
        tradeoff = balance(gana, resigna).next_to(cabeza, DOWN, buff=0.6).set_x(0)
        usos = cuando(si, no).next_to(tradeoff, DOWN, buff=0.7)
        usos[0].align_to(tradeoff[0], LEFT)
        derecha = max(tradeoff[1].get_left()[0], usos[1].get_left()[0])
        for columna in (tradeoff[1], usos[1]):
            columna.shift(RIGHT * (derecha - columna.get_left()[0]))
        VGroup(tradeoff, usos).set_x(0)

        def aparecer(columna: VGroup, k: int):
            partes = [columna[k + 1]] + ([columna[0]] if k == 0 else [])
            return [FadeIn(p, shift=RIGHT * 0.15) for p in partes]

        with self.voiceover(
            text="DynamoDB gana: no hay servidores que operar, "
            "<bookmark mark='G2'/>escala repartiendo por clave de partición "
            "<bookmark mark='G3'/>y la consistencia se elige en cada lectura. "
            "<bookmark mark='R1'/>Resigna consultas fuera de la clave, "
            "<bookmark mark='R2'/>los joins "
            "<bookmark mark='R3'/>y el control del motor."
        ):
            self.play(Write(cabeza), *aparecer(tradeoff[0], 0))
            for marca, columna, k in (("G2", 0, 1), ("G3", 0, 2), ("R1", 1, 0), ("R2", 1, 1), ("R3", 1, 2)):
                self.wait_until_bookmark(marca)
                self.play(*aparecer(tradeoff[columna], k), run_time=0.6)

        with self.voiceover(
            text="Usalo para accesos por clave a gran escala, "
            "<bookmark mark='U2'/>como la ingesta de sensores de la clase. "
            "<bookmark mark='E1'/>Evitalo para consultas ad hoc y scans: para promediar ese histórico, la clase usó Athena. "
            "<bookmark mark='E2'/>Y para relaciones complejas, mejor una relacional."
        ):
            self.play(*aparecer(usos[0], 0), run_time=0.6)
            for marca, columna, k in (("U2", 0, 1), ("E1", 1, 0), ("E2", 1, 1)):
                self.wait_until_bookmark(marca)
                self.play(*aparecer(usos[columna], k), run_time=0.6)
        self.wait(2.0)
        self.limpiar()

    def cierre(self):
        motores = VGroup(*[
            texto(n, 38, c, BOLD)
            for n, c in (("MongoDB", MONGO), ("Cassandra", CASSANDRA), ("Neo4j", NEO4J), ("Redis", REDIS), ("DynamoDB", DYNAMO))
        ]).arrange(RIGHT, buff=0.55)
        for m in motores:
            # Todos los nombres empiezan con mayúscula: su base marca el renglón.
            m.shift(UP * (motores[0][0].get_bottom()[1] - m[0].get_bottom()[1]))
        motores.move_to(UP * 0.7)
        pregunta = texto("¿Qué garantías estoy dispuesto a resignar para poder crecer?", 30, ACENTO).next_to(motores, DOWN, buff=0.9)

        with self.voiceover(
            text="Cada motor responde distinto a la misma pregunta: "
            "<bookmark mark='HILO'/>¿qué garantías estoy dispuesto a resignar para poder crecer?"
        ):
            self.play(LaggedStart(*[FadeIn(m, shift=UP * 0.3) for m in motores], lag_ratio=0.2))
            self.wait_until_bookmark("HILO")
            self.play(FadeIn(pregunta, shift=UP * 0.2))
        self.wait(1.0)
        self.limpiar()
