from manim import *

from estilo import *

AZUL = "#58C4DD"


def codigo(lineas: list[str], tam: float = 22, color: str = TEXTO) -> VGroup:
    """Renglones monoespaciados que conservan la sangría.

    Un puntal al principio fija el margen y otro al final fija la altura del renglón; después se quitan.
    """
    paso = tam / 22 * 0.4
    filas = VGroup()
    for k, linea in enumerate(lineas):
        cuerpo = linea.lstrip(" ")
        sangria = len(linea) - len(cuerpo)
        fila = mono("·" * (sangria + 1) + cuerpo + "|", tam, color)
        fila.move_to([0, -k * paso, 0], aligned_edge=LEFT)
        fila.remove(*fila.submobjects[: sangria + 1], fila.submobjects[-1])
        filas.add(fila)
    return filas


def etapa(nombre: str) -> VGroup:
    rect = RoundedRectangle(corner_radius=0.15, width=1.9, height=0.85, stroke_color=MONGO,
                            fill_color=MONGO, fill_opacity=0.15)
    return VGroup(rect, mono(nombre, 24).move_to(rect))


def doc_chico(color: str, lado: float = 0.32) -> Square:
    return Square(side_length=lado, stroke_color=color, stroke_width=3, fill_color=color, fill_opacity=0.5)


def marco(m: Mobject, color: str, buff: float = 0.2) -> SurroundingRectangle:
    return SurroundingRectangle(m, color=color, buff=buff, corner_radius=0.15)


