"""Capítulos 4 y 5: consultas 1 a 12 y ABM de clientes (consulta 13)."""

from comun import *


def chip(texto, color, ancho=1.3, alto=0.5, size=22, relleno=0.18):
    r = RoundedRectangle(width=ancho, height=alto, corner_radius=0.1, stroke_color=color, stroke_width=2,
                         fill_color=apagado(color, relleno), fill_opacity=1)
    t = M(texto, size, TEXTO)
    if t.width > ancho - 0.15:
        t.scale_to_fit_width(ancho - 0.15)
    return VGroup(r, t.move_to(r))


def etapa(texto, color=MONGO, size=22):
    """Etapa de un pipeline de agregación."""
    t = M(texto, size, TEXTO)
    r = RoundedRectangle(width=t.width + 0.4, height=0.55, corner_radius=0.1, stroke_color=color, stroke_width=2,
                         fill_color=apagado(color, 0.12), fill_opacity=1)
    return VGroup(r, t.move_to(r))


class ConsultasA(Escena):
    def construct(self):
        enc = self.titulo_capitulo(4, "Consultas 1 a 12", "lecturas y agregaciones en MongoDB")
        grilla = VGroup(*(chip(f"q{n:02d}", MONGO, ancho=1.5, alto=0.8, size=30) for n in range(1, 13)))
        grilla.arrange_in_grid(rows=2, cols=6, buff=0.35).move_to(UP * 0.2)
        vistas = [5, 12, 7, 4, 3, 11, 8, 10]
        with self.voz("Las consultas 1 a 12 son lecturas y agregaciones, un pipeline por consulta. No vamos a recorrer "
                      "las doce: vamos a ver las decisiones que más hay que saber defender."):
            self.play(LaggedStart(*(FadeIn(g, scale=0.9) for g in grilla), lag_ratio=0.08), run_time=1.5)
            self.wait(2.5)
            self.play(*(grilla[n - 1].animate.set_opacity(0.25) for n in range(1, 13) if n not in vistas), run_time=0.8)
            self.play(LaggedStart(*(Indicate(grilla[n - 1], color=AMARILLO) for n in vistas), lag_ratio=0.2),
                      run_time=2)
        self.play(FadeOut(grilla), run_time=0.5)

        # ---------------- Consulta 5
        sub = T("Consulta 5 · ventas de los últimos 60 días por farmacéutico", 32, AMARILLO)
        sub.next_to(enc, DOWN, buff=0.3).to_edge(LEFT, buff=0.6)
        datos = [("F001", 3), ("F005", 3), ("F008", 3), ("F002", 2), ("F003", 2), ("F010", 2), ("F013", 2),
                 ("F006", 1), ("F017", 1), ("F007", 0), ("F009", 0), ("F011", 0), ("F012", 0), ("F014", 0),
                 ("F015", 0), ("F018", 0), ("F019", 0)]
        base_y, paso_x, x_ini = -1.6, 0.76, -6.1
        etiquetas = VGroup()
        barras = VGroup()
        for i, (f, n) in enumerate(datos):
            x = x_ini + i * paso_x
            etiquetas.add(M(f, 18, TEXTO).move_to([x, base_y - 0.3, 0]))
            alto = max(n * 0.8, 0.001)
            barras.add(Rectangle(width=0.5, height=alto, stroke_width=0, fill_color=MONGO, fill_opacity=0.85)
                       .move_to([x, base_y + alto / 2, 0]))
        eje = Line([x_ini - 0.5, base_y, 0], [x_ini + 16 * paso_x + 0.5, base_y, 0], color=TENUE, stroke_width=2)
        with self.voz("Consulta 5: farmacéuticos activos con la cantidad de ventas de los últimos 60 días, "
                      "incluidos los que tienen cero."):
            self.play(FadeIn(sub), run_time=0.8)
            self.play(Create(eje), FadeIn(etiquetas, lag_ratio=0.05), run_time=1.5)

        modo1 = T("partiendo de ventas: $group por farmacéutico", 28, TEXTO).move_to(UP * 1.8)
        faltan = VGroup(*(T("?", 30, ROJO).move_to(etiquetas[i].get_center() + UP * 0.6) for i in range(9, 17)))
        cuenta1 = T("9 de 17", 34, ROJO).move_to(RIGHT * 4.5 + UP * 1.0)
        with self.voz("La idea obvia es partir de las ventas y agrupar por farmacéutico. Pero un farmacéutico sin "
                      "ventas no aparece: no hay nada que agrupar. Con nuestros datos, saldrían 9 de los 17."):
            self.play(FadeIn(modo1), run_time=0.6)
            self.play(LaggedStart(*(GrowFromEdge(b, DOWN) for b in barras[:9]), lag_ratio=0.1), run_time=1.5)
            self.wait(1.5)
            self.play(*(etiquetas[i].animate.set_opacity(0.2) for i in range(9, 17)), FadeIn(faltan), run_time=1)
            self.play(FadeIn(cuenta1, scale=1.2), run_time=0.6)

        modo2 = T("partiendo de farmaceuticos: $lookup a ventas", 28, TEXTO).move_to(UP * 1.8)
        ceros = VGroup(*(M("0", 24, AMARILLO).move_to(etiquetas[i].get_center() + UP * 0.4) for i in range(9, 17)))
        cuenta2 = T("17 de 17", 34, VERDE).move_to(cuenta1)
        with self.voz("Por eso el pipeline arranca en farmacéuticos. El $lookup es un left outer join: quien no vendió "
                      "queda con un arreglo vacío, y su tamaño da cero."):
            self.play(FadeTransform(modo1, modo2), run_time=0.8)
            self.play(*(etiquetas[i].animate.set_opacity(1) for i in range(9, 17)), FadeOut(faltan),
                      FadeIn(ceros, lag_ratio=0.1), FadeTransform(cuenta1, cuenta2), run_time=1.5)
            self.add(cita("Clase 13, p. 23"))
        self.limpiar(enc, sub)

        cod5 = codigo("""db.farmaceuticos.aggregate([
    {"$match": {"activo": True}},
    {"$lookup": {"from": "ventas", "localField": "_id",
                 "foreignField": "id_farmaceutico", "as": "recientes",
                 "pipeline": [{"$match": {"estado": {"$ne": "Anulada"},
                                          "fecha": {"$gte": desde, "$lte": hasta}}}]}},
    {"$set": {"ventas": {"$size": "$recientes"}}},
])""", size=22).move_to(DOWN * 0.4)
        with self.voz("El filtro de fecha y estado va dentro del $lookup, del lado de las ventas. Así un farmacéutico "
                      "con ventas viejas o anuladas igual aparece, con cero."):
            self.play(FadeIn(cod5, shift=UP * 0.2), run_time=1)
            self.play(Create(marco_lineas(cod5, 4, 5)), run_time=0.8)
            self.wait(1.5)
            self.play(Create(marco_lineas(cod5, 6, 6, VERDE)), run_time=0.8)
        self.limpiar(enc)

        # ---------------- Consulta 12
        sub = T("Consulta 12 · clientes sin ventas en el último año", 32, AMARILLO)
        sub.next_to(enc, DOWN, buff=0.3).to_edge(LEFT, buff=0.6)
        sin_venta = {"C004", "C008", "C011", "C012", "C014", "C016", "C018", "C019", "C020"}
        clientes = VGroup(*(chip(f"C{n:03d}", MONGO, ancho=1.5, alto=0.6, size=24) for n in range(1, 21)))
        clientes.arrange_in_grid(rows=4, cols=5, buff=(0.9, 0.55)).move_to(DOWN * 0.3)
        with self.voz("La consulta 12 es el mismo razonamiento, al revés: clientes sin ventas en el último año. "
                      "Es una anti-unión."):
            self.play(FadeIn(sub), run_time=0.8)
            self.play(LaggedStart(*(FadeIn(c, scale=0.9) for c in clientes), lag_ratio=0.05), run_time=1.5)
        marcas = VGroup()
        for i, c in enumerate(clientes):
            nombre = f"C{i + 1:03d}"
            texto = "[ ]" if nombre in sin_venta else "[V…]"
            marcas.add(M(texto, 20, AMARILLO if nombre in sin_venta else TENUE).next_to(c, RIGHT, buff=0.08))
        lk = M('$lookup ventas del último año  ·  $limit: 1', 26, TEXTO).to_edge(DOWN, buff=0.9)
        with self.voz("Arranca en clientes, busca con $lookup alguna venta de la ventana, y se queda con los que tienen "
                      "el arreglo vacío. El $lookup corta con $limit 1: para saber que existe una venta, alcanza con "
                      "encontrar una."):
            self.play(FadeIn(lk), run_time=0.6)
            self.play(LaggedStart(*(FadeIn(m, shift=LEFT * 0.1) for m in marcas), lag_ratio=0.05), run_time=2)
            self.wait(1)
            self.play(*(VGroup(c, m).animate.set_opacity(0.18) for i, (c, m) in enumerate(zip(clientes, marcas))
                        if f"C{i + 1:03d}" not in sin_venta), run_time=1.2)
        c15 = clientes[14]
        nota = T("C015: su única venta del año está anulada", 26, NARANJA).to_edge(DOWN, buff=0.4)
        with self.voz("Un criterio para tener claro: cuentan las ventas en cualquier estado. La consulta 5 aclara "
                      "«excluyendo anuladas»; si una anulada no fuera una venta registrada, esa aclaración sobraría. "
                      "Con el otro criterio, aparecería también un cliente cuya única venta del año está anulada."):
            self.wait(4)
            self.play(VGroup(c15, marcas[14]).animate.set_opacity(1), Circumscribe(c15, color=NARANJA), FadeIn(nota),
                      run_time=1.5)
        self.limpiar(enc)

        # ---------------- Consulta 7
        sub = T("Consulta 7 · top 5 de productos más vendidos (unidades)", 32, AMARILLO)
        sub.next_to(enc, DOWN, buff=0.3).to_edge(LEFT, buff=0.6)
        top = [("Paracetamol", 10), ("Loratadina", 10), ("Metformina", 8), ("Cetirizina", 5), ("Losartán", 3),
               ("Vitamina C", 3)]
        filas = VGroup()
        y0 = 1.6
        for i, (nombre, n) in enumerate(top):
            y = y0 - i * 0.68
            nom = T(nombre, 26).move_to([-3.2, y, 0], aligned_edge=RIGHT)
            barra = Rectangle(width=n * 0.55, height=0.42, stroke_width=0, fill_color=MONGO, fill_opacity=0.85)
            barra.move_to([-2.9, y, 0], aligned_edge=LEFT)
            num = M(str(n), 24).next_to(barra, RIGHT, buff=0.15)
            filas.add(VGroup(nom, barra, num))
        pipe = VGroup(etapa('$match: "Completada"'), etapa("$unwind: $items"), etapa("$group: Σ cantidad")).arrange(
            RIGHT, buff=0.3).to_edge(DOWN, buff=0.6)
        with self.voz("Consulta 7: el top 5 de productos más vendidos, en unidades. Los ítems están embebidos, así que "
                      "$unwind abre un documento por ítem, y $group suma por producto."):
            self.play(FadeIn(sub), run_time=0.8)
            self.play(LaggedStart(*(FadeIn(e, shift=RIGHT * 0.2) for e in pipe), lag_ratio=0.4), run_time=1.5)
            self.play(LaggedStart(*(AnimationGroup(FadeIn(f[0]), GrowFromEdge(f[1], LEFT), FadeIn(f[2]))
                                    for f in filas), lag_ratio=0.25), run_time=2.5)
        corte = DashedLine([-6.8, y0 - 4.5 * 0.68, 0], [4.8, y0 - 4.5 * 0.68, 0], color=ROJO, stroke_width=3)
        et_corte = M("$limit: 5", 26, ROJO).next_to(corte, RIGHT, buff=0.2)
        pregunta = T("¿por qué Losartán sí\ny Vitamina C no?", 28, ROJO).to_edge(RIGHT, buff=0.6).match_y(filas[3])
        with self.voz("Con $limit 5 hay un problema: en el quinto puesto hay un empate. Losartán y vitamina C venden "
                      "tres unidades cada uno, y $limit dejaría afuera a uno de los dos con un criterio arbitrario."):
            self.play(Create(corte), FadeIn(et_corte), run_time=1)
            self.play(filas[5].animate.set_opacity(0.25), run_time=0.8)
            self.wait(1.5)
            self.play(FadeIn(pregunta), run_time=0.8)
        puestos = VGroup(*(T(f"{p}", 28, AMARILLO).next_to(f[0], LEFT, buff=0.5) for p, f in zip([1, 1, 3, 4, 5, 5], filas)))
        corte2 = DashedLine([-6.8, y0 - 5.5 * 0.68, 0], [4.8, y0 - 5.5 * 0.68, 0], color=VERDE, stroke_width=3)
        et_corte2 = M("puesto ≤ 5", 26, VERDE).next_to(corte2, RIGHT, buff=0.2)
        with self.voz("Por eso usamos $rank, como RANK en SQL: los empatados comparten puesto, y entran todos los de "
                      "puesto 5 o mejor. El top 5 tiene seis productos, y es la respuesta correcta."):
            self.play(FadeOut(pregunta), FadeIn(puestos, lag_ratio=0.2), run_time=1.5)
            self.play(Transform(corte, corte2), Transform(et_corte, et_corte2), filas[5].animate.set_opacity(1),
                      run_time=1.2)
            self.play(Indicate(VGroup(puestos[4], puestos[5]), color=AMARILLO), run_time=1)
        self.limpiar(enc)

        # ---------------- Consulta 4
        sub = T("Consulta 4 · clientes con más de una receta", 32, AMARILLO)
        sub.next_to(enc, DOWN, buff=0.3).to_edge(LEFT, buff=0.6)
        malo = VGroup(etapa("recetas (24)", VIOLETA, 26), etapa("$lookup clientes", ROJO, 26), etapa("$group", MONGO, 26),
                      etapa("$match ≥ 2", MONGO, 26)).arrange(RIGHT, buff=0.5).move_to(UP * 0.9)
        bueno = VGroup(etapa("recetas (24)", VIOLETA, 26), etapa("$group", MONGO, 26), etapa("$match ≥ 2", MONGO, 26),
                       etapa("$lookup clientes", VERDE, 26)).arrange(RIGHT, buff=0.5).move_to(DOWN * 1.3)
        for fila in (malo, bueno):
            fila.add(*(Arrow(a.get_right(), b.get_left(), buff=0.05, color=TENUE, stroke_width=3,
                             max_tip_length_to_length_ratio=0.3) for a, b in zip(fila[:3], fila[1:4])))
        n_malo = T("24 búsquedas", 26, ROJO).next_to(malo[1], DOWN, buff=0.25)
        n_bueno = T("7 búsquedas", 26, VERDE).next_to(bueno[3], DOWN, buff=0.25)
        with self.voz("En la consulta 4 se agrupan las recetas antes de unir con clientes. Así el $lookup corre una vez "
                      "por cliente que cumple, y no una vez por receta."):
            self.play(FadeIn(sub), run_time=0.6)
            self.play(FadeIn(malo), run_time=0.8)
            self.play(FadeIn(n_malo), run_time=0.6)
            self.wait(1.2)
            self.play(FadeIn(bueno), run_time=0.8)
            self.play(FadeIn(n_bueno), run_time=0.6)
        self.limpiar()


