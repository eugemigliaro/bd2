"""Capítulos 7 y 8: concurrencia, pruebas, limitaciones, conclusiones y repaso."""

from comun import *


def etiqueta(texto, color=TEXTO, size=22):
    t = M(texto, size, TEXTO)
    r = RoundedRectangle(width=t.width + 0.35, height=0.5, corner_radius=0.1, stroke_color=color, stroke_width=2,
                         fill_color=apagado(color, 0.15), fill_opacity=1)
    return VGroup(r, t.move_to(r))


def carril(nombre, y, x0=-5.4, x1=6.0):
    t = M(nombre, 24, AZUL).move_to([x0 - 0.8, y, 0])
    l = Line([x0, y, 0], [x1, y, 0], color=MUY_TENUE, stroke_width=2)
    return VGroup(t, l)


class Concurrencia(Escena):
    def construct(self):
        enc = self.titulo_capitulo(7, "Concurrencia y pruebas", "muchas ventas al mismo tiempo")
        recursos = VGroup(*(etiqueta(t, c, 30) for t, c in [("stock", REDIS), ("receta", VIOLETA), ("ids", AZUL)]))
        recursos.arrange(RIGHT, buff=1.2).move_to(UP * 0.3)
        with self.voz("¿Qué pasa con muchas ventas al mismo tiempo? Hay tres recursos en disputa: el stock, la receta y "
                      "los ids."):
            self.play(LaggedStart(*(FadeIn(r, scale=0.9) for r in recursos), lag_ratio=0.4), run_time=2)
        self.play(FadeOut(recursos), run_time=0.5)

        # Stock: 25 ventas de 10 unidades sobre 150 vigentes.
        sub = T("Stock · 25 ventas simultáneas de 10 unidades de PRD001 en S001", 30, AMARILLO)
        sub.next_to(enc, DOWN, buff=0.3).to_edge(LEFT, buff=0.6)
        fichas = VGroup(*(VGroup(Circle(0.2, color=TEXTO, stroke_width=2, fill_color=apagado(TEXTO, 0.15),
                                        fill_opacity=1), M("10", 16)) for _ in range(25)))
        for f in fichas:
            f[1].move_to(f[0])
        fichas.arrange_in_grid(rows=5, cols=5, buff=0.18).move_to(LEFT * 5.0 + DOWN * 0.4)
        script = RoundedRectangle(width=2.6, height=1.3, corner_radius=0.15, stroke_color=REDIS, stroke_width=3,
                                  fill_color=apagado(REDIS, 0.2), fill_opacity=1).move_to(LEFT * 1.3 + DOWN * 0.4)
        t_script = VGroup(M("script", 26), T("de a uno", 22, TENUE)).arrange(DOWN, buff=0.08).move_to(script)
        barra_fondo = Rectangle(width=4.5, height=0.5, stroke_color=TENUE, stroke_width=2).move_to(RIGHT * 3.6 + UP * 1.0)
        barra_fondo.align_to(barra_fondo, LEFT)
        escala = 4.5 / 150
        barra = Rectangle(width=4.5, height=0.5, stroke_width=0, fill_color=REDIS, fill_opacity=0.85)
        barra.move_to(barra_fondo.get_left(), aligned_edge=LEFT)
        et_barra = T("stock vigente: L020 (30) + L001 (120)", 22, TENUE).next_to(barra_fondo, UP, buff=0.15)
        num = M("150", 28, TEXTO).next_to(barra_fondo, RIGHT, buff=0.2)
        vencido = T("L019 vencido: 25, intacto", 22, TENUE).next_to(barra_fondo, DOWN, buff=0.2).align_to(barra_fondo, LEFT)
        ok_zona = RIGHT * 2.4 + DOWN * 1.4
        mal_zona = RIGHT * 2.4 + DOWN * 2.6
        et_ok = T("registradas", 22, VERDE).move_to(ok_zona + LEFT * 1.6)
        et_mal = T("rechazadas", 22, ROJO).move_to(mal_zona + LEFT * 1.6)
        with self.voz("Stock: los scripts se ejecutan de a uno, así que cada venta ve el stock que dejó la anterior. En "
                      "las pruebas, 25 ventas simultáneas de 10 unidades sobre 150 vigentes."):
            self.play(FadeIn(sub), run_time=0.6)
            self.play(LaggedStart(*(FadeIn(f, scale=0.8) for f in fichas), lag_ratio=0.03),
                      FadeIn(script), FadeIn(t_script), run_time=1.5)
            self.play(FadeIn(barra_fondo), FadeIn(barra), FadeIn(et_barra), FadeIn(num), FadeIn(vencido),
                      FadeIn(et_ok), FadeIn(et_mal), run_time=1)
        restante = 150
        n_ok = n_mal = 0
        with self.voz("Resultado: 15 registradas y 10 rechazadas. Los lotes vigentes quedan exactamente en cero, el "
                      "vencido intacto, y ningún id repetido.") as v:
            for i, f in enumerate(fichas):
                if restante >= 10:
                    restante -= 10
                    destino = ok_zona + RIGHT * (n_ok * 0.42 - 0.3)
                    n_ok += 1
                    color = VERDE
                else:
                    destino = mal_zona + RIGHT * (n_mal * 0.42 - 0.3)
                    n_mal += 1
                    color = ROJO
                nueva = Rectangle(width=max(restante * escala, 0.001), height=0.5, stroke_width=0, fill_color=REDIS,
                                  fill_opacity=0.85).move_to(barra_fondo.get_left(), aligned_edge=LEFT)
                rt = 0.32 if i < 24 else 0.5
                self.play(f.animate.move_to(script.get_center()), run_time=rt * 0.5)
                self.play(f.animate.move_to(destino).set_color(color), Transform(barra, nueva),
                          Transform(num, M(str(restante), 28, AMARILLO if restante == 0 else TEXTO).move_to(num)),
                          run_time=rt * 0.5)
        self.limpiar(enc)

        # Receta: la última dispensa.
        sub = T("Receta · dos ventas quieren la última dispensa de RC002", 30, AMARILLO)
        sub.next_to(enc, DOWN, buff=0.3).to_edge(LEFT, buff=0.6)
        cod = codigo('''db.recetas.find_one_and_update(
    {"_id": "RC002", "estado": "Vigente", "dispensas_realizadas": 2},   # lo leído
    {"$set": {"dispensas_realizadas": 3, "estado": "Completada", ...}},
    session=sesion)''', size=22).next_to(sub, DOWN, buff=0.35)
        cod.set_x(0)
        with self.voz("Receta: dos ventas pueden querer usar la última dispensa. El update de la receta filtra por estado "
                      "vigente y por la cantidad de dispensas que se leyó."):
            self.play(FadeIn(sub), run_time=0.6)
            self.play(FadeIn(cod, shift=UP * 0.2), run_time=1)
            self.play(Create(marco_lineas(cod, 1)), run_time=0.8)
        c1, c2 = carril("venta 1", -0.9), carril("venta 2", -2.2)
        e = [
            etiqueta("… actualiza RC002", TEXTO, 22).move_to([-3.2, -0.9, 0]),
            etiqueta("… actualiza RC002", TEXTO, 22).move_to([-2.4, -2.2, 0]),
            etiqueta("WriteConflict → reintento", NARANJA, 22).move_to([1.7, -2.2, 0]),
            etiqueta("commit", VERDE, 22).move_to([0.2, -0.9, 0]),
            etiqueta("revalida: «no está vigente»", ROJO, 22).move_to([4.5, -3.0, 0]),
        ]
        with self.voz("Si dos transacciones escriben la misma receta, MongoDB aborta una por conflicto de escritura. La "
                      "14 la reintenta desde cero, y al volver a validar, la receta ya está completada."):
            self.play(FadeIn(c1), FadeIn(c2), run_time=0.6)
            self.play(FadeIn(e[0], scale=0.9), run_time=0.7)
            self.play(FadeIn(e[1], scale=0.9), run_time=0.7)
            self.play(FadeIn(e[2], scale=0.9), run_time=0.7)
            self.play(FadeIn(e[3], scale=0.9), run_time=0.7)
            self.wait(0.8)
            self.play(FadeIn(e[4], scale=0.9), run_time=0.7)
        prueba = T("8 ventas simultáneas sobre la última dispensa → 1 registrada, 7 rechazadas", 24, VERDE)
        prueba.to_edge(DOWN, buff=0.15)
        with self.voz("Ocho ventas simultáneas sobre la última dispensa: una registrada y siete rechazadas."):
            self.play(FadeIn(prueba), run_time=0.8)
        self.limpiar(enc)

        # Ids.
        sub = T("Ids · de dónde sale V030", 30, AMARILLO).next_to(enc, DOWN, buff=0.3).to_edge(LEFT, buff=0.6)
        cont = codigo('''db.contadores.find_one_and_update(
    {"_id": "ventas"}, {"$inc": {"ultimo": 1}})      # fuera de la transacción''', size=24)
        cont.next_to(sub, DOWN, buff=0.4).set_x(0)
        doc_antes = M('{ _id: "ventas", ultimo: 29 }', 28, MONGO)
        doc_desp = M('{ _id: "ventas", ultimo: 30 }', 28, MONGO)
        doc_antes.next_to(cont, DOWN, buff=0.5)
        doc_desp.move_to(doc_antes)
        with self.voz("Ids: los números de venta y de ítem salen de una colección de contadores, con un $inc atómico, "
                      "fuera de la transacción."):
            self.play(FadeIn(sub), FadeIn(cont), run_time=1)
            self.play(FadeIn(doc_antes), run_time=0.6)
            self.play(Transform(doc_antes, doc_desp), run_time=0.8)
        self.play(FadeOut(VGroup(cont, doc_antes)), run_time=0.5)
        c1, c2 = carril("venta 1", 0.6), carril("venta 2", -0.8)
        ev = [etiqueta("máximo = V029", TEXTO, 22).move_to([-2.8, 0.6, 0]),
              etiqueta("máximo = V029", TEXTO, 22).move_to([-2.0, -0.8, 0]),
              etiqueta("inserta V030", VERDE, 22).move_to([1.4, 0.6, 0]),
              etiqueta("inserta V030: choque", ROJO, 22).move_to([2.6, -0.8, 0])]
        alt = T("alternativa descartada: máximo + 1 dentro de la transacción", 26, NARANJA).move_to(UP * 1.7)
        with self.voz("Si calculáramos el máximo más uno dentro de la transacción, dos ventas simultáneas leerían el "
                      "mismo máximo y elegirían el mismo id."):
            self.play(FadeIn(alt), FadeIn(c1), FadeIn(c2), run_time=0.8)
            for x in ev:
                self.play(FadeIn(x, scale=0.9), run_time=0.6)
        nota = VGroup(T("con $inc fuera: cada venta recibe un número distinto, sin conflictos", 26, VERDE),
                      T("una venta rechazada deja su número sin usar, como una secuencia relacional", 26, TENUE))
        nota.arrange(DOWN, buff=0.2).to_edge(DOWN, buff=0.5)
        with self.voz("Con el $inc afuera, cada venta recibe un número distinto. Y como en una secuencia de una base "
                      "relacional, una venta rechazada deja su número sin usar. Es un costo aceptable."):
            self.play(FadeIn(nota[0]), run_time=0.8)
            self.wait(1.5)
            self.play(FadeIn(nota[1]), run_time=0.8)
        self.limpiar()


