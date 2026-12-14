"""Capítulo 0 y 1: introducción, arquitectura políglota y motores descartados."""

from comun import *


def tarjeta(titulo, detalle, color=TEXTO, ancho=6.0, size=28):
    t = T(titulo, size, color)
    d = T(detalle, 21, TENUE)
    if d.width > ancho - 0.5:
        d.scale_to_fit_width(ancho - 0.5)
    g = VGroup(t, d).arrange(DOWN, aligned_edge=LEFT, buff=0.1)
    r = RoundedRectangle(width=ancho, height=g.height + 0.36, corner_radius=0.12, stroke_color=color,
                         stroke_width=2, fill_color=apagado(color, 0.1), fill_opacity=1)
    g.move_to(r).align_to(r, LEFT).shift(RIGHT * 0.25)
    tarj = VGroup(r, g)
    tarj.titulo = t
    return tarj


def icono_venta(color=MONGO):
    hoja = RoundedRectangle(width=1.1, height=1.4, corner_radius=0.08, stroke_color=color, stroke_width=3,
                            fill_color=apagado(color, 0.15), fill_opacity=1)
    lineas = VGroup(*(Line(LEFT * 0.35, RIGHT * (0.35 - 0.15 * (i % 2)), stroke_width=3, color=color)
                      for i in range(4))).arrange(DOWN, buff=0.18, aligned_edge=LEFT).move_to(hoja)
    return VGroup(hoja, lineas)


def icono_receta(color=VIOLETA):
    hoja = RoundedRectangle(width=1.1, height=1.4, corner_radius=0.08, stroke_color=color, stroke_width=3,
                            fill_color=apagado(color, 0.15), fill_opacity=1)
    rx = T("Rx", 40, color, weight=BOLD).move_to(hoja).shift(UP * 0.15)
    linea = Line(LEFT * 0.3, RIGHT * 0.3, stroke_width=3, color=color).next_to(rx, DOWN, buff=0.18)
    return VGroup(hoja, rx, linea)


def icono_stock(color=REDIS):
    barras = VGroup(*(Rectangle(width=w, height=0.28, stroke_width=0, fill_color=color, fill_opacity=0.85)
                      for w in (1.2, 0.8, 0.5)))
    barras.arrange(DOWN, buff=0.14, aligned_edge=LEFT)
    return barras