class ConsultasB(Escena):
    def construct(self):
        enc = self.encabezado("4 · Consultas 1 a 12", animar=False)
        self.add(enc)

        # ---------------- Consulta 3
        sub = T("Consulta 3 · historial de un cliente", 32, AMARILLO).next_to(enc, DOWN, buff=0.3).to_edge(LEFT, buff=0.6)
        ventas = [("V003", "09-10"), ("V015", "09-25"), ("V013", "10-02"), ("V010", "10-08"), ("V025", "11-02")]
        recetas = [("RC001", "09-10"), ("RC008", "10-08")]
        cv = VGroup(*(VGroup(chip(v, MONGO, ancho=1.3), T(f, 20, TENUE)).arrange(DOWN, buff=0.1) for v, f in ventas))
        cr = VGroup(*(VGroup(chip(r, VIOLETA, ancho=1.3), T(f, 20, TENUE)).arrange(DOWN, buff=0.1) for r, f in recetas))
        cv.arrange(RIGHT, buff=0.35).move_to(LEFT * 2.5 + UP * 1.0)
        cr.arrange(RIGHT, buff=0.35).move_to(RIGHT * 4.7 + UP * 1.0)
        tv = M("ventas de C001", 24, MONGO).next_to(cv, UP, buff=0.3)
        tr = M("recetas de C001", 24, VIOLETA).next_to(cr, UP, buff=0.3)
        with self.voz("La consulta 3 arma el historial de un cliente: ventas y recetas, en orden cronológico. "
                      "Son dos colecciones distintas."):
            self.play(FadeIn(sub), run_time=0.6)
            self.play(FadeIn(tv), FadeIn(cv, lag_ratio=0.1), FadeIn(tr), FadeIn(cr, lag_ratio=0.1), run_time=1.5)
        orden = [cr[0], cv[0], cv[1], cv[2], cr[1], cv[3], cv[4]]
        destino = VGroup(*(o.copy() for o in orden)).arrange(RIGHT, buff=0.3).move_to(DOWN * 1.6)
        linea = Arrow(destino.get_left() + LEFT * 0.3 + UP * 0.05, destino.get_right() + RIGHT * 0.5 + UP * 0.05,
                      buff=0, color=TENUE, stroke_width=2).shift(DOWN * 0.75)
        union = M("$unionWith: recetas   ·   $sort: fecha, registro, _id", 26).next_to(destino, UP, buff=0.6)
        with self.voz("Con $unionWith, que funciona como un UNION ALL, un único pipeline junta las ventas y las recetas "
                      "del cliente, y la base ordena todo junto por fecha. Si el mismo día hay una receta y una venta, "
                      "la receta va primero."):
            self.play(FadeIn(union), run_time=0.8)
            self.play(*(o.animate.move_to(d) for o, d in zip(orden, destino)), FadeOut(tv), FadeOut(tr), run_time=2)
            self.play(GrowArrow(linea), run_time=0.6)
            self.wait(1.5)
            self.play(Circumscribe(VGroup(cr[0], cv[0]), color=AMARILLO), run_time=1.2)
        self.limpiar(enc)

        # ---------------- Consulta 11
        sub = T("Consulta 11 · vista de ingresos del mes actual", 32, AMARILLO).next_to(enc, DOWN, buff=0.3).to_edge(
            LEFT, buff=0.6)
        vista = VGroup(M("ingresos_farmaceutico_mes", 28, MONGO), T("vista = pipeline guardado sobre ventas", 26))
        vista.arrange(DOWN, buff=0.2).move_to(UP * 1.2)
        props = VGroup(T("no guarda datos: se recalcula en cada lectura", 26),
                       T("no recibe parámetros: el mes sale de $$NOW, en UTC", 26, AMARILLO))
        props.arrange(DOWN, aligned_edge=LEFT, buff=0.25).next_to(vista, DOWN, buff=0.6)
        with self.voz("La consulta 11 pide una vista con los ingresos por farmacéutico del mes actual. La vista es un "
                      "pipeline guardado: no guarda datos y se recalcula en cada lectura, que es justo lo que hace "
                      "falta, porque el mes actual cambia solo."):
            self.play(FadeIn(sub), FadeIn(vista), FadeIn(cita("Clase 12, pp. 50–52")), run_time=1)
            self.play(FadeIn(props[0]), run_time=0.8)
        with self.voz("Pero una vista no recibe parámetros, así que el mes sale de $$NOW, la hora actual del servidor, "
                      "que está en UTC."):
            self.play(FadeIn(props[1]), run_time=0.8)
        self.limpiar(enc, sub)

        x0, x1 = -3.6, 6.3
        ya, yu = 1.0, -0.8
        horas = 12  # de 31/10 15:00 a 1/11 03:00, hora argentina

        def x_h(h):
            return x0 + (x1 - x0) * h / horas

        eje_a = Line([x0, ya, 0], [x1, ya, 0], color=TENUE, stroke_width=2)
        eje_u = Line([x0, yu, 0], [x1, yu, 0], color=TENUE, stroke_width=2)
        ta = T("hora argentina", 26, AZUL).next_to(eje_a, LEFT, buff=0.7)
        tu = T("UTC", 26, NARANJA).next_to(eje_u, LEFT, buff=0.7)
        marcas = VGroup()
        for h, (la, lu) in {0: ("31/10 15:00", "31/10 18:00"), 3: ("18:00", "21:00"), 6: ("21:00", "1/11 00:00"),
                            9: ("1/11 00:00", "03:00"), 12: ("03:00", "06:00")}.items():
            marcas.add(T(la, 20, TENUE).next_to([x_h(h), ya, 0], UP, buff=0.15),
                       T(lu, 20, TENUE).next_to([x_h(h), yu, 0], DOWN, buff=0.15),
                       Line([x_h(h), ya - 0.08, 0], [x_h(h), ya + 0.08, 0], color=TENUE),
                       Line([x_h(h), yu - 0.08, 0], [x_h(h), yu + 0.08, 0], color=TENUE))
        oct_a = Rectangle(width=x_h(9) - x0, height=0.3, stroke_width=0, fill_color=AZUL, fill_opacity=0.3)
        oct_a.move_to([(x0 + x_h(9)) / 2, ya, 0])
        nov_u = Rectangle(width=x1 - x_h(6), height=0.3, stroke_width=0, fill_color=NARANJA, fill_opacity=0.3)
        nov_u.move_to([(x_h(6) + x1) / 2, yu, 0])
        ahora = DashedLine([x_h(6), ya + 0.9, 0], [x_h(6), yu - 0.9, 0], color=AMARILLO, stroke_width=3)
        et_ahora = M("$$NOW", 26, AMARILLO).next_to(ahora, UP, buff=0.1)
        et_oct = T("todavía es octubre", 24, AZUL).move_to([(x0 + x_h(6)) / 2, ya + 0.75, 0])
        et_nov = T("ya es noviembre", 24, NARANJA).move_to([(x_h(6) + x1) / 2, yu - 0.85, 0])
        with self.voz("Si truncáramos $$NOW al mes en UTC, en Argentina el mes cambiaría a las nueve de la noche del "
                      "último día. A las 21 del 31 de octubre, en UTC ya es primero de noviembre."):
            self.play(Create(eje_a), Create(eje_u), FadeIn(ta), FadeIn(tu), FadeIn(marcas), run_time=1.2)
            self.play(Create(ahora), FadeIn(et_ahora), run_time=0.8)
            self.wait(1.5)
            self.play(FadeIn(oct_a), FadeIn(et_oct), run_time=0.8)
            self.play(FadeIn(nov_u), FadeIn(et_nov), run_time=0.8)
        cod11 = codigo("""ahora = {"date": "$$NOW", "timezone": "America/Argentina/Buenos_Aires"}
inicio = {"$dateFromParts": {"year": {"$year": ahora},
                             "month": {"$month": ahora}, "day": 1}}""", size=22).to_edge(DOWN, buff=0.35)
        with self.voz("Por eso la vista toma el año y el mes de $$NOW en hora argentina, y arma el día 1 de ese mes, "
                      "como se guardan las fechas: a las cero horas UTC."):
            self.play(FadeIn(cod11, shift=UP * 0.2), run_time=1)
            self.play(Create(marco_lineas(cod11, 0)), run_time=0.8)
        self.limpiar(enc)

        # ---------------- Consulta 8
        sub = T("Consulta 8 · lotes con menos de 50 unidades", 32, AMARILLO).next_to(enc, DOWN, buff=0.3).to_edge(
            LEFT, buff=0.6)

        def columna(titulo, color, lineas, x):
            t = T(titulo, 30, color)
            cuerpo = VGroup(*(M(l[1:], 21, TEXTO) if l.startswith("`") else T(l, 24)
                              for l in lineas)).arrange(DOWN, aligned_edge=LEFT, buff=0.2)
            g = VGroup(t, cuerpo).arrange(DOWN, aligned_edge=LEFT, buff=0.3)
            r = RoundedRectangle(width=4.4, height=3.6, corner_radius=0.15, stroke_color=color, stroke_width=2,
                                 fill_color=apagado(color, 0.08), fill_opacity=1)
            if g.width > 4.0:
                g.scale_to_fit_width(4.0)
            g.move_to(r).align_to(r, UP).shift(DOWN * 0.3)
            return VGroup(r, g).move_to([x, -0.4, 0])

        c1 = columna("1 · Redis", REDIS, ["`ZRANGEBYSCORE", "`lotes:unidades -inf (50", "`HGETALL de cada lote",
                                          "en un pipeline: un viaje"], -4.7)
        c2 = columna("2 · MongoDB", MONGO, ["productos + proveedor", "con $lookup", "sucursales con $in",
                                            "sobre los ids que aparecieron"], 0)
        c3 = columna("3 · aplicación", AZUL, ["combina por id", "vencido = vencimiento < hoy", "ordena por unidades"], 4.7)
        f12 = flecha(c1.get_right(), c2.get_left(), TENUE)
        f23 = flecha(c2.get_right(), c3.get_left(), TENUE)
        with self.voz("La consulta 8 es la única lectura que cruza motores, y se combina en la aplicación."):
            self.play(FadeIn(sub), run_time=0.6)
        with self.voz("Redis devuelve los lotes con menos de 50 unidades sin recorrerlos todos, y lee sus hashes en un "
                      "pipeline, en un solo viaje."):
            self.play(FadeIn(c1, shift=UP * 0.2), FadeIn(cita("Clase 18, pp. 14–15, 19")), run_time=1)
        with self.voz("MongoDB trae los productos con su proveedor, y las sucursales, con un $in sobre los ids que "
                      "aparecieron. Y la aplicación combina por id."):
            self.play(GrowArrow(f12), FadeIn(c2, shift=UP * 0.2), run_time=1)
            self.wait(2.5)
            self.play(GrowArrow(f23), FadeIn(c3, shift=UP * 0.2), run_time=1)
        with self.voz("Se listan también los vencidos y los que están en cero: un lote vencido también es un faltante "
                      "a reponer."):
            self.play(Indicate(c3[1][1][1], color=AMARILLO), run_time=1.2)
        self.limpiar(enc)

        # ---------------- Consulta 10
        sub = T("Consulta 10 · clientes atendidos en una sucursal", 32, AMARILLO).next_to(enc, DOWN, buff=0.3).to_edge(
            LEFT, buff=0.6)
        s = chip("S002", AZUL, ancho=1.5, alto=0.6, size=26).move_to(LEFT * 5.2 + DOWN * 0.3)
        f3 = chip("F003", AZUL, ancho=1.5, alto=0.6, size=26).move_to(LEFT * 2.2 + UP * 0.7)
        f4 = chip("F004", TENUE, ancho=1.5, alto=0.6, size=26).move_to(LEFT * 2.2 + DOWN * 1.3)
        baja = T("dado de baja", 22, TENUE).next_to(f4, DOWN, buff=0.15)
        v3 = chip("2 + 1 ventas", MONGO, ancho=2.0, alto=0.6, size=22).move_to(RIGHT * 0.9 + UP * 0.7)
        v4 = chip("1 venta", MONGO, ancho=2.0, alto=0.6, size=22).move_to(RIGHT * 0.9 + DOWN * 1.3)
        cl1 = chip("C001", VIOLETA, ancho=1.4, alto=0.6, size=26).move_to(RIGHT * 4.3 + UP * 1.2)
        cl20 = chip("C020", VIOLETA, ancho=1.4, alto=0.6, size=26).move_to(RIGHT * 4.3 + UP * 0.2)
        cl4 = chip("C004", VIOLETA, ancho=1.4, alto=0.6, size=26).move_to(RIGHT * 4.3 + DOWN * 1.3)

        def a(x, y):
            return Arrow(x.get_right(), y.get_left(), buff=0.08, color=TENUE, stroke_width=3,
                         max_tip_length_to_length_ratio=0.12)

        rama3 = VGroup(a(s, f3), f3, a(f3, v3), v3, a(v3, cl1), cl1, a(v3, cl20), cl20)
        rama4 = VGroup(a(s, f4), f4, baja, a(f4, v4), v4, a(v4, cl4), cl4)
        cols = VGroup(*(T(t, 22, TENUE).move_to([x, 2.0, 0]) for t, x in
                        [("sucursal", -5.2), ("farmacéuticos", -2.2), ("sus ventas", 0.9), ("clientes", 4.3)]))
        with self.voz("La consulta 10 sigue el camino que pide la consigna: la sucursal, sus farmacéuticos, activos o "
                      "no, sus ventas, y sus clientes, agrupados para que cada uno aparezca una vez."):
            self.play(FadeIn(sub), FadeIn(cols), FadeIn(s), run_time=0.8)
            self.play(LaggedStart(*(FadeIn(m) for m in rama3), lag_ratio=0.15), run_time=2)
            self.play(LaggedStart(*(FadeIn(m) for m in rama4), lag_ratio=0.15), run_time=2)
        filtro = M('$match: {"activo": true}', 26, ROJO).to_edge(DOWN, buff=0.5)
        with self.voz("Si filtráramos los farmacéuticos activos, desaparecería un cliente atendido por alguien que hoy "
                      "está dado de baja."):
            self.play(FadeIn(filtro), run_time=0.6)
            self.play(rama4.animate.set_opacity(0.12), run_time=1)
            self.play(Circumscribe(cl4, color=ROJO), run_time=1)
            self.play(rama4.animate.set_opacity(1), FadeOut(filtro), run_time=0.8)
        self.limpiar(enc)

        otras = VGroup(
            VGroup(M("q01", 30, AMARILLO), T("$match activos → $lookup proveedor", 26)),
            VGroup(M("q02", 30, AMARILLO), T("$lookup farmacéutico → $lookup su sucursal", 26)),
            VGroup(M("q06", 30, AMARILLO), T("$dateDiff calcula los días de atraso", 26)),
            VGroup(M("q09", 30, AMARILLO), T("un find: los ítems ya vienen embebidos", 26)),
        )
        for o in otras:
            o.arrange(RIGHT, buff=0.4)
        otras.arrange(DOWN, aligned_edge=LEFT, buff=0.4).move_to(UP * 0.2)
        regla = T("en todas, el $match va primero: los $lookup corren sobre menos documentos", 28, AMARILLO)
        regla.next_to(otras, DOWN, buff=0.7)
        with self.voz("Las demás son más directas: filtros y $lookup encadenados. En todas, el $match va primero, para "
                      "que los $lookup corran sobre menos documentos."):
            self.play(LaggedStart(*(FadeIn(o, shift=RIGHT * 0.2) for o in otras), lag_ratio=0.3), run_time=2.5)
            self.play(FadeIn(regla), run_time=0.8)
        self.limpiar()


