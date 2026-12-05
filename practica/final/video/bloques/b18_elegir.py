from manim import *

from estilo import *

# Cada fila: motor, color, modelo, gana, resigna y CAP de cátedra (sigla y color; None para Neo4j, que no figura).
MOTORES = [
    ("Relacional", RELACIONAL, "tablas", ["consultas libres", "transacciones ACID"], ["escalar en horizontal"],
     ("CA", COLOR_CA)),
    ("MongoDB", MONGO, "documentos", ["esquema flexible", "objeto en una lectura"], ["joins baratos", "evitar duplicados"],
     ("CP", COLOR_CP)),
    ("Cassandra", CASSANDRA, "familias de columnas", ["escrituras masivas", "consistencia ajustable"],
     ["consultas no previstas", "joins y subconsultas"], ("AP", COLOR_AP)),
    ("Neo4j", NEO4J, "grafos", ["recorrer vínculos", "sumar relaciones"], ["repartir el grafo", "escalar en horizontal"],
     None),
    ("Redis", REDIS, "clave-valor en RAM", ["velocidad de memoria", "estructuras y TTL"],
     ["más datos que la RAM", "durabilidad estricta"], ("CP", COLOR_CP)),
    ("DynamoDB", DYNAMO, "clave-valor en la nube", ["escalar sin operar", "elegir consistencia"],
     ["consultar sin la clave", "control del motor"], ("AP", COLOR_AP)),
]

CASOS = [
    ([("XML sin relación entre sí · modificar un campo", None)],
     "documentos sueltos, acceso a un campo interno", "Documental", "MongoDB", MONGO),
    ([("user_id → score", "mono"), ("· millones de escrituras/s", None)],
     "acceso por clave, escritura masiva", "Clave-valor en memoria", "Redis", REDIS),
    ([("Sensores", "sustantivo"), ("conectados · caminos más cortos", None)],
     "la consulta es sobre los vínculos", "Grafos", "Neo4j", NEO4J),
    ([("Sensores", "sustantivo"), ("de logística · promedio semanal · AP", None)],
     "partición por sensor, ordenada por tiempo", "Columnar", "Cassandra", CASSANDRA),
]


def renglon(s: str, tam: float, color: str = TEXTO, peso: str = NORMAL, x: float = 0.0, y: float = 0.0,
            fuente: str = FUENTE) -> Text:
    """Texto con el borde izquierdo en x y el renglón en y: todos los textos de una línea comparten la base."""
    t = Text(s + "Ág", font=fuente, font_size=tam, color=color, weight=peso)
    t.move_to([x, y, 0], aligned_edge=LEFT)
    t.remove(*t.submobjects[-2:])
    return t


def tabla_motores() -> tuple[VGroup, list[VGroup]]:
    """Encabezado (con su línea) y una fila por motor, en una grilla alineada por renglones."""
    tam, interlinea, paso, hueco = 22, 0.42, 1.02, 0.55
    ancho_motor = max(max(texto(n, 26, peso=BOLD).width, texto(m, tam).width) for n, _, m, *_ in MOTORES)
    ancho_items = [
        0.4 + max(texto(i, tam).width for fila in MOTORES for i in fila[indice])
        for indice in (3, 4)
    ]
    ancho_cap = 1.15
    anchos = [ancho_motor, *ancho_items, ancho_cap]
    total = sum(anchos) + hueco * (len(anchos) - 1)
    xs = [-total / 2]
    for ancho in anchos[:-1]:
        xs.append(xs[-1] + ancho + hueco)
    centro_cap = xs[3] + ancho_cap / 2

    y_cabeza = 3.15
    cabeza = VGroup(
        renglon("Motor", 26, ACENTO, BOLD, xs[0], y_cabeza),
        renglon("Gana", 26, BIEN, BOLD, xs[1], y_cabeza),
        renglon("Resigna", 26, MAL, BOLD, xs[2], y_cabeza),
    )
    cap = texto("CAP", 26, ACENTO, BOLD)
    cabeza.add(cap.move_to([centro_cap, cabeza[0].get_center()[1], 0]))
    regla = Line([-total / 2, y_cabeza - 0.38, 0], [total / 2, y_cabeza - 0.38, 0], color=TENUE, stroke_width=2)

    filas = []
    for k, (nombre, color, modelo, gana, resigna, sigla) in enumerate(MOTORES):
        y1 = y_cabeza - 0.85 - k * paso
        y2 = y1 - interlinea
        celdas = VGroup(renglon(nombre, 26, color, BOLD, xs[0], y1), renglon(modelo, tam, TENUE, NORMAL, xs[0], y2))
        for x, marca, color_marca, items in ((xs[1], "+", BIEN, gana), (xs[2], "−", MAL, resigna)):
            for item, y in zip(items, (y1, y2)):
                celdas.add(renglon(marca, tam, color_marca, BOLD, x, y), renglon(item, tam, TEXTO, NORMAL, x + 0.4, y))
        centro = [centro_cap, (y1 + y2) / 2, 0]
        if sigla:
            celdas.add(sello(*sigla, tam=24).move_to(centro))
        else:
            celdas.add(VGroup(texto("con", tam, TENUE), texto("matices", tam, TENUE)).arrange(DOWN, buff=0.08)
                       .move_to(centro))
        if k < len(MOTORES) - 1:
            y_linea = y2 - (paso - interlinea) / 2
            celdas.add(Line([-total / 2, y_linea, 0], [total / 2, y_linea, 0], color=TENUE, stroke_width=1,
                            stroke_opacity=0.5))
        filas.append(celdas)
    return VGroup(cabeza, regla), filas