class Pruebas(Escena):
    def construct(self):
        enc = self.encabezado("7 · Concurrencia y pruebas", animar=False)
        self.add(enc)
        cmd = M("python -m farmared.pruebas", 32, AMARILLO).next_to(enc, DOWN, buff=0.4).set_x(0)
        pasos = VGroup(*(etiqueta(t, c, 24) for t, c in [("carga limpia", TEXTO), ("estado antes", AZUL),
                                                          ("escenario", AMARILLO), ("estado después", AZUL)]))
        pasos.arrange(RIGHT, buff=0.6).move_to(UP * 1.2)
        ars = VGroup(*(Arrow(a.get_right(), b.get_left(), buff=0.05, color=TENUE, stroke_width=3,
                             max_tip_length_to_length_ratio=0.3) for a, b in zip(pasos[:-1], pasos[1:])))
        comp = T("compara clientes, recetas, ventas, todos los lotes, lotes:unidades, ventas:descontadas y descuento:*",
                 22, TENUE).next_to(pasos, DOWN, buff=0.4)
        with self.voz("Todo esto está probado. python -m farmared.pruebas corre ocho escenarios, cada uno sobre una carga "
                      "limpia, y compara el estado completo de las dos bases antes y después."):
            self.play(FadeIn(cmd), run_time=0.8)
            self.play(LaggedStart(*(FadeIn(x) for x in [pasos[0], ars[0], pasos[1], ars[1], pasos[2], ars[2],
                                                        pasos[3]]), lag_ratio=0.3), run_time=2.5)
            self.play(FadeIn(comp), run_time=0.8)
        cod = codigo('''def falla_la_confirmacion():
    antes = estado()
    def confirmar(sesion):
        raise OperationFailure("falla simulada al confirmar")
    with mock.patch.object(ClientSession, "commit_transaction", confirmar):
        error = intentar(q14.ejecutar, "C011", "F001", [("PRD003", 20), ("PRD001", 35)], ...)
    assert estado() == antes''', size=21).move_to(DOWN * 1.6)
        with self.voz("Las fallas de infraestructura no se pueden provocar desde la terminal, así que se simulan "
                      "reemplazando una función por un momento, con mock: la confirmación de la transacción, o la "
                      "consulta 15 dentro de la 14."):
            self.play(FadeIn(cod, shift=UP * 0.2), run_time=1)
            self.wait(1.5)
            self.play(Create(marco_lineas(cod, 4)), run_time=0.8)
            self.wait(1)
            self.play(Create(marco_lineas(cod, 6, 6, VERDE)), run_time=0.8)
        self.limpiar(enc)

        filas = [["stock insuficiente en uno de dos ítems", "sin cambios en ninguna base"],
                 ["falla la confirmación después del descuento", "sin venta, receta igual, stock repuesto"],
                 ["commit aplicado, respuesta perdida", "venta registrada, no se compensa"],
                 ["error entre el script y la confirmación", "abortada, stock repuesto"],
                 ["8 ventas sobre la última dispensa", "1 registrada, 7 rechazadas"],
                 ["25 ventas de 10 sobre 150 vigentes", "15 registradas, 10 rechazadas"],
                 ["8 altas simultáneas (q13)", "mismo DNI: 1 alta · distintos: 8"],
                 ["q15 sobre una venta ya descontada", "rechazada, sin cambios"]]
        t = tabla(["escenario", "resultado", ""], [[a, b, tilde(26)] for a, b in filas], [6.4, 5.8, 0.8], size=23,
                  alto=0.62)
        t.move_to(DOWN * 0.2)
        with self.voz("Los ocho escenarios: stock insuficiente en uno de dos ítems; falla la confirmación; la "
                      "confirmación se aplica pero se pierde la respuesta; y un error entre el script y la confirmación."):
            self.play(FadeIn(t.enc), Create(t.lineas), run_time=0.6)
            self.play(LaggedStart(*(FadeIn(f[:2]) for f in t.filas[:4]), lag_ratio=0.6), run_time=5)
        with self.voz("Ventas simultáneas sobre la última dispensa y sobre el mismo stock; altas simultáneas; y la "
                      "consulta 15 sobre una venta ya descontada."):
            self.play(LaggedStart(*(FadeIn(f[:2]) for f in t.filas[4:]), lag_ratio=0.6), run_time=4.5)
        with self.voz("Los ocho pasan, en varias corridas seguidas."):
            self.play(LaggedStart(*(FadeIn(f[2], scale=1.5) for f in t.filas), lag_ratio=0.15), run_time=1.5)
        self.limpiar()


