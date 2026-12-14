"""Capítulo 2: modelo de datos en MongoDB y en Redis."""

from datetime import date

from comun import *

DOC_VENTA = """{ _id: "V006",
  id_cliente: "C006",
  id_farmaceutico: "F002",
  id_sucursal: "S001",
  id_receta: "RC003",
  fecha: ISODate("2026-08-01"),
  tipo: "Con receta",
  medio_pago: "Obra social",
  total: 22100,
  estado: "Completada",
  items: [
    { id_detalle: "D007", id_producto: "PRD005",
      cantidad: 3, precio_unit: 5400 },
    { id_detalle: "D008", id_producto: "PRD009",
      cantidad: 1, precio_unit: 5900 } ] }"""


def chip(texto, color, ancho=1.9, alto=0.5, size=22):
    r = RoundedRectangle(width=ancho, height=alto, corner_radius=0.1, stroke_color=color, stroke_width=2,
                         fill_color=apagado(color, 0.2), fill_opacity=1)
    return VGroup(r, M(texto, size, TEXTO).move_to(r))


def caja_redis(clave, tipo, filas, ancho_k=2.3, ancho_v=2.5, size=24, color=REDIS):
    """Clave de Redis con su tipo y su contenido en dos columnas."""
    titulo = VGroup(M(clave, size + 4, color), T(tipo, size - 2, TENUE, slant=ITALIC)).arrange(RIGHT, buff=0.3)
    cuerpo = VGroup()
    for k, v in filas:
        fk = M(k, size, AZUL)
        fv = M(v, size, TEXTO)
        fila = VGroup(fk, fv)
        fk.move_to(ORIGIN, aligned_edge=LEFT)
        fv.move_to(RIGHT * ancho_k, aligned_edge=LEFT)
        cuerpo.add(fila)
    cuerpo.arrange(DOWN, aligned_edge=LEFT, buff=0.16)
    for fila in cuerpo:
        fila[1].set_x(cuerpo.get_left()[0] + ancho_k + fila[1].width / 2)
    marco = RoundedRectangle(width=max(cuerpo.width, titulo.width) + 0.6, height=cuerpo.height + 0.5,
                             corner_radius=0.12, stroke_color=color, stroke_width=2,
                             fill_color=apagado(color, 0.08), fill_opacity=1)
    cuerpo.move_to(marco)
    titulo.next_to(marco, UP, buff=0.15, aligned_edge=LEFT)
    g = VGroup(marco, cuerpo, titulo)
    g.marco, g.cuerpo, g.titulo = marco, cuerpo, titulo
    return g