class Intro(Escena):
    def construct(self):
        titulo = T("FarmaRed", 100)
        sub = T("persistencia políglota, decisión por decisión", 36, TENUE).next_to(titulo, DOWN, buff=0.4)
        with self.voz("FarmaRed: una red de farmacias sobre dos bases de datos NoSQL. "
                      "Este video recorre el diseño y la implementación del TPO, pensado para preparar la defensa."):
            self.play(Write(titulo), run_time=2)
            self.play(FadeIn(sub, shift=UP * 0.2), run_time=1)
        self.play(FadeOut(VGroup(titulo, sub), shift=UP * 0.3), run_time=0.8)

        # Una venta, tres efectos.
        venta = VGroup(icono_venta(TEXTO), T("una venta", 28)).arrange(DOWN, buff=0.2).move_to(UP * 2.0)
        efectos = VGroup(
            VGroup(icono_venta(MONGO), T("se registra\nla venta", 26)),
            VGroup(icono_receta(VIOLETA), T("la receta suma\nuna dispensa", 26)),
            VGroup(icono_stock(REDIS), T("baja el stock\npor FEFO", 26)),
        )
        for e in efectos:
            e.arrange(DOWN, buff=0.25)
        efectos.arrange(RIGHT, buff=1.5, aligned_edge=UP).move_to(DOWN * 1.2)
        flechas = VGroup(*(flecha(venta.get_bottom(), e.get_top(), color=TENUE, buff=0.25) for e in efectos))
        with self.voz("Pensemos en una sola venta. Cuando un cliente compra un medicamento bajo receta, "
                      "tienen que pasar tres cosas: se registra la venta, la receta suma una dispensa, "
                      "y el stock baja en los lotes que vencen primero.") as v:
            self.play(FadeIn(venta, shift=DOWN * 0.2), run_time=1)
            self.wait(2.2)
            for f, e in zip(flechas, efectos):
                self.play(GrowArrow(f), FadeIn(e, shift=DOWN * 0.2), run_time=1.1)
                self.wait(0.6)

        marca = cruz(70).move_to(efectos[2][0])
        todo = T("todo o nada", 44, AMARILLO).to_edge(DOWN, buff=0.5)
        with self.voz("Si cualquiera de las tres falla, no puede quedar ninguna. Todo o nada."):
            self.play(FadeIn(marca, scale=1.5), run_time=0.7)
            self.play(efectos[0].animate.set_opacity(0.25), efectos[1].animate.set_opacity(0.25),
                      efectos[2].animate.set_opacity(0.25), flechas.animate.set_opacity(0.2), run_time=1.2)
            self.play(Write(todo), run_time=1)

        # Los dos motores.
        mongo = cilindro("MongoDB", MONGO, ancho=3.2, alto=2.8).move_to(LEFT * 3.6 + DOWN * 0.6)
        redis = cilindro("Redis", REDIS, ancho=3.2, alto=2.8).move_to(RIGHT * 3.6 + DOWN * 0.6)
        self.play(FadeOut(VGroup(marca, venta, flechas, todo)), efectos.animate.set_opacity(1), run_time=0.8)
        muro = DashedLine(UP * 2.6, DOWN * 3.2, dash_length=0.15, color=AMARILLO, stroke_width=3)
        aviso = T("sin transacción común", 30, AMARILLO).next_to(muro, UP, buff=0.15)
        with self.voz("Pero en nuestro diseño, la venta y la receta viven en MongoDB, y el stock vive en Redis. "
                      "Y no existe una transacción que abarque a los dos motores."):
            self.play(efectos[0].animate.scale(0.7).move_to(mongo.get_top() + UP * 1.35 + LEFT * 0.95),
                      efectos[1].animate.scale(0.7).move_to(mongo.get_top() + UP * 1.35 + RIGHT * 0.95),
                      efectos[2].animate.scale(0.7).move_to(redis.get_top() + UP * 1.35), run_time=1.4)
            self.play(FadeIn(mongo, shift=UP * 0.3), FadeIn(redis, shift=UP * 0.3), run_time=1)
            self.wait(1.2)
            self.play(Create(muro), FadeIn(aviso), run_time=1.2)

        pregunta = T("¿Cómo se logra el todo o nada?", 46, AMARILLO)
        with self.voz("¿Cómo se consigue entonces el todo o nada? Es la pregunta central del trabajo, "
                      "y la vamos a responder paso a paso."):
            self.play(FadeOut(VGroup(mongo, redis, efectos, muro, aviso)), run_time=0.8)
            self.play(Write(pregunta), run_time=1.5)
        self.play(pregunta.animate.scale(0.6).to_edge(UP, buff=0.5), run_time=0.8)

        capitulos = [
            "Arquitectura políglota", "Modelo de datos", "Entorno y carga", "Consultas 1 a 12",
            "ABM de clientes (consulta 13)", "Venta y stock (consultas 14 y 15)", "Concurrencia y pruebas",
            "Limitaciones, cierre y repaso",
        ]
        indice = VGroup(*(VGroup(T(f"{i}", 30, AMARILLO), T(c, 30)).arrange(RIGHT, buff=0.35)
                          for i, c in enumerate(capitulos, 1)))
        indice.arrange(DOWN, aligned_edge=LEFT, buff=0.22).move_to(DOWN * 0.4)
        with self.voz("Primero vamos a ver qué guarda cada motor y por qué. Después, el modelo de datos, el entorno "
                      "y la carga, y las consultas. Y finalmente, la venta con descuento de stock, "
                      "la concurrencia y las pruebas."):
            self.play(LaggedStart(*(FadeIn(f, shift=RIGHT * 0.3) for f in indice), lag_ratio=0.25), run_time=3)
        with self.voz("En cada decisión vamos a mirar también la alternativa que descartamos, y por qué. "
                      "Es lo que más se pregunta en una defensa."):
            self.play(indice[5].animate.set_color(AMARILLO), run_time=0.8)
        self.limpiar()