class ABM(Escena):
    def construct(self):
        enc = self.titulo_capitulo(5, "ABM de clientes", "consulta 13: alta, modificación y baja")
        ops = VGroup(*(VGroup(T(a, 34, AMARILLO), T(b, 26)).arrange(DOWN, buff=0.2) for a, b in [
            ("alta", "DNI único"), ("modificación", "contacto y cobertura"), ("baja", "lógica")]))
        ops.arrange(RIGHT, buff=1.4).move_to(UP * 0.3)
        with self.voz("La consulta 13 es el ABM de clientes. Lo interesante no son las validaciones, sino la "
                      "concurrencia."):
            self.play(LaggedStart(*(FadeIn(o, shift=UP * 0.2) for o in ops), lag_ratio=0.3), run_time=1.5)
            self.play(*(Indicate(o[0], color=AMARILLO) for o in ops), run_time=1)
        self.play(FadeOut(ops), run_time=0.5)

        ingenua = codigo("""if db.clientes.find_one({"dni": dni}) is None:
    db.clientes.insert_one(nuevo)""", size=26).move_to(UP * 1.9)
        with self.voz("Alta con DNI único. La versión ingenua busca si el DNI existe y, si no, inserta."):
            self.play(FadeIn(ingenua, shift=UP * 0.2), run_time=1)

        def carril(nombre, y):
            t = M(nombre, 26, AZUL).move_to([-6.2, y, 0])
            l = Line([-5.5, y, 0], [5.8, y, 0], color=MUY_TENUE, stroke_width=2)
            return VGroup(t, l)

        ca, cb = carril("alta A", 0.2), carril("alta B", -1.2)
        tiempo = Arrow([-5.5, -2.1, 0], [5.8, -2.1, 0], buff=0, color=TENUE, stroke_width=2,
                       max_tip_length_to_length_ratio=0.02)
        et_t = T("tiempo", 20, TENUE).next_to(tiempo, DOWN, buff=0.1).align_to(tiempo, RIGHT)

        def evento(texto, x, y, color=TEXTO):
            return etapa(texto, color, size=22).move_to([x, y, 0])

        ev = [evento("find: no existe", -3.6, 0.2), evento("find: no existe", -1.4, -1.2),
              evento("insert", 1.2, 0.2, VERDE), evento("insert", 3.4, -1.2, ROJO)]
        dup = T("dos clientes con el mismo DNI", 28, ROJO).to_edge(DOWN, buff=0.4)
        with self.voz("Con dos altas simultáneas, las dos buscan, ninguna encuentra nada, y las dos insertan. Quedan dos "
                      "clientes con el mismo DNI."):
            self.play(FadeIn(ca), FadeIn(cb), GrowArrow(tiempo), FadeIn(et_t), run_time=0.8)
            for e in ev:
                self.play(FadeIn(e, scale=0.9), run_time=0.7)
            self.play(FadeIn(dup), run_time=0.6)
        rechazo = evento("insert: DuplicateKeyError", 3.4, -1.2, AMARILLO)
        indice = M('create_index("dni", unique=True)', 26, AMARILLO).move_to(UP * 1.9)
        with self.voz("Por eso la unicidad la garantiza un índice único sobre el DNI. La base rechaza el segundo insert "
                      "con un error de clave duplicada, siempre, sin importar el orden."):
            self.play(FadeTransform(ingenua, indice), run_time=1)
            self.play(Transform(ev[3], rechazo), FadeOut(dup), run_time=1)
        prueba = VGroup(T("8 altas simultáneas, mismo DNI → 1 alta y 7 rechazos", 26, VERDE),
                        T("8 altas simultáneas, DNI distintos → 8 altas con ids distintos", 26, VERDE))
        prueba.arrange(DOWN, aligned_edge=LEFT, buff=0.15).to_edge(DOWN, buff=0.3)
        with self.voz("De hecho, el alta ni siquiera busca primero: inserta, y solo si el índice rechaza el DNI, mira de "
                      "quién es. En las pruebas, ocho altas simultáneas con el mismo DNI dan una alta y siete rechazos. "
                      "Y con DNI distintos, ocho altas con ids distintos: si dos eligen el mismo id, la segunda "
                      "recalcula y reintenta."):
            self.play(FadeOut(VGroup(ev[0], ev[1])), run_time=0.6)
            self.wait(4)
            self.play(FadeIn(prueba[0]), run_time=0.8)
            self.wait(2)
            self.play(FadeIn(prueba[1]), run_time=0.8)
        self.limpiar(enc)

        # Reactivación.
        baja = VGroup(chip("C021", VIOLETA, ancho=1.5, alto=0.6, size=26), T("Ana Paz · DNI 40111222 · activo: false",
                                                                              26, TENUE)).arrange(RIGHT, buff=0.3)
        alta = VGroup(M("alta", 28, AMARILLO), T("Ana Paz · DNI 40111222 · Rosario · PAMI", 26)).arrange(RIGHT, buff=0.3)
        reac = VGroup(chip("C021", VIOLETA, ancho=1.5, alto=0.6, size=26),
                      T("mismo id e historial · datos nuevos · activo: true", 26, VERDE)).arrange(RIGHT, buff=0.3)
        otra = VGroup(M("alta", 28, AMARILLO), T("Otra Persona · DNI 25678901 (de C008)", 26),
                      cruz(30), T("el nombre no coincide", 24, ROJO)).arrange(RIGHT, buff=0.3)
        VGroup(baja, alta, reac, otra).arrange(DOWN, aligned_edge=LEFT, buff=0.5).move_to(DOWN * 0.1)
        with self.voz("Si el DNI es de un cliente dado de baja y el nombre coincide, es la misma persona que vuelve: se "
                      "reactiva con los datos nuevos, y conserva su id y su historial."):
            self.play(FadeIn(baja), run_time=0.8)
            self.play(FadeIn(alta, shift=RIGHT * 0.2), run_time=0.8)
            self.wait(1.5)
            self.play(TransformFromCopy(baja[0], reac[0]), FadeIn(reac[1]), run_time=1)
        with self.voz("Si el nombre no coincide, se rechaza, para no reactivar a otra persona por un DNI mal tipeado."):
            self.play(FadeIn(otra, shift=RIGHT * 0.2), run_time=1)
        self.limpiar(enc)

        # Modificación con concurrencia optimista.
        cod = codigo("""db.clientes.find_one_and_update(
    {"_id": id_cliente, "activo": True,
     "obra_social": leida, "nro_afiliado": leido},   # lo que se validó
    {"$set": cambios})""", size=24).move_to(UP * 1.7)
        with self.voz("La modificación usa control de concurrencia optimista. El update filtra por la cobertura que se "
                      "leyó y se validó."):
            self.play(FadeIn(cod, shift=UP * 0.2), run_time=1)
            self.play(Create(marco_lineas(cod, 2)), run_time=0.8)
        ca, cb = carril("mod A", -0.3), carril("mod B", -1.6)
        a1 = etapa("lee OSDE · OS-1", TEXTO, 20).move_to([-3.8, -0.3, 0])
        b1 = etapa("lee OSDE · OS-1", TEXTO, 20).move_to([-2.2, -1.6, 0])
        a2 = etapa("«Sin cobertura», afiliado null", VERDE, 20).move_to([0.3, -0.3, 0])
        b2 = etapa("cambia el afiliado: filtro no coincide", AMARILLO, 20).move_to([2.5, -1.6, 0])
        b3 = etapa("relee y valida: rechazo", ROJO, 20).move_to([4.0, -2.5, 0])
        with self.voz("Si otra modificación la cambió en el medio, el filtro no encuentra el documento, no escribe "
                      "nada, y se vuelve a leer y a validar. Así nunca queda un cliente sin cobertura con número de "
                      "afiliado."):
            self.play(FadeIn(ca), FadeIn(cb), run_time=0.6)
            for e in (a1, b1, a2, b2):
                self.play(FadeIn(e, scale=0.9), run_time=0.8)
            self.play(FadeIn(b3, scale=0.9), run_time=0.8)
        self.limpiar(enc)

        baja_cod = codigo("""db.clientes.find_one_and_update({"_id": id_cliente, "activo": True},
                                {"$set": {"activo": False}})""", size=24).move_to(UP * 0.3)
        nota = T("una segunda baja no encuentra un cliente activo: se rechaza", 26, TENUE).next_to(baja_cod, DOWN,
                                                                                                  buff=0.5)
        with self.voz("Y la baja es lógica: activo pasa a falso. El filtro exige que esté activo, así que una segunda "
                      "baja se rechaza."):
            self.play(FadeIn(baja_cod), run_time=1)
            self.play(FadeIn(nota), run_time=0.8)
        self.limpiar()