class ModeloMongo(Escena):
    def construct(self):
        enc = self.titulo_capitulo(2, "Modelo de datos", "MongoDB: qué se embebe y qué se referencia")

        ventas = tabla(["id_venta", "id_cliente", "fecha", "total", "estado"],
                       [["V006", "C006", "2026-08-01", "22100", "Completada"]],
                       [1.7, 1.8, 2.2, 1.4, 2.1], size=24, mono={0, 1, 2, 3, 4})
        detalle = tabla(["id_detalle", "id_venta", "id_producto", "cantidad", "precio_unit"],
                        [["D007", "V006", "PRD005", "3", "5400"], ["D008", "V006", "PRD009", "1", "5900"]],
                        [1.8, 1.7, 2.0, 1.6, 2.0], size=24, mono={0, 1, 2, 3, 4})
        ventas.move_to(UP * 1.6)
        detalle.move_to(DOWN * 1.3)
        et_v = M("ventas.csv", 26, TENUE).next_to(ventas, UP, buff=0.25, aligned_edge=LEFT)
        et_d = M("detalle_ventas.csv", 26, TENUE).next_to(detalle, UP, buff=0.25, aligned_edge=LEFT)
        enlace = VGroup(SurroundingRectangle(ventas.filas[0][0], color=AMARILLO, buff=0.08),
                        SurroundingRectangle(VGroup(detalle.filas[0][1], detalle.filas[1][1]), color=AMARILLO, buff=0.08))
        with self.voz("En los CSV de la cátedra, una venta y su detalle son dos tablas separadas, "
                      "como en un modelo relacional."):
            self.play(FadeIn(et_v), FadeIn(ventas), run_time=1)
            self.play(FadeIn(et_d), FadeIn(detalle), run_time=1)
            self.play(Create(enlace), run_time=1)

        doc = documento(DOC_VENTA, size=18).to_edge(LEFT, buff=0.35).shift(DOWN * 0.35)
        cab = VGroup(*doc.code_lines[:11])
        items = VGroup(*doc.code_lines[11:])
        with self.voz("En MongoDB, los ítems van embebidos dentro de la venta."):
            self.play(FadeOut(VGroup(et_v, et_d, enlace)), run_time=0.5)
            doc.background.set_opacity(0)
            self.add(doc.background)
            self.bring_to_back(doc.background)
            self.play(doc.background.animate.set_fill(opacity=1).set_stroke(opacity=1),
                      ReplacementTransform(ventas, cab), ReplacementTransform(detalle, items), run_time=2.2)
        marco_items = marco_lineas(doc, 10, 15, MONGO)
        self.play(Create(marco_items), run_time=0.6)

        razones = VGroup(
            VGroup(T("1", 34, AMARILLO), T("no existe fuera de su venta:\nrelación «contiene»", 28)),
            VGroup(T("2", 34, AMARILLO), T("siempre se lee con ella;\n$unwind la abre si hace falta", 28)),
            VGroup(T("3", 34, AMARILLO), T("la escritura de un documento\nes atómica", 28)),
        )
        for r in razones:
            r.arrange(RIGHT, buff=0.3, aligned_edge=UP)
        razones.arrange(DOWN, aligned_edge=LEFT, buff=0.5).move_to(RIGHT * 3.7 + UP * 0.6)
        c = cita("Clase 13, p. 5")
        with self.voz("Tres razones. Uno: un ítem no existe fuera de su venta. Es la relación «contiene», "
                      "que la clase recomienda embeber."):
            self.play(FadeIn(razones[0], shift=LEFT * 0.2), FadeIn(c), run_time=0.8)
        with self.voz("Dos: siempre se lee con ella. Las consultas que miran ítems sueltos, como el ranking de "
                      "productos, los abren desde la venta con $unwind."):
            self.play(FadeIn(razones[1], shift=LEFT * 0.2), run_time=0.8)
        with self.voz("Tres, y la más importante para la consigna: la escritura de un documento es atómica. "
                      "La venta, con todos sus ítems, se escribe en una sola operación. "
                      "Nunca queda una cabecera sin su detalle."):
            self.play(FadeIn(razones[2], shift=LEFT * 0.2), run_time=0.8)
            self.play(Indicate(razones[2][1], color=MONGO, scale_factor=1.05), run_time=1.2)
            self.play(doc.background.animate.set_stroke(AMARILLO, 4), run_time=0.6)
            self.play(doc.background.animate.set_stroke(MONGO, 2), run_time=0.6)

        limite = T("¿16 MB por documento?\nuna venta no crece", 28, TENUE).next_to(razones, DOWN, buff=0.6,
                                                                              aligned_edge=LEFT)
        with self.voz("¿Y el límite de 16 MB por documento? No es un problema: una venta no crece después "
                      "de registrarse."):
            self.play(FadeIn(limite, shift=UP * 0.2), FadeOut(c), FadeIn(cita("Clase 13, p. 6")), run_time=0.8)
        self.limpiar(enc)

        # Recetas: referencia en vez de arreglo creciente.
        cli = RoundedRectangle(width=3.2, height=1.2, corner_radius=0.12, stroke_color=MONGO, stroke_width=2,
                               fill_color=apagado(MONGO, 0.1), fill_opacity=1).move_to(LEFT * 3.5 + UP * 1.5)
        cli_t = M("cliente C003", 26).move_to(cli.get_top() + DOWN * 0.35)
        self.play(FadeIn(cli), FadeIn(cli_t), run_time=0.6)
        recetas = VGroup()
        c = cita("Clase 13, pp. 18–20")
        with self.voz("Con las recetas pasa lo contrario. Si las embebiéramos en el cliente, cada receta nueva "
                      "agrandaría su documento: un arreglo que crece sin límite, justo lo que la clase "
                      "recomienda evitar.") as v:
            self.play(FadeIn(c), run_time=0.3)
            for k in range(6):
                ch = chip(f"receta {k + 1}", VIOLETA, ancho=2.6, alto=0.42, size=20)
                alto_nuevo = 1.2 + 0.52 * (k + 1)
                destino = cli.copy().stretch_to_fit_height(alto_nuevo).align_to(cli, UP)
                if k >= 3:
                    destino.set_stroke(ROJO, 3)
                ch.move_to(cli.get_top() + DOWN * (0.85 + 0.52 * k))
                self.play(Transform(cli, destino), FadeIn(ch, shift=DOWN * 0.1), run_time=0.55)
                recetas.add(ch)
            aviso = T("crece sin límite", 30, ROJO).next_to(cli, RIGHT, buff=0.4)
            self.play(FadeIn(aviso), run_time=0.6)

        cli_nuevo = RoundedRectangle(width=3.2, height=1.2, corner_radius=0.12, stroke_color=MONGO, stroke_width=2,
                                     fill_color=apagado(MONGO, 0.1), fill_opacity=1).move_to(LEFT * 3.5 + UP * 1.5)
        coleccion = VGroup(*(chip(f"RC{n}", VIOLETA, ancho=2.4, alto=0.55, size=22) for n in ("002", "006", "007")))
        coleccion.arrange(DOWN, buff=0.35).move_to(RIGHT * 3.0 + DOWN * 0.2)
        et_col = M("recetas", 26, VIOLETA).next_to(coleccion, UP, buff=0.3)
        refs = VGroup(*(Arrow(ch.get_left(), cli_nuevo.get_right(), buff=0.12, color=TENUE, stroke_width=3,
                              max_tip_length_to_length_ratio=0.08) for ch in coleccion))
        et_ref = M("id_cliente", 22, TENUE).next_to(refs[0].get_center(), UP, buff=0.3)
        with self.voz("Por eso las recetas son una colección propia, y cada una referencia a su cliente."):
            self.play(FadeOut(aviso), FadeOut(recetas[3:]), Transform(cli, cli_nuevo),
                      ReplacementTransform(recetas[:3], coleccion), FadeIn(et_col), run_time=1.4)
            self.play(LaggedStart(*(GrowArrow(r) for r in refs), lag_ratio=0.2), FadeIn(et_ref), run_time=1.2)
        self.limpiar(enc)

        # Productos y proveedor.
        def producto(nombre, con_proveedor):
            r = RoundedRectangle(width=3.4, height=1.7 if con_proveedor else 0.9, corner_radius=0.12,
                                 stroke_color=MONGO, stroke_width=2, fill_color=apagado(MONGO, 0.1), fill_opacity=1)
            t = M(nombre, 24).move_to(r.get_top() + DOWN * 0.35)
            g = VGroup(r, t)
            if con_proveedor:
                p = chip("proveedor PRV001", NARANJA, ancho=2.9, alto=0.5, size=20).move_to(r.get_bottom() + UP * 0.45)
                g.add(p)
            return g

        embebidos = VGroup(*(producto(n, True) for n in ("PRD001", "PRD004", "PRD011"))).arrange(RIGHT, buff=0.5)
        embebidos.move_to(DOWN * 0.2)
        with self.voz("Los productos referencian al proveedor. Un proveedor abastece muchos productos, "
                      "y embeberlo repetiría sus datos en cada uno.") as v:
            self.play(LaggedStart(*(FadeIn(p, shift=UP * 0.2) for p in embebidos), lag_ratio=0.2), run_time=1.4)
            self.play(*(p[2][0].animate.set_stroke(ROJO, 4) for p in embebidos), run_time=0.8)
            self.play(*(Wiggle(p[2]) for p in embebidos), run_time=0.8)
            self.wait(max(0.2, v.resto() - 2.6))
            prov = chip("proveedor PRV001", NARANJA, ancho=3.2, alto=0.65, size=24).move_to(UP * 2.2)
            sueltos = VGroup(*(producto(n, False) for n in ("PRD001", "PRD004", "PRD011"))).arrange(RIGHT, buff=0.5)
            sueltos.move_to(DOWN * 0.6)
            flechas_p = VGroup(*(Arrow(p.get_top(), prov.get_bottom(), buff=0.12, color=TENUE, stroke_width=3,
                                       max_tip_length_to_length_ratio=0.1) for p in sueltos))
            self.play(ReplacementTransform(VGroup(*(p[2] for p in embebidos)), prov),
                      ReplacementTransform(VGroup(*(VGroup(p[0], p[1]) for p in embebidos)), sueltos), run_time=1.4)
            self.play(LaggedStart(*(GrowArrow(f) for f in flechas_p), lag_ratio=0.2), run_time=1)
        self.add(M("id_proveedor", 22, TENUE).next_to(flechas_p[1], RIGHT, buff=0.15).shift(UP * 0.1))
        self.wait(2)
        self.limpiar(enc)

        # La sucursal copiada en la venta.
        doc = documento(DOC_VENTA, size=18).to_edge(LEFT, buff=0.35).shift(DOWN * 0.35)
        self.play(FadeIn(doc), run_time=0.8)
        marco_s = marco_lineas(doc, 3)
        farm = chip("farmacéutico F002", AZUL, ancho=3.4, alto=0.6, size=22).move_to(RIGHT * 3.2 + UP * 1.6)
        suc = chip("sucursal S001", AZUL, ancho=3.4, alto=0.6, size=22).move_to(RIGHT * 3.2 + UP * 0.3)
        f1 = Arrow(farm.get_bottom(), suc.get_top(), buff=0.1, color=TENUE, stroke_width=3)
        copia = DashedLine(suc.get_left(), marco_s.get_right(), color=AMARILLO, stroke_width=3)
        expl = VGroup(T("copia al momento de vender:", 26, AMARILLO),
                      T("ahí se descuenta el stock,", 26),
                      T("y no cambia si el farmacéutico", 26),
                      T("se muda de sucursal después", 26)).arrange(DOWN, aligned_edge=LEFT, buff=0.12)
        expl.move_to(RIGHT * 3.6 + DOWN * 1.6)
        with self.voz("Un detalle que conviene saber explicar: la venta guarda una copia de la sucursal del "
                      "farmacéutico al momento de vender. Es la sucursal donde se descuenta el stock, y no cambia "
                      "si el farmacéutico se muda después."):
            self.play(Create(marco_s), run_time=0.8)
            self.play(FadeIn(farm), GrowArrow(f1), FadeIn(suc), run_time=1.2)
            self.play(Create(copia), run_time=1)
            self.play(FadeIn(expl, shift=UP * 0.2), run_time=1)
        self.limpiar(enc)

        filas = [
            ["ventas", "{id_cliente, fecha}", "historial y ventas de un cliente"],
            ["ventas", "{id_farmaceutico, fecha}", "ventas de un farmacéutico por período"],
            ["ventas", "{fecha}  ·  {estado}", "períodos y estados"],
            ["ventas", "único items.id_detalle", "id de ítem irrepetible"],
            ["recetas", "{tipo, estado, proxima_dispensa}", "recetas atrasadas (consulta 6)"],
            ["clientes", "único dni", "DNI único (consulta 13)"],
            ["farmaceuticos", "único matricula", "matrícula única"],
        ]
        t = tabla(["colección", "índice", "para qué"], filas, [2.6, 5.4, 5.0], size=24, mono={0, 1})
        t.move_to(DOWN * 0.3)
        with self.voz("Los índices siguen a las consultas: por cliente y fecha, por farmacéutico y fecha, por fecha "
                      "y por estado.") as v:
            self.play(FadeIn(t.enc), Create(t.lineas), run_time=0.6)
            self.play(LaggedStart(*(FadeIn(f, shift=UP * 0.1) for f in t.filas[:5]), lag_ratio=0.25), run_time=2.5)
        with self.voz("Y los índices únicos garantizan DNI, matrícula e id de ítem, incluso con escrituras "
                      "simultáneas."):
            self.play(LaggedStart(*(FadeIn(f, shift=UP * 0.1) for f in t.filas[5:]), lag_ratio=0.3), run_time=1)
            self.play(*(t.filas[i][1].animate.set_color(AMARILLO) for i in (3, 5, 6)), run_time=0.8)
        self.limpiar(enc)

        conv = VGroup(
            VGroup(M("_id", 30, AZUL), T("el id del CSV:  C001, V001, PRD001…", 30)),
            VGroup(M("fecha", 30, AZUL), T("Date a las 00:00 UTC del día; «hoy» en hora argentina", 30)),
            VGroup(M("total", 30, AZUL), T("importes enteros, en pesos", 30)),
            VGroup(M("activo", 30, AZUL), T("bajas lógicas: nada se borra", 30)),
        )
        for f in conv:
            f.arrange(RIGHT, buff=0.4)
        conv.arrange(DOWN, aligned_edge=LEFT, buff=0.45).move_to(DOWN * 0.2)
        with self.voz("Y las convenciones: el id de cada CSV es el _id del documento; las fechas, un Date a las cero "
                      "horas UTC del día; los importes, enteros en pesos; y las bajas, siempre lógicas: "
                      "nada se borra."):
            self.play(LaggedStart(*(FadeIn(f, shift=RIGHT * 0.2) for f in conv), lag_ratio=0.6), run_time=5)
        self.limpiar()