class Limitaciones(Escena):
    def construct(self):
        enc = self.titulo_capitulo(8, "Limitaciones y cierre")
        with self.voz("Las limitaciones que reconocemos. Conviene decirlas antes de que las pregunten."):
            self.wait(0.3)

        sub = T("Caída del proceso entre el script y el commit", 30, AMARILLO).next_to(enc, DOWN, buff=0.3)
        sub.to_edge(LEFT, buff=0.6)
        linea = VGroup(etiqueta("script descontó", REDIS, 24), etiqueta("el proceso muere", ROJO, 24),
                       etiqueta("MongoDB descarta la transacción", MONGO, 24)).arrange(RIGHT, buff=0.6).move_to(UP * 1.2)
        ars = VGroup(*(Arrow(a.get_right(), b.get_left(), buff=0.05, color=TENUE, stroke_width=3,
                             max_tip_length_to_length_ratio=0.3) for a, b in zip(linea[:-1], linea[1:])))
        resultado = T("stock descontado, sin venta", 28, ROJO).next_to(linea, DOWN, buff=0.5)
        dif = VGroup(M("ventas:descontadas", 26, REDIS), T("−", 34), M("ventas en MongoDB", 26, MONGO), T("=", 34),
                     T("huérfanas → stock.reponer(id)", 26, AMARILLO)).arrange(RIGHT, buff=0.3)
        dif.next_to(resultado, DOWN, buff=0.7)
        manual = T("se detecta y se arregla, pero la reconciliación no está automatizada", 24, TENUE)
        manual.next_to(dif, DOWN, buff=0.4)
        with self.voz("Si el proceso muere justo entre el script y la confirmación, MongoDB descarta la transacción, "
                      "pero el stock queda descontado sin venta."):
            self.play(FadeIn(sub), run_time=0.6)
            self.play(LaggedStart(*(FadeIn(x) for x in [linea[0], ars[0], linea[1], ars[1], linea[2]]),
                                  lag_ratio=0.3), run_time=2.5)
            self.play(FadeIn(resultado), run_time=0.8)
        with self.voz("Se detecta comparando ventas:descontadas con las ventas de MongoDB, y se arregla con reponer. "
                      "Pero esa reconciliación no está automatizada."):
            self.play(FadeIn(dif, shift=UP * 0.2), run_time=1.2)
            self.wait(2)
            self.play(FadeIn(manual), run_time=0.8)
        self.limpiar(enc)

        otras = VGroup(
            VGroup(T("un solo nodo por motor", 30, AMARILLO), T("hay transacciones, pero no alta disponibilidad;"
                                                                 " Redis no tiene réplica", 24)),
            VGroup(T("Redis Cluster", 30, AMARILLO), T("el script lee hashes de lotes que no declara como claves:"
                                                        " habría que usar hash tags", 24)),
            VGroup(T("validaciones solo en la aplicación", 30, AMARILLO),
                   T("una escritura directa con mongosh las saltea: faltan validadores $jsonSchema", 24)),
        )
        for o in otras:
            o.arrange(DOWN, aligned_edge=LEFT, buff=0.12)
        otras.arrange(DOWN, aligned_edge=LEFT, buff=0.55).move_to(DOWN * 0.2)
        with self.voz("Un solo nodo por motor: hay transacciones, pero no alta disponibilidad, y Redis no tiene réplica."):
            self.play(FadeIn(otras[0], shift=RIGHT * 0.2), run_time=0.8)
        with self.voz("En un Redis Cluster, el script lee hashes de lotes que no declara como claves. Habría que ubicar "
                      "las claves de una sucursal en el mismo nodo, con hash tags."):
            self.play(FadeIn(otras[1], shift=RIGHT * 0.2), run_time=0.8)
        with self.voz("Y las validaciones viven en la aplicación: una escritura directa con mongosh las saltea. Un "
                      "validador $jsonSchema en MongoDB sería una segunda línea de defensa."):
            self.play(FadeIn(otras[2], shift=RIGHT * 0.2), FadeIn(complemento("complemento: documentación oficial")),
                      run_time=0.8)
        self.limpiar(enc)

        mongo = cilindro("MongoDB", MONGO, ancho=3.4, alto=2.6, sub="sistema de registro").move_to(LEFT * 3.4 + UP * 0.5)
        redis = cilindro("Redis", REDIS, ancho=3.4, alto=2.6, sub="stock por lote").move_to(RIGHT * 3.4 + UP * 0.5)
        dm = T("documentos · agregaciones · vista\ntransacción de venta y receta", 24, TENUE).next_to(mongo, DOWN,
                                                                                                    buff=0.4)
        dr = T("descuento atómico\nFEFO · nunca negativo", 24, TENUE).next_to(redis, DOWN, buff=0.4)
        with self.voz("Para cerrar. La persistencia políglota funcionó porque cada motor quedó con un rol que el otro no "
                      "cumple bien. MongoDB, como sistema de registro, con documentos, agregaciones y la vista. Redis, "
                      "con el stock, descontado de forma atómica, por FEFO, y sin negativos."):
            self.play(FadeIn(mongo, shift=UP * 0.2), FadeIn(redis, shift=UP * 0.2), run_time=1.2)
            self.wait(4)
            self.play(FadeIn(dm), run_time=0.8)
            self.wait(2)
            self.play(FadeIn(dr), run_time=0.8)
        puente = VGroup(etiqueta("orden", AMARILLO, 30), etiqueta("atomicidad local", AMARILLO, 30),
                        etiqueta("compensación", AMARILLO, 30)).arrange(RIGHT, buff=0.4).move_to(DOWN * 2.9)
        with self.voz("Y el costo de usar dos motores apareció justo donde la consigna lo anticipaba: la venta con "
                      "descuento de stock. Sin una transacción común, la consistencia sale del diseño: qué va primero, "
                      "qué es indivisible en cada motor, y qué se compensa."):
            self.play(FadeOut(dm), FadeOut(dr), run_time=0.5)
            self.wait(4)
            self.play(LaggedStart(*(FadeIn(p, shift=UP * 0.2) for p in puente), lag_ratio=0.5), run_time=3)
        self.limpiar()


