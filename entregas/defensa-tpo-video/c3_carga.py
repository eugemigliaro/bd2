"""Capítulo 3: entorno (Docker Compose, replica set, AOF) y carga idempotente."""

from comun import *


def servicio(nombre, color, lineas, ancho=3.9):
    t = M(nombre, 32, color)
    cuerpo = VGroup(*(T(l, 22, TEXTO) for l in lineas)).arrange(DOWN, aligned_edge=LEFT, buff=0.12)
    g = VGroup(t, cuerpo).arrange(DOWN, aligned_edge=LEFT, buff=0.25)
    r = RoundedRectangle(width=ancho, height=g.height + 0.5, corner_radius=0.15, stroke_color=color,
                         stroke_width=2.5, fill_color=apagado(color, 0.1), fill_opacity=1)
    g.move_to(r).align_to(r, LEFT).shift(RIGHT * 0.3)
    caja_ = VGroup(r, g)
    caja_.marco = r
    return caja_


def paso(texto, color=TEXTO, ancho=2.45, alto=1.1, size=24):
    r = RoundedRectangle(width=ancho, height=alto, corner_radius=0.12, stroke_color=color, stroke_width=2,
                         fill_color=apagado(color, 0.1), fill_opacity=1)
    t = T(texto, size, color)
    if t.width > ancho - 0.25:
        t.scale_to_fit_width(ancho - 0.25)
    return VGroup(r, t.move_to(r))