class Bloque(EscenaBD2):
    def construct(self):
        self.tarjeta("III · Qué resigna cada motor", "MongoDB")
        self.documentos()
        self.embeber()
        self.atomicidad()
        self.agregacion()
        self.distribucion()
        self.ficha()

    def documentos(self):
        encabezado = titulo("Documento y colección")
        ana = codigo([
            "{",
            "  _id: 1,",
            '  nombre: "Ana",',
            "  contacto: {",
            '    mail: "ana@mail.com",',
            '    tel: "4555-0101"',
            "  },",
            '  tags: ["vip", "web"]',
            "}",
        ], 24).move_to(DOWN * 0.3)
        sub = marco(ana[3:7], MONGO, 0.12)
        lista = marco(ana[7], MONGO, 0.12)
        rot_sub = texto("subdocumento", 24, MONGO).next_to(sub, RIGHT, buff=0.3)
        rot_lista = texto("lista", 24, MONGO).next_to(lista, RIGHT, buff=0.3)

        beto = codigo(["{", "  _id: 2,", '  nombre: "Beto",', '  tel: "4555-0202"', "}"], 24)
        acme = codigo(["{", "  _id: 3,", '  empresa: "Acme",', '  cuit: "30-7123-4"', "}"], 24)
        fila = VGroup(ana.copy(), beto, acme).scale(0.75).arrange(RIGHT, buff=0.8, aligned_edge=UP)
        fila.move_to(DOWN * 0.4)
        caja_col = marco(fila, MONGO, 0.4)
        rot_col = texto("clientes", 28, MONGO, BOLD).next_to(caja_col, UP, buff=0.15, aligned_edge=LEFT)

        with self.voiceover(
            text="MongoDB guarda documentos: campos y valores, con <bookmark mark='SUB'/>otros documentos "
            "<bookmark mark='LISTA'/>y listas adentro. "
            "<bookmark mark='COL'/>Los documentos se agrupan en colecciones, "
            "<bookmark mark='DIF'/>y en una misma colección cada uno puede tener campos distintos."
        ):
            self.play(Write(encabezado), FadeIn(ana, shift=UP * 0.2))
            self.wait_until_bookmark("SUB")
            self.play(Create(sub), FadeIn(rot_sub))
            self.wait_until_bookmark("LISTA")
            self.play(Create(lista), FadeIn(rot_lista))
            self.wait_until_bookmark("COL")
            self.play(FadeOut(sub, lista, rot_sub, rot_lista), run_time=0.4)
            self.play(Transform(ana, fila[0]), FadeIn(beto, acme), Create(caja_col), FadeIn(rot_col))
            self.wait_until_bookmark("DIF")
            distintos = VGroup(*ana[3:8], beto[3], *acme[2:4])
            self.play(distintos.animate.set_color(ACENTO))
        self.limpiar()

    def embeber(self):
        encabezado = titulo("Embeber o referenciar")
        lineas_pedido = ["{", "  _id: 7,", '  cliente: "Ana",', "  items: ["]
        embebido = codigo(lineas_pedido + ['    { prod: "yerba" },', '    { prod: "mate" }', "  ]", "}"])
        embebido.next_to(LEFT * 3.4 + UP * 1.9, DOWN, buff=0)
        crecido = codigo(lineas_pedido + ['    { prod: "yerba" },', '    { prod: "mate" },']
                         + ['    { prod: "…" },'] * 2 + ['    { prod: "…" }', "  ]", "}"])
        crecido.move_to(embebido.get_corner(UL), aligned_edge=UL)
        rot_emb = texto("embebido", 26, TENUE).next_to(embebido, UP, buff=0.35)

        referenciado = codigo(["{", "  _id: 7,", '  cliente: "Ana",', "  items: [101, 102]", "}"])
        referenciado.next_to(RIGHT * 3.0 + UP * 1.9, DOWN, buff=0)
        rot_ref = texto("referenciado", 26, TENUE).next_to(referenciado, UP, buff=0.35)
        items = codigo(['{ _id: 101, prod: "yerba" }', '{ _id: 102, prod: "mate" }'])
        items.next_to(referenciado, DOWN, buff=0.9)
        caja_items = marco(items, MONGO, 0.25)
        rot_items = texto("items", 24, MONGO, BOLD).next_to(caja_items, DOWN, buff=0.12, aligned_edge=LEFT)
        x_ids = referenciado[3].get_right()[0] - 0.9
        apunta = Arrow([x_ids, referenciado[3].get_bottom()[1] - 0.05, 0], [x_ids, caja_items.get_top()[1], 0],
                       buff=0, color=MONGO, stroke_width=4)

        marco_emb = marco(embebido, BIEN)
        lectura = texto("1 lectura", 26, BIEN).move_to([embebido.get_x(), -2.7, 0])
        marco_ref = marco(referenciado, TENUE)
        marco_items = marco(VGroup(caja_items, rot_items), TENUE, 0.22)
        lecturas = texto("2 lecturas", 26, MAL).move_to([referenciado.get_x(), -2.7, 0])
        marco_crecido = marco(crecido, MAL)
        tope = mono("máx. 16 MB", 22, MAL).next_to(marco_crecido, DOWN, buff=0.2)
        marco_der = marco(VGroup(referenciado, caja_items, rot_items), BIEN)

        with self.voiceover(
            text="La gran decisión de diseño es embeber o referenciar. "
            "<bookmark mark='EMB'/>Un pedido puede llevar sus ítems adentro, "
            "<bookmark mark='REF'/>o guardar solo identificadores que apuntan a otra colección. "
            "<bookmark mark='ACC'/>Se decide por el acceso: si los ítems siempre se leen con el pedido, embebé, "
            "<bookmark mark='UNA'/>y lo traés todo en una sola lectura. "
            "<bookmark mark='CRE'/>Y por el crecimiento: si la lista crece sin límite, "
            "<bookmark mark='REP'/>o el dato se repetiría en muchos documentos, referenciá."
        ):
            self.play(Write(encabezado))
            self.wait_until_bookmark("EMB")
            self.play(FadeIn(embebido, shift=UP * 0.2), FadeIn(rot_emb))
            self.wait_until_bookmark("REF")
            self.play(FadeIn(referenciado, shift=UP * 0.2), FadeIn(rot_ref))
            self.play(GrowArrow(apunta), FadeIn(items), Create(caja_items), FadeIn(rot_items))
            self.wait_until_bookmark("UNA")
            self.play(Create(marco_emb), FadeIn(lectura))
            self.play(Create(marco_ref), run_time=0.5)
            self.play(Create(marco_items), FadeIn(lecturas), run_time=0.5)
            self.wait_until_bookmark("CRE")
            self.play(FadeOut(lectura, lecturas, marco_ref, marco_items), run_time=0.4)
            self.play(
                ReplacementTransform(embebido[5], crecido[5]),
                ReplacementTransform(embebido[6], crecido[9]),
                ReplacementTransform(embebido[7], crecido[10]),
                LaggedStart(*[FadeIn(f, shift=DOWN * 0.2) for f in crecido[6:9]], lag_ratio=0.3),
                ReplacementTransform(marco_emb, marco_crecido),
                run_time=1.2,
            )
            self.play(FadeIn(tope))
            self.wait_until_bookmark("REP")
            self.play(Create(marco_der))
        self.limpiar()

    def atomicidad(self):
        encabezado = titulo("Atomicidad por documento")
        pedido_nuevo = codigo(["{", "  _id: 7,", '  items: ["yerba", "mate"],', '  estado: "pagado"', "}"], 24)
        pedido_nuevo.move_to(LEFT * 3.4 + DOWN * 0.1)
        pedido = codigo(["{", "  _id: 7,", '  items: ["yerba"],', '  estado: "abierto"', "}"], 24)
        pedido.move_to(pedido_nuevo.get_corner(UL), aligned_edge=UL)
        pedido_nuevo[2:4].set_color(ACENTO)
        borde = marco(pedido_nuevo, MONGO, 0.3)

        titulos = ("Zama", "Rayuela", "Ficciones")
        libros = VGroup(*[codigo([f'{{ titulo: "{t}",', '  editor: "Atlas" }']) for t in titulos])
        libros.arrange(DOWN, buff=0.5, aligned_edge=LEFT).move_to(RIGHT * 3.4 + DOWN * 0.1)
        nuevos = VGroup(*[codigo([f'{{ titulo: "{t}",', '  editor: "Atlas SA" }'], color=ACENTO) for t in titulos])
        for libro, nuevo in zip(libros, nuevos):
            nuevo.move_to(libro.get_corner(UL), aligned_edge=UL)
        y_rotulo = min(borde.get_bottom()[1], libros.get_bottom()[1]) - 0.5
        una = texto("1 escritura", 26, BIEN).move_to([borde.get_x(), y_rotulo, 0])
        tres = texto("3 escrituras", 26, MAL).move_to([libros.get_x(), y_rotulo, 0])

        with self.voiceover(
            text="Embeber tiene otro premio. "
            "<bookmark mark='ATO'/>Una escritura sobre un documento es atómica: el pedido y sus ítems cambian juntos, "
            "o no cambia nada. "
            "<bookmark mark='VARIOS'/>Pero si un dato está copiado en varios documentos, cada copia es una escritura aparte. "
            "<bookmark mark='GRATIS'/>Entre documentos, la atomicidad ya no es gratis."
        ):
            self.play(Write(encabezado), FadeIn(pedido), Create(borde))
            self.wait_until_bookmark("ATO")
            self.play(
                ReplacementTransform(pedido[2], pedido_nuevo[2]),
                ReplacementTransform(pedido[3], pedido_nuevo[3]),
                Indicate(borde, color=ACENTO, scale_factor=1.03),
            )
            self.play(FadeIn(una))
            self.wait_until_bookmark("VARIOS")
            self.play(FadeIn(libros, shift=UP * 0.2))
            self.play(*[Indicate(libro[1], color=ACENTO) for libro in libros], run_time=0.8)
            for k, (libro, nuevo) in enumerate(zip(libros, nuevos)):
                viejos = [l[1] for l in libros[k + 1:]]
                self.play(ReplacementTransform(libro[1], nuevo[1]), *[v.animate.set_color(MAL) for v in viejos],
                          run_time=0.6)
                self.wait(0.3)
            self.wait_until_bookmark("GRATIS")
            self.play(FadeIn(tres))
        self.limpiar()

    def agregacion(self):
        encabezado = titulo("Pipeline de agregación")
        y_etapa, y_docs = 1.4, -0.4
        fuente = texto("pedidos", 26, MONGO, BOLD).move_to([-5.8, y_etapa, 0])
        etapas = VGroup(*[etapa(n) for n in ("$match", "$group", "$sort", "$lookup")])
        for e, x in zip(etapas, (-3.2, -0.6, 2.0, 4.6)):
            e.move_to([x, y_etapa, 0])
        flechas = VGroup(*[
            Arrow(a.get_right(), b.get_left(), buff=0.1, color=TENUE, stroke_width=4)
            for a, b in zip([fuente, *etapas[:3]], etapas)
        ])

        colores = [ACENTO, AZUL, TENUE, ACENTO, AZUL, TENUE]
        entrada = VGroup(*[doc_chico(c) for c in colores]).arrange_in_grid(rows=3, cols=2, buff=0.18)
        entrada.move_to([-5.8, y_docs, 0])
        pasan = [i for i, c in enumerate(colores) if c != TENUE]
        filtrados = VGroup(*[doc_chico(colores[i]) for i in pasan]).arrange_in_grid(rows=2, cols=2, buff=0.18)
        filtrados.move_to([etapas[0].get_x(), y_docs, 0])
        agrupados = VGroup(doc_chico(ACENTO, 0.46), doc_chico(AZUL, 0.46)).arrange(DOWN, buff=0.25)
        agrupados.move_to([etapas[1].get_x(), y_docs, 0])
        ordenados = VGroup(doc_chico(AZUL, 0.46), doc_chico(ACENTO, 0.46)).arrange(DOWN, buff=0.25)
        ordenados.move_to([etapas[2].get_x(), y_docs, 0])
        unidos = ordenados.copy().move_to([etapas[3].get_x() - 0.3, y_docs, 0])

        socios = VGroup(doc_chico(ACENTO, 0.3), doc_chico(AZUL, 0.3)).arrange(RIGHT, buff=0.5)
        caja_socios = marco(socios, MONGO, 0.3).move_to([etapas[3].get_x(), -2.4, 0])
        socios.move_to(caja_socios)
        rot_socios = texto("clientes", 24, MONGO, BOLD).next_to(caja_socios, LEFT, buff=0.25)
        pares = VGroup(*[
            socios[1 - k].copy().next_to(d, RIGHT, buff=0.08) for k, d in enumerate(unidos)
        ])

        with self.voiceover(
            text="Para consultas más complejas, hay un pipeline de agregación: los documentos pasan por etapas. "
            "<bookmark mark='MATCH'/>Match filtra, <bookmark mark='GROUP'/>group agrupa y acumula, "
            "<bookmark mark='SORT'/>sort ordena. "
            "<bookmark mark='LOOKUP'/>Y lookup hace de join: por cada documento, busca sus pares en otra colección. "
            "<bookmark mark='COSTO'/>Es trabajo extra en cada consulta."
        ):
            self.play(Write(encabezado), FadeIn(fuente), FadeIn(entrada))
            self.play(LaggedStart(*[AnimationGroup(GrowArrow(f), FadeIn(e)) for f, e in zip(flechas[:3], etapas[:3])],
                                  lag_ratio=0.3))
            self.wait_until_bookmark("MATCH")
            self.play(
                *[ReplacementTransform(entrada[i].copy(), d) for i, d in zip(pasan, filtrados)],
                *[FadeOut(entrada[i].copy(), shift=RIGHT * 1.6) for i, c in enumerate(colores) if c == TENUE],
                Indicate(etapas[0], color=ACENTO, scale_factor=1.05),
                run_time=0.8,
            )
            self.wait_until_bookmark("GROUP")
            self.play(
                ReplacementTransform(VGroup(filtrados[0].copy(), filtrados[2].copy()), agrupados[0]),
                ReplacementTransform(VGroup(filtrados[1].copy(), filtrados[3].copy()), agrupados[1]),
                Indicate(etapas[1], color=ACENTO, scale_factor=1.05),
                run_time=0.8,
            )
            self.wait_until_bookmark("SORT")
            self.play(
                ReplacementTransform(agrupados[1].copy(), ordenados[0], path_arc=PI / 2),
                ReplacementTransform(agrupados[0].copy(), ordenados[1], path_arc=PI / 2),
                Indicate(etapas[2], color=ACENTO, scale_factor=1.05),
                run_time=0.8,
            )
            self.wait_until_bookmark("LOOKUP")
            self.play(GrowArrow(flechas[3]), FadeIn(etapas[3]), FadeIn(caja_socios, socios, rot_socios))
            self.play(ReplacementTransform(ordenados.copy(), unidos))
            self.play(*[ReplacementTransform(socios[1 - k].copy(), p) for k, p in enumerate(pares)])
            self.wait_until_bookmark("COSTO")
            self.play(Indicate(etapas[3], color=MAL, scale_factor=1.08), Indicate(caja_socios, color=MAL))
        self.limpiar()

    def distribucion(self):
        division = DashedLine(UP * 3.3, DOWN * 3.3, color=TENUE, stroke_width=2)

        cab_rs = texto("Replica set", 34, MONGO, BOLD).move_to([-3.5, 2.9, 0])
        primario = caja("primario", MONGO, 2.3, 0.75, 26).move_to([-3.5, 1.2, 0])
        sec_a = caja("secundario", TENUE, 2.3, 0.75, 26).move_to([-5.0, -0.8, 0])
        sec_b = caja("secundario", TENUE, 2.3, 0.75, 26).move_to([-2.0, -0.8, 0])
        replica = VGroup(*[Arrow(primario.get_bottom(), s.get_top(), buff=0.1, color=MONGO, stroke_width=4)
                           for s in (sec_a, sec_b)])
        escritura = Arrow([-6.4, 1.2, 0], primario.get_left(), buff=0.1, color=ACENTO, stroke_width=4)
        cruz = Cross(primario, stroke_color=MAL, stroke_width=6)
        espera = mono("…", 40, COLOR_CP).next_to(escritura, UP, buff=0.1)
        latido = DashedLine(sec_a.get_right(), sec_b.get_left(), color=TENUE, stroke_width=3)
        nuevo = caja("primario", MONGO, 2.3, 0.75, 26).move_to(sec_a)
        replica_nueva = Arrow(sec_a.get_right(), sec_b.get_left(), buff=0.1, color=MONGO, stroke_width=4)
        disponible = texto("disponibilidad", 30, BIEN).move_to([-3.5, -2.4, 0])
        sello_cp = sello("CP", COLOR_CP).next_to(cab_rs, RIGHT, buff=0.4)

        with self.voiceover(
            text="Para crecer hay dos mecanismos. "
            "<bookmark mark='RS'/>El replica set copia los mismos datos: un primario recibe las escrituras, "
            "y los secundarios lo replican. "
            "<bookmark mark='CAE'/>Si el primario cae, <bookmark mark='ESPERA'/>hay un momento sin escrituras, "
            "<bookmark mark='ELIGE'/>hasta que los secundarios eligen otro. "
            "<bookmark mark='DISP'/>Eso es alta disponibilidad ante una caída. "
            "Pero en esa espera prefiere frenar antes que tener dos versiones del dato. "
            "<bookmark mark='CP'/>Por eso la cátedra lo ubica en CP."
        ):
            self.play(Create(division))
            self.wait_until_bookmark("RS")
            self.play(FadeIn(cab_rs), FadeIn(primario), FadeIn(sec_a), FadeIn(sec_b))
            self.play(GrowArrow(escritura), *[GrowArrow(r) for r in replica])
            self.wait_until_bookmark("CAE")
            self.play(Create(cruz), primario.animate.set_opacity(0.35), FadeOut(replica), run_time=0.6)
            self.wait_until_bookmark("ESPERA")
            self.play(escritura.animate.set_color(COLOR_CP), FadeIn(espera), run_time=0.6)
            self.wait_until_bookmark("ELIGE")
            self.play(Create(latido), run_time=0.5)
            self.play(FadeOut(latido), Transform(sec_a, nuevo), GrowArrow(replica_nueva),
                      FadeOut(escritura, espera))
            self.wait_until_bookmark("DISP")
            self.play(FadeIn(disponible, shift=UP * 0.2))
            self.wait_until_bookmark("CP")
            self.play(FadeIn(sello_cp, scale=1.3))

        cab_sh = texto("Sharding", 34, MONGO, BOLD).move_to([3.5, 2.9, 0])
        shards = VGroup(*[caja(r, MONGO, 1.5, 0.75, 26) for r in ("A–H", "I–P", "Q–Z")])
        shards.arrange(RIGHT, buff=0.3).move_to([3.5, -0.8, 0])
        clave = mono("shard key: apellido", 22, TENUE).next_to(shards, DOWN, buff=0.3)
        router = VGroup(
            RoundedRectangle(corner_radius=0.15, width=2.3, height=0.75, stroke_color=TEXTO,
                             fill_color=TEXTO, fill_opacity=0.1),
            mono("mongos", 26),
        ).move_to([3.5, 1.2, 0])
        rutas = VGroup(*[Arrow(router.get_bottom(), s.get_top(), buff=0.1, color=TENUE, stroke_width=3)
                         for s in shards])
        consulta = mono('"Pérez"', 22, ACENTO).next_to(router, RIGHT, buff=0.25)
        viaje = Dot(router.get_bottom(), color=ACENTO, radius=0.09)
        escala = texto("escalabilidad", 30, BIEN).move_to([3.5, -2.4, 0])

        with self.voiceover(
            text="El sharding, en cambio, divide los datos: "
            "<bookmark mark='SH'/>cada shard guarda una parte, según la shard key. "
            "<bookmark mark='ROUTER'/>Y un router, el mongos, lleva cada consulta a su shard. "
            "<bookmark mark='ESC'/>Eso es escalabilidad horizontal."
        ):
            self.play(FadeIn(cab_sh))
            self.wait_until_bookmark("SH")
            self.play(LaggedStart(*[FadeIn(s, shift=UP * 0.2) for s in shards], lag_ratio=0.2), FadeIn(clave))
            self.wait_until_bookmark("ROUTER")
            self.play(FadeIn(router), *[GrowArrow(r) for r in rutas])
            self.play(FadeIn(consulta, shift=LEFT * 0.2), FadeIn(viaje), run_time=0.5)
            self.play(viaje.animate.move_to(shards[1].get_top()), run_time=0.7)
            self.play(Indicate(shards[1], color=ACENTO), FadeOut(viaje), run_time=0.6)
            self.wait_until_bookmark("ESC")
            self.play(FadeIn(escala, shift=UP * 0.2))
        self.limpiar()

    def ficha(self):
        encabezado = titulo("MongoDB", MONGO)
        ventajas = balance(["Esquema flexible", "Leer un objeto de una vez", "Escala con sharding"],
                           ["Joins baratos", "Consistencia de lo duplicado"])
        casos = cuando(["Datos heterogéneos", "Lo que se lee junto"], ["Muchas relaciones N:M", "Recorrer vínculos"])
        ancho_izq = max(ventajas[0].width, casos[0].width)
        ancho_der = max(ventajas[1].width, casos[1].width)
        x0 = -(ancho_izq + 1.2 + ancho_der) / 2
        for par, y in ((ventajas, 2.1), (casos, -1.15)):
            par[0].shift(RIGHT * (x0 - par[0].get_left()[0]))
            par[1].shift(RIGHT * (x0 + ancho_izq + 1.2 - par[1].get_left()[0]))
            par.shift(UP * (y - par[0][0].get_y()))
        gana, resigna = ventajas
        si, no = casos

        with self.voiceover(
            text="¿Qué gana MongoDB? <bookmark mark='G1'/>Esquema flexible. "
            "<bookmark mark='G2'/>Leer un objeto entero de una vez. "
            "<bookmark mark='G3'/>Y escalar con sharding. "
            "<bookmark mark='R'/>¿Qué resigna? <bookmark mark='R1'/>Joins baratos, "
            "<bookmark mark='R2'/>y la consistencia de lo que duplica."
        ):
            self.play(Write(encabezado), FadeIn(gana[0]))
            for marca, item in zip(("G1", "G2", "G3"), gana[1:]):
                self.wait_until_bookmark(marca)
                self.play(FadeIn(item, shift=RIGHT * 0.2), run_time=0.5)
            self.wait_until_bookmark("R")
            self.play(FadeIn(resigna[0]), run_time=0.5)
            for marca, item in zip(("R1", "R2"), resigna[1:]):
                self.wait_until_bookmark(marca)
                self.play(FadeIn(item, shift=RIGHT * 0.2), run_time=0.5)

        with self.voiceover(
            text="<bookmark mark='S1'/>Usalo para datos heterogéneos, como los archivos XML sin relación entre sí "
            "donde hay que tocar un campo puntual: un caso de final. "
            "<bookmark mark='S2'/>Y para lo que se lee junto. "
            "<bookmark mark='N1'/>Evitalo si dominan las relaciones de muchos a muchos, "
            "<bookmark mark='N2'/>o si la pregunta es recorrer vínculos: eso es un grafo."
        ):
            self.play(FadeIn(si[0]), run_time=0.5)
            self.play(FadeIn(si[1], shift=RIGHT * 0.2), run_time=0.5)
            self.wait_until_bookmark("S2")
            self.play(FadeIn(si[2], shift=RIGHT * 0.2), run_time=0.5)
            self.wait_until_bookmark("N1")
            self.play(FadeIn(no[0]), FadeIn(no[1], shift=RIGHT * 0.2), run_time=0.5)
            self.wait_until_bookmark("N2")
            self.play(FadeIn(no[2], shift=RIGHT * 0.2), run_time=0.5)

        with self.voiceover(
            text="MongoDB resigna joins; ante una partición, prefiere frenar antes que dar un dato viejo. "
            "Cassandra hace la apuesta contraria: sigue respondiendo, aunque el dato pueda estar viejo."
        ):
            self.wait(0.1)
        self.wait(0.5)
        self.limpiar()