PREGUNTAS = [
    ("¿Por qué los ítems van embebidos en la venta?",
     "Porque no existen fuera de ella y se leen y escriben juntos: la venta entera se escribe en una sola operación "
     "atómica."),
    ("¿Por qué Redis guarda solo el stock?",
     "Es el dato concurrente y con FEFO, que Redis resuelve en forma nativa. Y una base clave-valor no conviene para "
     "transacciones entre distintos conjuntos de datos."),
    ("¿Por qué un script Lua y no MULTI?",
     "MULTI no puede decidir según lo leído, ni tiene rollback. El script lee, decide y escribe de forma atómica."),
    ("¿Por qué Redis va después de MongoDB?",
     "Porque la falla más frecuente, la falta de stock, se resuelve abortando la transacción, sin compensar nada."),
    ("¿Qué pasa si falla el commit después del descuento?",
     "Si la venta no quedó registrada, el script reponer devuelve exactamente lo anotado. Si quedó, no se toca."),
    ("¿Por qué MongoDB corre como replica set de un nodo?",
     "Porque las transacciones de varios documentos lo requieren. No es por alta disponibilidad."),
    ("¿Por qué appendfsync always?",
     "Para que un descuento ya informado no se pierda si Redis se cae, y MongoDB nunca confirme una venta sin stock "
     "descontado."),
    ("¿Por qué no with_transaction en la consulta 14?",
     "Porque ante un error transitorio repetiría la función entera, descuento de stock incluido."),
    ("¿Por qué $rank y no $limit en el top 5?",
     "Para que un empate en el quinto puesto entre completo, en lugar de cortar con un criterio arbitrario."),
    ("¿Cómo es idempotente la carga?",
     "Reemplaza todo en una transacción de MongoDB y en un MULTI de Redis. Y los registros propios tienen fechas fijas."),
]