class ModeloRedis(Escena):
    def construct(self):
        enc = self.encabezado("2 · Modelo de datos", animar=False)
        sub = T("Redis: el stock por lote", 40, AMARILLO).next_to(enc, DOWN, buff=0.3).to_edge(LEFT, buff=0.6)
        self.play(FadeIn(enc), FadeIn(sub), run_time=0.8)

        lote = caja_redis("lote:L005", "hash", [("id_producto", "PRD003"), ("id_sucursal", "S001"),
                                                ("nro_lote", "L-2506A"), ("unidades", "40"),
                                                ("vencimiento", "2026-11-30")])
        lote.move_to(DOWN * 0.3)
        with self.voz("En Redis, cada lote es un hash: producto, sucursal, número de lote, unidades y vencimiento."):
            self.play(FadeIn(lote, shift=UP * 0.2), run_time=1)
        muchos = VGroup(*(caja_redis(f"lote:L0{n:02d}", "hash", [("unidades", "…")], size=18) for n in range(1, 13)))
        muchos.arrange_in_grid(rows=3, cols=4, buff=(0.4, 0.55)).scale(0.8).move_to(DOWN * 0.4)
        with self.voz("Pero con los hashes solos, encontrar qué lotes usar obligaría a recorrerlos todos. "
                      "Por eso hay dos sorted sets que funcionan como índices."):
            self.play(ReplacementTransform(lote, muchos[4]), FadeIn(VGroup(*muchos[:4], *muchos[5:])), run_time=1.2)
            self.play(LaggedStart(*(Indicate(m, color=AMARILLO, scale_factor=1.05) for m in muchos), lag_ratio=0.08),
                      run_time=2)
        self.play(FadeOut(muchos), FadeOut(sub), run_time=0.6)

        zset = caja_redis("stock:S001:PRD001", "sorted set", [("L019", "20260831"), ("L020", "20261220"),
                                                               ("L001", "20270831")], ancho_k=1.6)
        zset_g = zset.move_to(UP * 0.6)
        with self.voz("El primero es stock, sucursal, producto. Sus miembros son los ids de lote, y el score es el "
                      "vencimiento, escrito como un entero: año, mes y día."):
            self.play(FadeIn(zset_g, shift=UP * 0.2), run_time=1)
            self.play(Circumscribe(VGroup(*(f[1] for f in zset.cuerpo)), color=AMARILLO), run_time=1.5)
        self.play(zset_g.animate.scale(0.75).to_corner(UR, buff=0.5).shift(DOWN * 0.3), run_time=0.8)

        # Línea de tiempo con los lotes.
        inicio, fin = date(2026, 8, 1), date(2027, 10, 1)
        x0, x1, y = -6.2, 6.2, -1.0

        def x_de(d):
            return x0 + (x1 - x0) * (d - inicio).days / (fin - inicio).days

        eje = Line([x0, y, 0], [x1, y, 0], color=TENUE, stroke_width=2)
        marcas = VGroup()
        for anio, mes in [(2026, 9), (2026, 11), (2027, 1), (2027, 3), (2027, 5), (2027, 7), (2027, 9)]:
            d = date(anio, mes, 1)
            tick = Line([x_de(d), y - 0.08, 0], [x_de(d), y + 0.08, 0], color=TENUE, stroke_width=2)
            nombre = ["ene", "feb", "mar", "abr", "may", "jun", "jul", "ago", "sep", "oct", "nov", "dic"][mes - 1]
            marcas.add(tick, T(f"{nombre} {anio % 100}", 20, TENUE).next_to(tick, DOWN, buff=0.12))
        lotes = [("L019", date(2026, 8, 31), "20260831"), ("L020", date(2026, 12, 20), "20261220"),
                 ("L001", date(2027, 8, 31), "20270831")]
        puntos = VGroup()
        for nombre, d, score in lotes:
            p = Dot([x_de(d), y, 0], radius=0.11, color=REDIS)
            etq = M(nombre, 24).next_to(p, UP, buff=0.2)
            sc = M(score, 20, TENUE).next_to(etq, UP, buff=0.08)
            puntos.add(VGroup(p, etq, sc))
        hoy_x = x_de(date(2026, 11, 15))
        hoy = VGroup(DashedLine([hoy_x, y - 0.7, 0], [hoy_x, y + 1.5, 0], color=AMARILLO, stroke_width=3),
                     M("hoy = 20261115", 22, AMARILLO))
        hoy[1].next_to(hoy[0], UP, buff=0.1)
        with self.voz("¿Por qué un entero? Porque el score de un sorted set es un número, y año-mes-día como entero "
                      "respeta el orden de las fechas. El 15 de noviembre de 2026 es "
                      "{20261115|veinte veintiséis, once, quince}, y es menor que el 20 de diciembre: "
                      "{20261220|veinte veintiséis, doce, veinte}."):
            self.play(Create(eje), FadeIn(marcas), run_time=1)
            self.play(LaggedStart(*(FadeIn(p, shift=DOWN * 0.2) for p in puntos), lag_ratio=0.3), run_time=1.5)
            self.wait(2.5)
            self.play(FadeIn(hoy), run_time=1)
            self.play(Indicate(puntos[1][2], color=AMARILLO), run_time=1)

        comando = M("ZRANGEBYSCORE stock:S001:PRD001 20261115 +inf", 28, AMARILLO).move_to(DOWN * 2.6)
        banda = Rectangle(width=x1 - hoy_x, height=0.5, stroke_width=0, fill_color=AMARILLO, fill_opacity=0.15)
        banda.move_to([(hoy_x + x1) / 2, y, 0])
        flecha_inf = Arrow([x1 - 0.4, y, 0], [x1 + 0.5, y, 0], buff=0, color=AMARILLO, stroke_width=4)
        with self.voz("Con eso, FEFO, primero el que vence primero, es una sola llamada: ZRANGEBYSCORE desde hoy "
                      "hasta más infinito."):
            self.play(Write(comando), run_time=1.6)
            self.play(FadeIn(banda), GrowArrow(flecha_inf), run_time=1)
        ordenes = VGroup(*(VGroup(Circle(0.2, color=AMARILLO, stroke_width=2), T(str(i), 22, AMARILLO))
                           for i in (1, 2)))
        for o in ordenes:
            o[1].move_to(o[0])
        ordenes[0].next_to(puntos[1][0], DOWN, buff=0.45)
        ordenes[1].next_to(puntos[2][0], DOWN, buff=0.45)
        vencido = T("vencido", 22, ROJO).next_to(puntos[0][0], DOWN, buff=0.45)
        with self.voz("Los vencidos quedan afuera por el rango, y los vigentes salen ya ordenados por vencimiento. "
                      "La aplicación no ordena ni filtra nada."):
            self.play(puntos[0].animate.set_opacity(0.3), FadeIn(vencido), run_time=1)
            self.play(LaggedStart(*(FadeIn(o, scale=1.4) for o in ordenes), lag_ratio=0.4), run_time=1.2)
        c = cita("Clase 18, pp. 14–15")
        self.add(c)
        self.wait(0.5)
        self.limpiar(enc)

        # lotes:unidades
        u0, u1, yu = -6.0, 6.0, -0.4

        def x_u(n):
            return u0 + (u1 - u0) * n / 130

        eje_u = Line([u0, yu, 0], [u1, yu, 0], color=TENUE, stroke_width=2)
        ticks = VGroup()
        for n in range(0, 131, 10):
            tk = Line([x_u(n), yu - 0.08, 0], [x_u(n), yu + 0.08, 0], color=TENUE, stroke_width=2)
            ticks.add(tk)
            if n % 20 == 0 or n == 50:
                ticks.add(T(str(n), 20, TENUE).next_to(tk, DOWN, buff=0.12))
        datos = [("L021", 0), ("L028", 8), ("L026", 10), ("L010", 12), ("L018", 15), ("L033", 15), ("L019", 25),
                 ("L020", 30), ("L005", 40), ("L030", 49), ("L031", 50), ("L009", 60), ("L015", 100), ("L001", 120)]
        pts = VGroup()
        ocupados = {}
        for nombre, n in datos:
            nivel = ocupados.get(n, 0)
            ocupados[n] = nivel + 1
            p = Dot([x_u(n), yu + 0.32 + 0.3 * nivel, 0], radius=0.09, color=REDIS)
            pts.add(VGroup(p))
        titulo_u = VGroup(M("lotes:unidades", 32, REDIS), T("sorted set · score = unidades", 24, TENUE, slant=ITALIC))
        titulo_u.arrange(RIGHT, buff=0.4).move_to(UP * 2.3)
        cmd_u = M("ZRANGEBYSCORE lotes:unidades -inf (50", 28, AMARILLO).move_to(DOWN * 2.2)
        umbral = DashedLine([x_u(50), yu - 0.4, 0], [x_u(50), yu + 1.6, 0], color=AMARILLO, stroke_width=3)
        with self.voz("El segundo sorted set, lotes:unidades, tiene como score las unidades de cada lote."):
            self.play(FadeIn(titulo_u), Create(eje_u), FadeIn(ticks), run_time=1)
            self.play(LaggedStart(*(FadeIn(p, scale=1.5) for p in pts), lag_ratio=0.08), run_time=1.5)
        with self.voz("La consulta 8, lotes con menos de 50 unidades, es un rango con el borde abierto: de menos "
                      "infinito hasta paréntesis 50."):
            self.play(Write(cmd_u), run_time=1.5)
            self.play(Create(umbral), run_time=0.8)
            self.play(*(p.animate.set_color(AMARILLO) for (nombre, n), p in zip(datos, pts) if n < 50), run_time=1)
        l030 = pts[[d[0] for d in datos].index("L030")]
        l031 = pts[[d[0] for d in datos].index("L031")]
        e30 = M("L030: 49", 22, AMARILLO).next_to(l030, UP + LEFT, buff=0.15)
        e31 = M("L031: 50", 22, TENUE).next_to(l031, UP + RIGHT, buff=0.15)
        with self.voz("Un lote con 49 unidades entra; uno con 50, no."):
            self.play(FadeIn(e30), Indicate(l030, color=AMARILLO, scale_factor=2), run_time=1)
            self.play(FadeIn(e31), run_time=0.8)
        self.limpiar(enc)

        desc = caja_redis("ventas:descontadas", "set", [("V001", "V002  V003  …  V029")], ancho_k=1.0)
        reparto = caja_redis("descuento:V030", "hash", [("L033", "15"), ("L005", "5"), ("L020", "30"), ("L001", "5")],
                             ancho_k=1.3, ancho_v=0.8)
        VGroup(desc, reparto).arrange(RIGHT, buff=1.2, aligned_edge=UP).move_to(UP * 0.6)
        n1 = T("qué ventas ya descontaron:\nno se descuenta dos veces", 24, TENUE).next_to(desc, DOWN, buff=0.4)
        n2 = T("cuánto se tomó de cada lote:\nse puede devolver exacto", 24, TENUE).next_to(reparto, DOWN, buff=0.4)
        with self.voz("Y dos claves más sostienen la consistencia. ventas:descontadas, un set con las ventas que ya "
                      "descontaron stock. Y descuento de cada venta, un hash con cuántas unidades se tomaron de cada "
                      "lote. Sirven para no descontar dos veces, y para poder devolver el stock exacto."):
            self.play(FadeIn(desc, shift=UP * 0.2), run_time=0.8)
            self.wait(2.5)
            self.play(FadeIn(reparto, shift=UP * 0.2), run_time=0.8)
            self.wait(2.5)
            self.play(FadeIn(n1), run_time=0.6)
            self.play(FadeIn(n2), run_time=0.6)
        self.limpiar(enc)

        # Mapa de claves.
        k_lote = caja_redis("lote:{id_lote}", "hash", [("unidades", "40"), ("vencimiento", "2026-11-30")],
                            size=22, ancho_k=1.9)
        k_stock = VGroup(M("stock:{sucursal}:{producto}", 24, REDIS), T("score = vencimiento", 20, TENUE))
        k_unid = VGroup(M("lotes:unidades", 24, REDIS), T("score = unidades", 20, TENUE))
        k_desc = VGroup(M("descuento:{id_venta}", 24, REDIS), T("id_lote → unidades", 20, TENUE))
        for k in (k_stock, k_unid, k_desc):
            k.arrange(DOWN, buff=0.1)
        k_lote.move_to(DOWN * 0.3)
        k_stock.move_to(LEFT * 4.5 + UP * 1.6)
        k_unid.move_to(RIGHT * 4.5 + UP * 1.6)
        k_desc.move_to(LEFT * 3.6 + DOWN * 2.3)
        flechas = VGroup(
            flecha(k_stock.get_bottom(), k_lote.marco.get_left() + UP * 0.2, color=TENUE),
            flecha(k_unid.get_bottom(), k_lote.marco.get_right() + UP * 0.2, color=TENUE),
            flecha(k_desc.get_right(), k_lote.marco.get_bottom() + LEFT * 0.4, color=TENUE),
        )
        scripts = T("las unidades solo cambian en dos scripts Lua: descontar y reponer", 28, AMARILLO)
        scripts.to_edge(DOWN, buff=0.35)
        with self.voz("Una regla de implementación: las unidades solo cambian dentro de dos scripts Lua, descontar "
                      "y reponer. Cada uno actualiza el hash del lote y el índice de unidades en la misma operación "
                      "atómica."):
            self.play(FadeIn(k_lote), run_time=0.8)
            self.play(LaggedStart(FadeIn(k_stock), FadeIn(k_unid), FadeIn(k_desc), lag_ratio=0.3), run_time=1.2)
            self.play(LaggedStart(*(GrowArrow(f) for f in flechas), lag_ratio=0.3), run_time=1.2)
            self.play(Write(scripts), run_time=1.5)
        with self.voz("Así ningún lote queda negativo, ni el hash y el índice desincronizados. "
                      "Y un lote en cero no se borra."):
            self.play(Indicate(k_lote.cuerpo[0], color=AMARILLO), Indicate(k_unid, color=AMARILLO), run_time=1.5)
        self.limpiar()