class Arquitectura(Escena):
    def construct(self):
        enc = self.titulo_capitulo(1, "Arquitectura políglota", "qué guarda cada motor y por qué")

        datos = [
            ("Ventas y detalle", "ítems variables · muchas inserciones"),
            ("Reportes", "totales · rankings · conteos por período"),
            ("Clientes, recetas, farmacéuticos", "ABM con baja lógica · historial"),
            ("Catálogo y proveedores", "pocos cambios · muchas lecturas"),
            ("Stock por lote", "concurrente · nunca negativo · FEFO"),
        ]
        tarjetas = VGroup(*(tarjeta(t, d) for t, d in datos)).arrange(DOWN, buff=0.2, aligned_edge=LEFT)
        tarjetas.to_edge(LEFT, buff=0.5).shift(DOWN * 0.35)
        mongo = cilindro("MongoDB", MONGO, ancho=2.7, alto=2.0, sub="documentos").move_to(RIGHT * 1.95 + UP * 1.0)
        redis = cilindro("Redis", REDIS, ancho=2.7, alto=2.0, sub="clave-valor en memoria").move_to(
            RIGHT * 5.1 + UP * 1.0)
        with self.voz("La consigna pide al menos dos motores NoSQL de paradigmas distintos, y justificar la "
                      "elección por dato. El punto de partida es cómo describe la consigna cada dato."):
            self.play(LaggedStart(*(FadeIn(t, shift=RIGHT * 0.3) for t in tarjetas), lag_ratio=0.2), run_time=2.5)
            self.play(FadeIn(mongo), FadeIn(redis), run_time=1)

        razon_pos = RIGHT * 3.55 + DOWN * 2.0
        razon = VMobject()

        def nueva_razon(texto, color):
            r = T(texto, 24, TEXTO, line_spacing=0.9)
            if r.width > 5.6:
                r.scale_to_fit_width(5.6)
            return VGroup(caja(r, color, buff=0.22, relleno=0.06), r).move_to(razon_pos)

        def asignar(i, destino, texto, color, frase, cita_txt=None):
            nonlocal razon
            r = nueva_razon(texto, color)
            c = cita(cita_txt) if cita_txt else VMobject()
            with self.voz(frase) as v:
                self.play(tarjetas[i][0].animate.set_stroke(color, 4), run_time=0.5)
                self.play(FadeOut(razon), FadeIn(r), FadeIn(c), run_time=0.9)
                razon = r
                self.wait(max(0.3, v.resto() - 1.6))
                self.play(tarjetas[i].animate.set_opacity(0.35), run_time=0.4)
                self.play(Indicate(destino, color=color, scale_factor=1.05), run_time=0.8)
            self.remove(c)

        asignar(0, mongo, "una venta y sus ítems se leen y escriben juntos:\nun documento, escrito en una operación atómica",
                MONGO, "Una venta y sus ítems siempre se leen y se escriben juntos. Eso es un documento, y así la venta "
                "entera se escribe en una sola operación atómica: MongoDB.", "Clase 13, p. 5")
        asignar(1, mongo, "pipeline de agregación,\ny la consulta 11 pide una vista", MONGO,
                "Los reportes son el pipeline de agregación de MongoDB, y la consulta 11 pide una vista, "
                "que MongoDB ofrece.", "Clase 14, pp. 31–34 · Clase 12, pp. 50–52")
        asignar(2, mongo, "entidades con vida propia, unidas con $lookup;\nventa y receta, en una transacción",
                MONGO, "Clientes, recetas y farmacéuticos son entidades con vida propia, relacionadas por referencias "
                "que se combinan con $lookup. Y la venta y la receta se actualizan juntas en una transacción.",
                "Clase 13, pp. 16–23")
        asignar(3, mongo, "datos de referencia que se cruzan con ventas y lotes:\notro motor solo agregaría cruces",
                MONGO, "El catálogo casi no cambia y se cruza con ventas y lotes en muchas consultas. "
                "Ponerlo en otro motor solo agregaría cruces en la aplicación.")
        asignar(4, redis, "un script Lua es atómico;\nun sorted set ordena los lotes por vencimiento", REDIS,
                "El stock es distinto: muchas escrituras concurrentes, nunca negativo, y prioridad por vencimiento. "
                "Redis lo resuelve en forma nativa. Ejecuta cada script Lua de forma atómica, y un sorted set "
                "mantiene los lotes ordenados por vencimiento.", "Clase 17, p. 31 · Clase 18, pp. 14–15")
        self.play(FadeOut(tarjetas), FadeOut(razon), run_time=0.8)

        # La regla de la clase.
        diapositiva = VGroup(
            T("Clave-valor: ¿en qué casos no usarlas?", 32, AMARILLO),
            T("· Relaciones entre datos", 28),
            T("· Transacciones multi operación", 28),
            T("· Consulta por los valores almacenados", 28),
            T("· Operaciones que abarcan diferentes conjuntos de datos", 28),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.2)
        marco = caja(diapositiva, TENUE, buff=0.35, relleno=0.04)
        bloque = VGroup(marco, diapositiva).move_to(DOWN * 1.75)
        c = cita("Clase 17, p. 7")
        with self.voz("Hay una regla de la clase que guía todo el diseño: las bases clave-valor no convienen para "
                      "transacciones de varias operaciones, ni para operaciones que abarcan distintos conjuntos "
                      "de datos.") as v:
            self.play(mongo.animate.move_to(LEFT * 5.0 + UP * 1.1).scale(0.8),
                      redis.animate.move_to(RIGHT * 5.0 + UP * 1.1).scale(0.8), run_time=1)
            self.play(FadeIn(bloque), FadeIn(c), run_time=1)
            self.wait(1.5)
            self.play(diapositiva[2].animate.set_color(REDIS), diapositiva[4].animate.set_color(REDIS), run_time=1)

        acotado = VGroup(
            T("un único conjunto de datos: el stock", 26, REDIS),
            T("una única operación de varios pasos,", 26),
            T("dentro de un script atómico", 26),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.15).next_to(redis, DOWN, buff=0.5).to_edge(RIGHT, buff=0.5)
        trans = VGroup(T("venta + receta:", 26, MONGO), T("transacción de MongoDB", 26, MONGO)).arrange(
            DOWN, aligned_edge=LEFT, buff=0.15).next_to(mongo, DOWN, buff=0.5).to_edge(LEFT, buff=0.5)
        with self.voz("Por eso Redis queda acotado a un único conjunto de datos: el stock. La única operación de "
                      "varios pasos que le pedimos, descontar los lotes de una venta, corre dentro de un script "
                      "atómico. Y la transacción entre entidades, la venta y la receta, la hace MongoDB."):
            self.play(FadeOut(bloque), FadeOut(c), run_time=0.6)
            self.play(FadeIn(acotado[0], shift=UP * 0.2), run_time=0.8)
            self.wait(1.2)
            self.play(FadeIn(acotado[1:], shift=UP * 0.2), run_time=0.8)
            self.wait(2.2)
            self.play(FadeIn(trans, shift=UP * 0.2), run_time=0.8)

        tercero = cilindro("¿un tercero?", TENUE, ancho=2.4, alto=1.6, size=26).move_to(UP * 1.1)
        with self.voz("¿Y por qué no un tercer motor? Cada motor que se suma agrega integración y operación. "
                      "Sin un dato que lo necesite, no lo agregamos."):
            self.play(FadeIn(tercero), run_time=0.8)
            self.wait(2.5)
            self.play(FadeIn(cruz(80).move_to(tercero)), tercero.animate.set_opacity(0.2), run_time=0.8)
        self.limpiar(enc)

        # Qué consultas usan cada motor.
        insignias = VGroup()
        for n in range(1, 16):
            ambos = n in (8, 14, 15)
            r = RoundedRectangle(width=1.35, height=0.9, corner_radius=0.12, stroke_width=0,
                                 fill_color=apagado(MONGO, 0.35), fill_opacity=1)
            if ambos:
                mitad = Rectangle(width=0.675, height=0.9, stroke_width=0, fill_color=apagado(REDIS, 0.45),
                                  fill_opacity=1).align_to(r, RIGHT)
                r = VGroup(r, mitad)
            insignias.add(VGroup(r, M(f"q{n:02d}", 30)))
        insignias.arrange_in_grid(rows=3, cols=5, buff=0.3).move_to(DOWN * 0.2)
        leyenda = VGroup(
            VGroup(Square(0.3, stroke_width=0, fill_color=apagado(MONGO, 0.35), fill_opacity=1), T("solo MongoDB", 24)),
            VGroup(Square(0.3, stroke_width=0, fill_color=apagado(REDIS, 0.45), fill_opacity=1),
                   T("MongoDB + Redis", 24)),
        )
        for l in leyenda:
            l.arrange(RIGHT, buff=0.2)
        leyenda.arrange(RIGHT, buff=0.8).next_to(insignias, DOWN, buff=0.5)
        with self.voz("Así queda el reparto: las consultas 8, 14 y 15 usan los dos motores; las otras doce, "
                      "solo MongoDB."):
            self.play(LaggedStart(*(FadeIn(i, scale=0.8) for i in insignias), lag_ratio=0.06), run_time=2)
            self.play(FadeIn(leyenda), *(Indicate(insignias[n - 1], color=REDIS) for n in (8, 14, 15)), run_time=1.5)
        self.limpiar(enc)