class EntornoCarga(Escena):
    def construct(self):
        enc = self.titulo_capitulo(3, "Entorno y carga", "Codespaces, Docker Compose y una carga idempotente")

        app = servicio("app", AZUL, ["Python 3.12", "mongosh y redis-cli", "TZ = Buenos Aires"])
        mongo = servicio("mongo", MONGO, ["mongo:8.0", "replica set rs0", "de un solo nodo"])
        redis = servicio("redis", REDIS, ["redis:7.4", "AOF", "appendfsync always"])
        servicios = VGroup(app, mongo, redis).arrange(RIGHT, buff=0.5).move_to(UP * 0.4)
        compose = M("docker-compose.yml + .devcontainer/", 26, TENUE).next_to(servicios, UP, buff=0.4)
        with self.voz("El entorno se levanta en Codespaces, sin pasos manuales, con Docker Compose: tres servicios."):
            self.play(FadeIn(compose), run_time=0.6)
            self.play(LaggedStart(*(FadeIn(s, shift=UP * 0.2) for s in servicios), lag_ratio=0.3), run_time=1.6)

        nota_m = T("las transacciones de varios documentos\nrequieren un replica set", 26, MONGO)
        nota_m.next_to(servicios, DOWN, buff=0.6)
        with self.voz("MongoDB corre como replica set de un solo nodo. No buscamos alta disponibilidad: las "
                      "transacciones de varios documentos requieren un replica set, y las necesitamos para la venta "
                      "y para la carga. El healthcheck lo inicia la primera vez."):
            self.play(mongo.marco.animate.set_stroke(width=5), run_time=0.5)
            self.play(FadeIn(nota_m, shift=UP * 0.2), FadeIn(complemento("complemento: manual de MongoDB, Transactions")),
                      run_time=0.8)
        self.limpiar(enc)

        # AOF: everysec vs always.
        y1, y2 = 1.2, -1.2
        x0, x1 = -5.0, 5.6

        def fila_aof(y, etiqueta, siempre):
            eje = Arrow([x0, y, 0], [x1, y, 0], buff=0, color=TENUE, stroke_width=2, max_tip_length_to_length_ratio=0.02)
            et = M(etiqueta, 26, AMARILLO).next_to(eje, LEFT, buff=0.3).shift(UP * 0.0)
            escrituras = VGroup()
            discos = VGroup()
            xs = [x0 + 0.5 + 0.55 * k for k in range(15)]
            for k, x in enumerate(xs):
                escrituras.add(Rectangle(width=0.16, height=0.4, stroke_width=0, fill_color=REDIS, fill_opacity=0.9)
                               .move_to([x, y + 0.3, 0]))
                if siempre or k % 5 == 4:
                    discos.add(Square(0.2, stroke_color=AZUL, stroke_width=2, fill_color=AZUL, fill_opacity=0.4)
                               .move_to([x + (0.0 if siempre else 0.2), y - 0.35, 0]))
            return eje, et, escrituras, discos, xs

        e1, t1, w1, d1, xs = fila_aof(y1, "everysec", False)
        e2, t2, w2, d2, _ = fila_aof(y2, "always", True)
        leyenda = VGroup(
            VGroup(Rectangle(width=0.16, height=0.4, stroke_width=0, fill_color=REDIS, fill_opacity=0.9),
                   T("escritura de stock", 22)).arrange(RIGHT, buff=0.2),
            VGroup(Square(0.2, stroke_color=AZUL, stroke_width=2, fill_color=AZUL, fill_opacity=0.4),
                   T("fsync: pasa a disco", 22)).arrange(RIGHT, buff=0.2),
        ).arrange(RIGHT, buff=0.8).to_edge(DOWN, buff=0.9)
        caida_x = xs[12] + 0.27
        caida = VGroup(Line([caida_x, y1 + 1.0, 0], [caida_x, y2 - 0.9, 0], color=ROJO, stroke_width=4),
                       T("Redis se cae", 24, ROJO))
        caida[1].next_to(caida[0], UP, buff=0.1)
        perdidas = SurroundingRectangle(VGroup(w1[10], w1[11], w1[12]), color=ROJO, buff=0.08)
        et_perd = T("perdidas", 22, ROJO).next_to(perdidas, UP, buff=0.1)
        c = cita("Clase 17, pp. 21, 23")
        with self.voz("Redis corre con AOF y appendfsync always. La política por segundo puede perder hasta un "
                      "segundo de escrituras ante una caída."):
            self.play(Create(e1), FadeIn(t1), Create(e2), FadeIn(t2), FadeIn(leyenda), FadeIn(c), run_time=1)
            self.play(LaggedStart(*(FadeIn(w) for w in w1), lag_ratio=0.15), LaggedStart(*(FadeIn(d) for d in d1),
                                                                                        lag_ratio=0.5), run_time=2.5)
            self.play(Create(caida[0]), FadeIn(caida[1]), run_time=0.6)
            self.play(Create(perdidas), FadeIn(et_perd), *(w.animate.set_opacity(0.3) for w in w1[10:13]),
                      *(w.animate.set_opacity(0) for w in w1[13:]), run_time=0.8)
        with self.voz("Como el stock vive solo en Redis, preferimos que responda a cada escritura recién después de "
                      "pasarla a disco. Un descuento ya informado no se pierde."):
            self.play(LaggedStart(*(AnimationGroup(FadeIn(w), FadeIn(d)) for w, d in zip(w2[:13], d2[:13])),
                                  lag_ratio=0.15), run_time=2.5)
            self.play(Indicate(VGroup(w2[:13], d2[:13]), color=VERDE, scale_factor=1.03), run_time=1)
        with self.voz("Es más lento, pero aceptable para el volumen de una red de farmacias. Y el contenedor corre "
                      "con la zona horaria de Buenos Aires, porque define qué es «hoy»."):
            lento = T("más lento: un fsync por escritura", 24, TENUE).next_to(e2, DOWN, buff=0.65).align_to(e2, LEFT)
            self.play(FadeIn(lento), run_time=0.8)
        self.limpiar(enc)

        # Los cinco pasos de la carga.
        nombres = ["leer y\nconvertir", "validar", "transformar", "MongoDB", "Redis"]
        colores = [TEXTO, AMARILLO, TEXTO, MONGO, REDIS]
        pasos = VGroup(*(paso(n, c) for n, c in zip(nombres, colores))).arrange(RIGHT, buff=0.35).move_to(UP * 2.0)
        flechas = VGroup(*(Arrow(a.get_right(), b.get_left(), buff=0.05, color=TENUE, stroke_width=3,
                                 max_tip_length_to_length_ratio=0.3) for a, b in zip(pasos[:-1], pasos[1:])))
        cmd = M("python -m farmared.carga", 28, AMARILLO).next_to(pasos, UP, buff=0.35)
        with self.voz("La carga, python -m farmared.carga, tiene cinco pasos."):
            self.play(FadeIn(cmd), run_time=0.6)
            self.play(LaggedStart(*(FadeIn(p, shift=RIGHT * 0.2) for p in pasos), lag_ratio=0.2),
                      LaggedStart(*(GrowArrow(f) for f in flechas), lag_ratio=0.2), run_time=2)

        etapas = VGroup(
            T("1  formato: encabezados, enteros, fechas, booleanos", 26),
            T("2  vacíos, valores de la consigna y unicidad", 26),
            T("3  referencias: las diez relaciones de la consigna", 26),
            T("4  reglas de negocio: totales, recetas, dispensas, cobertura", 26),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.22).move_to(DOWN * 0.6)
        nada = T("si hay errores: los informa y no toca ninguna base", 26, AMARILLO).next_to(etapas, DOWN, buff=0.4)
        with self.voz("Valida todo antes de escribir, en cuatro etapas: formato; valores y unicidad; referencias; y "
                      "reglas de negocio. Si encuentra un error, lo informa y no toca ninguna base."):
            self.play(Indicate(pasos[1], color=AMARILLO), run_time=0.8)
            self.play(LaggedStart(*(FadeIn(e, shift=DOWN * 0.15) for e in etapas), lag_ratio=0.5), run_time=4)
            self.play(FadeIn(nada), run_time=0.6)

        terminal = codigo("""$ python -m farmared.carga
✘ Carga abortada; no se modificó ninguna base:
  - ventas V018: tipo Con receta con id_receta vacío
  - recetas RC015: un tratamiento prolongado permite hasta 3 dispensas, no 6""", "text", size=22, borde=ROJO)
        terminal.move_to(DOWN * 0.9)
        with self.voz("Estas reglas encontraron un error en nuestros propios datos: dos recetas prolongadas tenían "
                      "seis dispensas autorizadas, y la consigna permite hasta tres. Así se ve una carga rechazada, "
                      "con filas modificadas a propósito."):
            self.play(FadeOut(etapas), FadeOut(nada), run_time=0.5)
            self.wait(3.5)
            self.play(FadeIn(terminal, shift=UP * 0.2), run_time=1)
        self.play(FadeOut(terminal), run_time=0.5)

        trans = VGroup(T("embebe los ítems en su venta", 26), T("copia la sucursal del farmacéutico en la venta", 26),
                       T("calcula los contadores de ids", 26)).arrange(DOWN, aligned_edge=LEFT, buff=0.22)
        trans.move_to(DOWN * 0.8)
        with self.voz("Después transforma: embebe los ítems en su venta, copia la sucursal del farmacéutico, y "
                      "calcula los contadores de ids."):
            self.play(Indicate(pasos[2]), run_time=0.8)
            self.play(LaggedStart(*(FadeIn(t, shift=DOWN * 0.15) for t in trans), lag_ratio=0.5), run_time=2.5)
        self.play(FadeOut(trans), run_time=0.5)

        cod_m = codigo("""def reemplazar(sesion):
    for nombre, lista in docs.items():
        db[nombre].delete_many({}, session=sesion)
        db[nombre].insert_many(lista, session=sesion)

with client.start_session() as sesion:
    sesion.with_transaction(reemplazar)""", "python", size=22, borde=MONGO).move_to(DOWN * 0.9)
        with self.voz("En MongoDB, vacía y vuelve a llenar cada colección dentro de una única transacción. "
                      "Nunca queda una carga a medias."):
            self.play(Indicate(pasos[3], color=MONGO), run_time=0.8)
            self.play(FadeIn(cod_m, shift=UP * 0.2), run_time=1)
            self.play(Create(marco_lineas(cod_m, 5, 6, MONGO)), run_time=0.8)
        self.limpiar(enc, pasos, flechas, cmd, run_time=0.5)

        cola = VGroup(*(M(t, 24, c) for t, c in [
            ("MULTI", AMARILLO), ("DEL lotes:unidades ventas:descontadas lote:* stock:* …", TEXTO),
            ("HSET lote:L001 … unidades 120 vencimiento 2027-08-31", TEXTO),
            ("ZADD stock:S001:PRD001 20270831 L001", TEXTO), ("ZADD lotes:unidades 120 L001", TEXTO),
            ("…", TENUE), ("SADD ventas:descontadas V001 V002 …", TEXTO), ("EXEC", AMARILLO)]))
        cola.arrange(DOWN, aligned_edge=LEFT, buff=0.14).move_to(LEFT * 1.6 + DOWN * 1.0)
        aclara = VGroup(T("solo escrituras:", 26, AMARILLO), T("nada que decidir", 26, AMARILLO),
                        T("según lo leído", 26, AMARILLO)).arrange(DOWN, aligned_edge=LEFT, buff=0.1)
        aclara.next_to(cola, RIGHT, buff=0.6)
        with self.voz("En Redis, todo va en un único MULTI. Y acá MULTI está bien: la carga no decide nada según lo "
                      "que lee, solo encola escrituras."):
            self.play(Indicate(pasos[4], color=REDIS), run_time=0.8)
            self.play(LaggedStart(*(FadeIn(l, shift=RIGHT * 0.2) for l in cola), lag_ratio=0.2), run_time=2.5)
            self.play(FadeIn(aclara), run_time=0.8)
        with self.voz("Guardá esta idea, porque en la consulta 15 va a ser al revés."):
            self.play(Circumscribe(aclara, color=AMARILLO), run_time=1.5)
        marca = T("las ventas «Completada» de los CSV ya están reflejadas en los lotes:\nse marcan como descontadas",
                  24, TENUE).to_edge(DOWN, buff=0.4)
        with self.voz("Además, marca como descontadas las ventas completadas de los CSV, porque su stock ya está "
                      "reflejado en los lotes."):
            self.play(Indicate(cola[6], color=AMARILLO), FadeIn(marca), run_time=1.2)
        self.limpiar(enc)

        # Idempotencia.
        def estado(nombre, color):
            c_ = Circle(0.75, color=color, stroke_width=3, fill_color=apagado(color, 0.2), fill_opacity=1)
            return VGroup(c_, M(nombre, 30, color).move_to(c_))

        csv = paso("CSV", TEXTO, ancho=1.6, alto=0.9, size=30).move_to(LEFT * 5.6 + UP * 0.3)
        e0 = estado("E", VERDE).move_to(LEFT * 2.6 + UP * 0.3)
        e1 = estado("E′", NARANJA).move_to(RIGHT * 0.6 + UP * 0.3)
        e2 = estado("E", VERDE).move_to(RIGHT * 3.9 + UP * 0.3)
        a0 = flecha(csv.get_right(), e0.get_left(), TENUE)
        a1 = flecha(e0.get_right(), e1.get_left(), TENUE)
        a2 = flecha(e1.get_right(), e2.get_left(), TENUE)
        l0 = M("carga", 24).next_to(a0, UP, buff=0.1)
        l1 = M("q13, q14", 24).next_to(a1, UP, buff=0.1)
        l2 = M("carga", 24).next_to(a2, UP, buff=0.1)
        h0 = T("hash del contenido\nde las dos bases", 22, TENUE).next_to(e0, DOWN, buff=0.3)
        igual = T("mismo hash", 26, VERDE).next_to(e2, DOWN, buff=0.3)
        with self.voz("El resultado es idempotente: cada carga deja exactamente el estado de los CSV, y descarta lo que "
                      "hayan hecho los servicios de escritura."):
            self.play(FadeIn(csv), GrowArrow(a0), FadeIn(l0), FadeIn(e0), run_time=1.2)
            self.play(GrowArrow(a1), FadeIn(l1), FadeIn(e1), run_time=1.2)
            self.play(GrowArrow(a2), FadeIn(l2), FadeIn(e2), run_time=1.2)
        with self.voz("Lo comprobamos con un hash de todo el contenido de las dos bases: cargar, escribir y volver a "
                      "cargar da el mismo hash."):
            self.play(FadeIn(h0), run_time=0.8)
            self.play(FadeIn(igual), Indicate(e2, color=VERDE), run_time=1.2)

        fechas = VGroup(
            VGroup(tilde(28), T("registros propios con fechas fijas: noviembre de 2026", 26)).arrange(RIGHT, buff=0.25),
            VGroup(cruz(28), T("fechas relativas a la carga: dos cargas, dos estados", 26)).arrange(RIGHT, buff=0.25),
            VGroup(M("--hoy 2026-11-15", 26, AMARILLO), T("reproduce los resultados del informe", 26)).arrange(
                RIGHT, buff=0.3),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.3).move_to(DOWN * 2.3)
        with self.voz("Por eso los registros adicionales tienen fechas fijas, de noviembre de 2026. Si se fecharan "
                      "relativos al día de la carga, dos cargas en días distintos dejarían estados distintos."):
            self.play(FadeOut(VGroup(h0, igual)), run_time=0.4)
            self.play(FadeIn(fechas[0]), run_time=0.8)
            self.wait(2.5)
            self.play(FadeIn(fechas[1]), run_time=0.8)
        with self.voz("Para reproducir resultados, las consultas que dependen de la fecha aceptan --hoy."):
            self.play(FadeIn(fechas[2]), run_time=0.8)
        self.limpiar(enc)

        historica = VGroup(
            M("V001", 30, MONGO),
            T("registrada por F004, hoy dado de baja", 28),
            M("V014", 30, MONGO),
            T("incluye PRD012, hoy discontinuado", 28),
        )
        historica = VGroup(VGroup(historica[0], historica[1]).arrange(RIGHT, buff=0.4),
                           VGroup(historica[2], historica[3]).arrange(RIGHT, buff=0.4)).arrange(
            DOWN, aligned_edge=LEFT, buff=0.35).move_to(UP * 0.8)
        valida = T("eran válidas cuando se registraron:\nla carga no les aplica las validaciones de alta de la consulta 14",
                   26, AMARILLO).next_to(historica, DOWN, buff=0.6)
        with self.voz("Y un detalle fino: la carga no aplica a los datos históricos las validaciones de alta de la "
                      "consulta 14. Una venta registrada por un farmacéutico que hoy está dado de baja era válida "
                      "cuando se registró."):
            self.play(FadeIn(historica, shift=UP * 0.2), run_time=1)
            self.wait(2)
            self.play(FadeIn(valida), run_time=1)
        self.limpiar(enc)

        casos = ["clientes sin compras", "farmacia no habilitada (S014)", "lote vencido en medio de la cola FEFO",
                 "lotes con 49 y 50 unidades", "un lote en cero", "empate en el top 5", "ventas de noviembre de 2026",
                 "una venta de mayo de 2025", "recetas de cada tipo y estado", "venta pendiente y anulada"]
        chips = VGroup(*(paso(c, AZUL, ancho=5.6, alto=0.65, size=24) for c in casos))
        chips.arrange_in_grid(rows=5, cols=2, buff=(0.4, 0.25)).move_to(DOWN * 0.3)
        titulo = T("≥ 10 registros propios por colección, elegidos para ejercitar las consultas", 28, AMARILLO)
        titulo.next_to(chips, UP, buff=0.4)
        with self.voz("La consigna pide al menos diez registros propios por colección. Los elegimos para ejercitar "
                      "cada consulta: clientes sin compras, una farmacia no habilitada, un lote vencido en medio de "
                      "la cola FEFO, los bordes de 49 y 50 unidades, y un empate en el top 5, entre otros."):
            self.play(FadeIn(titulo), run_time=0.8)
            self.play(LaggedStart(*(FadeIn(ch, scale=0.9) for ch in chips), lag_ratio=0.25), run_time=5)
        self.limpiar()