class Repaso(Escena):
    def construct(self):
        enc = self.encabezado("Repaso para la defensa", animar=False)
        intro = T("Pensá la respuesta antes de que aparezca", 40, AMARILLO)
        with self.voz("Un repaso rápido para la defensa. Pensá la respuesta antes de que aparezca."):
            self.play(FadeIn(enc), Write(intro), run_time=1.5)
        self.play(FadeOut(intro), run_time=0.5)
        for i, (pregunta, respuesta) in enumerate(PREGUNTAS, 1):
            num = T(f"{i}/{len(PREGUNTAS)}", 26, TENUE).to_corner(UR, buff=0.45)
            p = T(pregunta, 40, AMARILLO)
            if p.width > 12.5:
                p.scale_to_fit_width(12.5)
            p.move_to(UP * 1.2)
            r = T(respuesta, 30, TEXTO, line_spacing=1.0)
            # Partir la respuesta en líneas de largo razonable.
            palabras, lineas, actual = respuesta.split(), [], ""
            for w in palabras:
                if len(actual) + len(w) + 1 > 58:
                    lineas.append(actual)
                    actual = w
                else:
                    actual = f"{actual} {w}".strip()
            lineas.append(actual)
            r = T("\n".join(lineas), 30, TEXTO, line_spacing=1.0).next_to(p, DOWN, buff=0.8)
            marco = caja(r, VERDE, buff=0.3, relleno=0.05)
            with self.voz(pregunta):
                self.play(FadeIn(num), FadeIn(p, shift=DOWN * 0.2), run_time=0.8)
            self.wait(1.8)
            with self.voz(respuesta):
                self.play(FadeIn(marco), FadeIn(r, shift=UP * 0.15), run_time=0.8)
            self.wait(0.6)
            self.play(FadeOut(VGroup(num, p, r, marco)), run_time=0.5)

        fin = VGroup(T("FarmaRed", 80), T("¡Éxitos en la defensa!", 40, AMARILLO)).arrange(DOWN, buff=0.4)
        with self.voz("Eso es todo. ¡Éxitos en la defensa!"):
            self.play(FadeOut(enc), Write(fin[0]), run_time=1.5)
            self.play(FadeIn(fin[1], shift=UP * 0.2), run_time=0.8)
        self.wait(1.5)
        self.play(FadeOut(fin), run_time=1)