class Bloque(EscenaBD2):
    def construct(self):
        self.tarjeta("IV · Relacionar", "Cómo elegir motor")
        self.comparar()
        self.leer_enunciado()
        self.casos()
        self.poliglota()
        self.cierre()

    def comparar(self):
        cabeza, filas = tabla_motores()
        with self.voiceover(
            text="Cerramos con la consigna que más se repite en los finales: elegir motor. "
            "<bookmark mark='CAB'/>Lado a lado: qué gana cada uno, qué resigna y su CAP según la cátedra. "
            "<bookmark mark='REL'/>La relacional, de referencia: consultas libres y ACID, "
            "pero le cuesta escalar en horizontal. "
            "<bookmark mark='MON'/>MongoDB: esquema flexible y el objeto entero en una lectura; "
            "a cambio, los joins dejan de ser baratos. "
            "<bookmark mark='CAS'/>Cassandra escribe barato y ajusta la consistencia por consulta, "
            "pero solo responde bien lo que previste al diseñar. "
            "<bookmark mark='NEO'/>Neo4j recorre vínculos paso a paso, pero no puede repartir el grafo entre máquinas. "
            "<bookmark mark='RED'/>Redis responde a velocidad de memoria, y por eso sus datos están limitados por la RAM. "
            "<bookmark mark='DYN'/>Y DynamoDB escala sin servidores que operar, mientras consultes por la clave."
        ):
            self.wait_until_bookmark("CAB")
            self.play(FadeIn(cabeza, shift=DOWN * 0.2))
            for marca, fila in zip(("REL", "MON", "CAS", "NEO", "RED", "DYN"), filas):
                self.wait_until_bookmark(marca)
                self.play(FadeIn(fila, shift=RIGHT * 0.2), run_time=0.8)
        self.wait(2.5)
        self.limpiar()

    def leer_enunciado(self):
        encabezado = titulo("La pista está en el acceso")
        sustantivo = texto("sensores", 56, TEXTO, BOLD).move_to(LEFT * 3.8 + DOWN * 0.3)
        tachado = Line(sustantivo.get_left() + LEFT * 0.2, sustantivo.get_right() + RIGHT * 0.2, color=MAL,
                       stroke_width=6)
        division = Line(UP * 2.0, DOWN * 2.6, color=TENUE, stroke_width=2).move_to(LEFT * 0.9 + DOWN * 0.3)
        preguntas = VGroup(*[
            texto(p, 34) for p in ("¿Qué se consulta?", "¿Por qué clave?", "¿Cuánto se escribe?", "¿Importan los vínculos?")
        ]).arrange(DOWN, aligned_edge=LEFT, buff=0.55).next_to(division, RIGHT, buff=0.9)
        for p in preguntas:
            p[0].set_color(ACENTO)
            p[-1].set_color(ACENTO)

        with self.voiceover(
            text="¿Cómo se elige? <bookmark mark='SUS'/>La pista no es el sustantivo del enunciado. "
            "<bookmark mark='ACC'/>Es cómo se accede a los datos: <bookmark mark='Q1'/>qué se consulta, "
            "<bookmark mark='Q2'/>por qué clave, <bookmark mark='Q3'/>cuánto se escribe "
            "<bookmark mark='Q4'/>y si importan los vínculos."
        ):
            self.play(Write(encabezado))
            self.wait_until_bookmark("SUS")
            self.play(FadeIn(sustantivo, scale=1.1))
            self.play(Create(tachado), sustantivo.animate.set_opacity(0.45))
            self.wait_until_bookmark("ACC")
            self.play(Create(division))
            for marca, pregunta in zip(("Q1", "Q2", "Q3", "Q4"), preguntas):
                self.wait_until_bookmark(marca)
                self.play(FadeIn(pregunta, shift=RIGHT * 0.2), run_time=0.6)
        self.wait(0.5)
        self.limpiar()

    def casos(self):
        encabezado = titulo("Cuatro casos de finales")
        x_caso, x_respuesta = encabezado.get_left()[0], 1.9
        filas, pistas, respuestas, sustantivos = VGroup(), [], [], []
        for k, (partes, pista, familia, motor, color) in enumerate(CASOS):
            y1 = 2.05 - k * 1.38
            y2 = y1 - 0.48
            enunciado, x = VGroup(), x_caso
            for parte, tipo in partes:
                if tipo == "mono":
                    pedazo = renglon(parte, 24, ACENTO, NORMAL, x, y1, MONO)
                else:
                    pedazo = renglon(parte, 26, TEXTO, BOLD if tipo == "sustantivo" else NORMAL, x, y1)
                    if tipo == "sustantivo":
                        sustantivos.append(pedazo)
                enunciado.add(pedazo)
                x = pedazo.get_right()[0] + 0.15
            filas.add(enunciado)
            pistas.append(renglon(pista, 22, TENUE, NORMAL, x_caso, y2))
            respuestas.append(VGroup(renglon(familia, 28, color, BOLD, x_respuesta, y1),
                                     renglon(motor, 22, TENUE, NORMAL, x_respuesta, y2)))

        with self.voiceover(text="Cuatro casos de finales. Pausá y elegí motor para cada uno."):
            self.play(Write(encabezado))
            self.play(LaggedStart(*[FadeIn(f, shift=RIGHT * 0.2) for f in filas], lag_ratio=0.2))
        self.pausa_y_pensa(6)

        narraciones = [
            "Archivos sueltos, cada uno con su estructura, y un campo interno que modificar: documental, como MongoDB.",
            "Siempre se accede por el usuario, y se escribe muchísimo: clave-valor en memoria, como Redis.",
            "Acá se consultan los vínculos y los caminos: grafos, como Neo4j.",
            "Acá importa la serie de cada sensor, con AP y escala horizontal: columnar. "
            "En Cassandra, una partición por sensor, ordenada por tiempo.",
        ]
        for k, narracion in enumerate(narraciones):
            with self.voiceover(text=narracion):
                self.play(*[f.animate.set_opacity(1 if j == k else 0.35) for j, f in enumerate(filas)],
                          *[r.animate.set_opacity(0.35) for r in respuestas[:k]],
                          *[p.animate.set_opacity(0.35) for p in pistas[:k]])
                self.play(FadeIn(pistas[k], shift=UP * 0.1), FadeIn(respuestas[k], shift=LEFT * 0.2))

        with self.voiceover(
            text="Ojo con estos dos: <bookmark mark='MISMO'/>mismo sustantivo, sensores, "
            "<bookmark mark='DOS'/>y motores distintos. Decide qué se consulta."
        ):
            self.play(*[m.animate.set_opacity(0.35) for m in (*filas[:2], *pistas[:2], *respuestas[:2])],
                      *[m.animate.set_opacity(1) for m in (*filas[2:], *pistas[2:], *respuestas[2:])])
            self.wait_until_bookmark("MISMO")
            self.play(*[s.animate.set_color(ACENTO) for s in sustantivos],
                      *[Circumscribe(s, color=ACENTO, buff=0.08) for s in sustantivos])
            self.wait_until_bookmark("DOS")
            self.play(*[Circumscribe(r[0], color=r[0].get_color(), buff=0.12) for r in respuestas[2:]])
        self.wait(0.5)
        self.limpiar()

    def poliglota(self):
        encabezado = titulo("Persistencia políglota")
        app = caja("FarmaRed", ACENTO, 3.2, 0.9, 30).move_to(UP * 1.5)
        mongo = caja("MongoDB", MONGO, 3.2, 0.9, 30).move_to(LEFT * 3.6 + DOWN * 1.2)
        redis = caja("Redis", REDIS, 3.2, 0.9, 30).move_to(RIGHT * 3.6 + DOWN * 1.2)
        rol_mongo = texto("sistema de registro", 24, TENUE).next_to(mongo, DOWN, buff=0.25)
        rol_redis = texto("stock por lote", 24, TENUE).next_to(redis, DOWN, buff=0.25)
        hacia_mongo = Arrow(app.get_bottom(), mongo.get_top(), buff=0.15, color=TENUE, stroke_width=4)
        hacia_redis = Arrow(app.get_bottom(), redis.get_top(), buff=0.15, color=TENUE, stroke_width=4)
        puente = DashedLine(mongo.get_right(), redis.get_left(), buff=0.2, dash_length=0.15, color=MAL)
        corte = Cross(stroke_color=MAL, scale_factor=0.2).move_to(puente.get_center())
        rotulo = texto("transacción común", 24, MAL).next_to(corte, UP, buff=0.25)

        with self.voiceover(
            text="Un sistema real puede combinar motores. "
            "<bookmark mark='MDB'/>En el TPO, FarmaRed guarda sus registros en MongoDB "
            "<bookmark mark='RDS'/>y el stock en Redis: cada uno, para el acceso que mejor resuelve. "
            "<bookmark mark='TX'/>El precio: ninguna transacción abarca a los dos."
        ):
            self.play(Write(encabezado), FadeIn(app, shift=DOWN * 0.2))
            self.wait_until_bookmark("MDB")
            self.play(GrowArrow(hacia_mongo), FadeIn(mongo), FadeIn(rol_mongo))
            self.wait_until_bookmark("RDS")
            self.play(GrowArrow(hacia_redis), FadeIn(redis), FadeIn(rol_redis))
            self.wait_until_bookmark("TX")
            self.play(Create(puente), FadeIn(rotulo))
            self.play(Create(corte))
        self.wait(0.5)
        self.limpiar()

    def cierre(self):
        pregunta = VGroup(
            texto("¿Qué garantías estoy dispuesto", 46, TEXTO, BOLD),
            texto("a resignar para poder crecer?", 46, TEXTO, BOLD),
        ).arrange(DOWN, buff=0.25).move_to(UP * 1.3)
        pregunta[1][1:9].set_color(ACENTO)
        linea = Line(LEFT * 3, RIGHT * 3, color=ACENTO).next_to(pregunta, DOWN, buff=0.45)
        pasos = VGroup(
            caja("Acceso", ACENTO, 2.6, 0.85, 28),
            caja("Motor", ACENTO, 2.6, 0.85, 28),
            caja("Qué resignás", MAL, 2.9, 0.85, 28),
        ).arrange(RIGHT, buff=1.0).move_to(DOWN * 1.9)
        flechas = VGroup(*[
            Arrow(a.get_right(), b.get_left(), buff=0.12, color=TENUE, stroke_width=4)
            for a, b in zip(pasos[:-1], pasos[1:])
        ])

        with self.voiceover(
            text="Ese es el hilo de todo el video: "
            "<bookmark mark='PREG'/>¿qué garantías estoy dispuesto a resignar para poder crecer? "
            "<bookmark mark='FIN'/>En el final te van a pedir justificar esa elección en pocas líneas: "
            "<bookmark mark='T1'/>qué acceso pide el caso, <bookmark mark='T2'/>qué motor lo resuelve "
            "<bookmark mark='T3'/>y qué resignás. Mucha suerte."
        ):
            self.wait_until_bookmark("PREG")
            self.play(Write(pregunta), run_time=2.0)
            self.play(GrowFromCenter(linea))
            self.wait_until_bookmark("T1")
            self.play(FadeIn(pasos[0], shift=UP * 0.2))
            self.wait_until_bookmark("T2")
            self.play(GrowArrow(flechas[0]), FadeIn(pasos[1], shift=UP * 0.2))
            self.wait_until_bookmark("T3")
            self.play(GrowArrow(flechas[1]), FadeIn(pasos[2], shift=UP * 0.2))
        self.wait(2.0)
        self.limpiar(run_time=1.2)