class Descartados(Escena):
    def construct(self):
        enc = self.encabezado("1 · Arquitectura políglota", animar=False)
        self.add(enc)
        titulo = T("Lo que descartamos", 44, AMARILLO).next_to(enc, DOWN, buff=0.35).to_edge(LEFT, buff=0.6)

        def ficha(nombre, color, pros, contras, frases, cita_txt):
            cil = cilindro(nombre, color, ancho=2.6, alto=1.9, size=30).move_to(LEFT * 4.6 + DOWN * 0.4)
            filas_p = VGroup(*(VGroup(tilde(28), T(p, 26)).arrange(RIGHT, buff=0.25) for p in pros))
            filas_c = VGroup(*(VGroup(cruz(28), T(c, 26)).arrange(RIGHT, buff=0.25) for c in contras))
            lista = VGroup(*filas_p, *filas_c).arrange(DOWN, aligned_edge=LEFT, buff=0.28)
            lista.next_to(cil, RIGHT, buff=0.9)
            if lista.width > 8.2:
                lista.scale_to_fit_width(8.2)
            c = cita(cita_txt)
            self.play(FadeIn(cil, shift=RIGHT * 0.3), FadeIn(c), run_time=0.8)
            filas = list(filas_p) + list(filas_c)
            for frase, grupo in frases:
                with self.voz(frase) as v:
                    for k in grupo:
                        self.play(FadeIn(filas[k], shift=RIGHT * 0.2), run_time=0.6)
            self.play(FadeOut(VGroup(cil, lista, c)), run_time=0.6)

        with self.voz("Ahora, las alternativas que descartamos."):
            self.play(FadeIn(titulo), run_time=0.8)

        ficha("Cassandra", AZUL, ["escala en inserciones, como las ventas"],
              ["sin joins ni subconsultas", "agregaciones del lado del cliente", "no conviene con transacciones ACID"],
              [("Cassandra escala muy bien en inserciones, que es justo lo que tienen las ventas.", [0]),
               ("Pero no tiene joins ni subconsultas, las agregaciones se hacen del lado del cliente, y no conviene "
                "cuando se necesitan transacciones ACID.", [1, 2, 3]),
               ("Las consultas 3, 10 y 14 cruzan entidades, y la 14 actualiza venta y receta juntas.", [])],
              "Clase 15, pp. 6, 13")
        ficha("DynamoDB", NARANJA, [],
              ["consistencia por ítem, sin atomicidad entre ítems", "servicio pago de la nube",
               "el modelo se ajusta a su particionamiento"],
              [("DynamoDB tiene consistencia por ítem, sin operaciones atómicas entre ítems. Además es un servicio "
                "pago de la nube, y el modelo tiene que ajustarse a su particionamiento.", [0, 1, 2])],
              "Clase 20, pp. 6, 32–33")
        ficha("Neo4j", AZUL, ["ACID: venta, receta y stock en una transacción", "el historial es un recorrido del grafo"],
              ["replica el grafo completo, no lo particiona", "MongoDB quedaría solo con el catálogo",
               "no tiene vistas (consulta 11)", "productos cruzados entre motores"],
              [("Neo4j fue la alternativa más fuerte. Es transaccional y ACID: la venta, la receta y el stock "
                "entrarían en una sola transacción, sin compensación.", [0]),
               ("Y el historial del cliente sería un recorrido natural del grafo.", [1]),
               ("Pero las ventas, que son el dato de más volumen, quedarían en un motor que replica el grafo completo "
                "y no lo particiona.", [2]),
               ("MongoDB quedaría solo con el catálogo, un rol difícil de justificar. La consulta 11 pide una vista, "
                "que Neo4j no tiene. Y los productos se cruzarían entre motores en casi todas las consultas.",
                [3, 4, 5])],
              "Clase 16, pp. 15–16, 39–40")
        ficha("Stock en\nMongoDB", MONGO, ["toda la venta en una sola transacción"],
              ["Redis sin un rol que justifique el segundo motor", "justo en el dato concurrente y con FEFO"],
              [("Y la alternativa más tentadora: poner también el stock en MongoDB. Toda la venta cabría en una sola "
                "transacción.", [0]),
               ("Pero Redis se quedaría sin un rol que justifique el segundo motor, justo en el dato con escrituras "
                "concurrentes y orden por vencimiento, que Redis resuelve en forma nativa.", [1, 2])],
              "informe, sección 7.2")

        mongo = cilindro("MongoDB", MONGO, ancho=3.2, alto=2.4, sub="sistema de registro").move_to(LEFT * 2.6 + DOWN * 0.5)
        redis = cilindro("Redis", REDIS, ancho=3.2, alto=2.4, sub="stock por lote").move_to(RIGHT * 2.6 + DOWN * 0.5)
        with self.voz("En resumen: dos motores con roles que no se pisan. MongoDB como sistema de registro, "
                      "y Redis para el stock."):
            self.play(FadeOut(titulo), FadeIn(mongo, shift=UP * 0.3), FadeIn(redis, shift=UP * 0.3), run_time=1.2)
        self.limpiar()
