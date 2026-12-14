"""Capítulo 6: consultas 14 y 15, todo o nada entre MongoDB y Redis."""

from comun import *

LUA = """if redis.call('SISMEMBER', descontadas, id_venta) == 1 then
  return 'ya_descontada' end
local plan, faltantes = {}, {}
for i = 4, #KEYS do                        -- 1.ª pasada: planificar
  local restante = tonumber(ARGV[i - 1])
  local lotes = redis.call('ZRANGEBYSCORE', KEYS[i], hoy, '+inf')
  for _, id in ipairs(lotes) do
    if restante == 0 then break end
    local hay = tonumber(redis.call('HGET', 'lote:' .. id, 'unidades'))
    local toma = math.min(hay, restante)
    if toma > 0 then
      table.insert(plan, {id = id, toma = toma})
      restante = restante - toma
    end
  end
  if restante > 0 then table.insert(faltantes, KEYS[i]) end
end
if #faltantes > 0 then return 'insuficiente' end   -- nada escrito
for _, p in ipairs(plan) do                -- 2.ª pasada: aplicar
  local quedan = redis.call('HINCRBY', 'lote:' .. p.id, 'unidades', -p.toma)
  redis.call('ZADD', por_unidades, quedan, p.id)
  redis.call('HSET', descuento, p.id, p.toma)
end
redis.call('SADD', descontadas, id_venta)"""


def etiqueta(texto, color=TEXTO, size=22):
    t = M(texto, size, TEXTO)
    r = RoundedRectangle(width=t.width + 0.35, height=0.5, corner_radius=0.1, stroke_color=color, stroke_width=2,
                         fill_color=apagado(color, 0.15), fill_opacity=1)
    return VGroup(r, t.move_to(r))


class Problema(Escena):
    def construct(self):
        enc = self.titulo_capitulo(6, "Venta y stock", "consultas 14 y 15: todo o nada entre dos motores")
        q14 = etiqueta("q14: registra una venta «Completada»", MONGO, 28).move_to(UP * 1.5 + LEFT * 2.5)
        q15 = etiqueta("q15: descuenta su stock por FEFO", REDIS, 28).move_to(UP * 0.4 + RIGHT * 2.5)
        regla = T("si falla el stock, no puede quedar ni la venta ni la receta modificada", 30, AMARILLO)
        regla.move_to(DOWN * 1.4)
        with self.voz("Llegamos al corazón del trabajo. La consulta 14 registra una venta completada; la 15 descuenta su "
                      "stock por FEFO. La consigna pide que funcionen integradas: si falla el stock, no puede quedar "
                      "ni la venta ni la receta modificada."):
            self.play(FadeIn(q14, shift=RIGHT * 0.3), run_time=0.8)
            self.wait(1.5)
            self.play(FadeIn(q15, shift=LEFT * 0.3), run_time=0.8)
            self.wait(2.5)
            self.play(Write(regla), run_time=1.8)
        self.limpiar(enc)

        def columna(titulo, color, filas, x):
            t = T(titulo, 34, color)
            items = VGroup()
            for marca, texto, ref in filas:
                m = tilde(26) if marca else cruz(26)
                tx = T(texto, 24)
                fila = VGroup(m, tx).arrange(RIGHT, buff=0.2)
                if ref:
                    fila.add(T(ref, 18, TENUE, slant=ITALIC).next_to(tx, DOWN, buff=0.06, aligned_edge=LEFT))
                items.add(fila)
            items.arrange(DOWN, aligned_edge=LEFT, buff=0.32)
            g = VGroup(t, items).arrange(DOWN, aligned_edge=LEFT, buff=0.4).move_to([x, -0.2, 0])
            return g

        cm = columna("MongoDB", MONGO, [(True, "escritura de un documento: atómica", "Clase 13, p. 5"),
                                        (True, "transacciones de varios documentos", "en replica set · complemento: manual"),
                                        (True, "índices únicos", "Clase 14, pp. 28–29")], -3.6)
        cr = columna("Redis", REDIS, [(True, "un script Lua es atómico", "Clase 17, p. 31"),
                                      (False, "MULTI: sin rollback", "Clase 17, p. 12"),
                                      (True, "AOF always: cada escritura a disco", "Clase 17, p. 21 · complemento")], 3.4)
        with self.voz("Primero, las garantías con las que contamos. MongoDB: la escritura de un documento es atómica; "
                      "en un replica set hay transacciones de varios documentos; y los índices únicos."):
            self.play(FadeIn(cm[0]), run_time=0.5)
            self.play(LaggedStart(*(FadeIn(f, shift=RIGHT * 0.2) for f in cm[1]), lag_ratio=0.6), run_time=4)
        with self.voz("Redis: un script Lua es atómico; MULTI agrupa comandos, pero no tiene rollback; y el AOF con "
                      "fsync en cada escritura hace durable cada descuento."):
            self.play(FadeIn(cr[0]), run_time=0.5)
            self.play(LaggedStart(*(FadeIn(f, shift=RIGHT * 0.2) for f in cr[1]), lag_ratio=0.6), run_time=4)
        linea = DashedLine(cm[0].get_right() + RIGHT * 0.4, cr[0].get_left() + LEFT * 0.4, color=ROJO, stroke_width=4)
        puente = VGroup(linea, cruz(44).move_to(linea))
        et = T("ninguna transacción abarca a los dos", 24, ROJO).next_to(linea, UP, buff=0.25)
        with self.voz("Lo que no existe es una transacción que abarque a los dos motores."):
            self.play(Create(puente[0]), FadeIn(puente[1], scale=1.5), FadeIn(et), run_time=1.2)
        self.limpiar(enc)

        pilares = VGroup(*(VGroup(T(n, 40, AMARILLO), T(d, 26, TEXTO)).arrange(DOWN, buff=0.3) for n, d in [
            ("orden", "qué va primero"), ("atomicidad local", "qué es indivisible\nen cada motor"),
            ("compensación", "qué se deshace\nsi algo falla")]))
        pilares.arrange(RIGHT, buff=1.4).move_to(DOWN * 0.2)
        cajas = VGroup(*(caja(p, AMARILLO, buff=0.4, relleno=0.05) for p in pilares))
        titulo = T("el todo o nada sale del diseño", 36).next_to(pilares, UP, buff=0.9)
        with self.voz("Entonces, el todo o nada tiene que salir del diseño: en qué orden van las operaciones, qué "
                      "operación es indivisible en cada motor, y qué se compensa si algo falla."):
            self.play(FadeIn(titulo), run_time=0.8)
            for p, c in zip(pilares, cajas):
                self.play(FadeIn(c), FadeIn(p, shift=UP * 0.2), run_time=0.9)
                self.wait(0.6)
        with self.voz("Vamos de adentro hacia afuera: primero el script de Redis, y después la orquestación."):
            self.play(Indicate(pilares[1], color=AMARILLO), run_time=1.2)
        self.limpiar()


class ScriptLua(Escena):
    def construct(self):
        enc = self.encabezado("6 · Venta y stock", animar=False)
        self.add(enc)
        venta = etiqueta("venta en S001:  PRD003 × 20  ·  PRD001 × 35", MONGO, 26).next_to(enc, DOWN, buff=0.35)
        venta.to_edge(LEFT, buff=0.6)
        with self.voz("La venta de ejemplo: en la sucursal S001, 20 unidades del producto 3 y 35 del producto 1."):
            self.play(FadeIn(venta, shift=DOWN * 0.2), run_time=1)

        esc = 0.025
        g3 = VGroup(lote_visual("L033", "2026-11-20", 15, esc), lote_visual("L005", "2026-11-30", 40, esc),
                    lote_visual("L015", "2027-06-30", 100, esc))
        g1 = VGroup(lote_visual("L019", "2026-08-31", 25, esc, vencido=True), lote_visual("L020", "2026-12-20", 30, esc),
                    lote_visual("L001", "2027-08-31", 120, esc))
        x_izq = -6.4
        for grupo, y in ((g3, 1.15), (g1, -1.55)):
            for k, l in enumerate(grupo):
                l.move_to([0, y - k * 0.55, 0]).set_x(x_izq + l.width / 2)
                l.shift(RIGHT * (x_izq - l.nombre.get_left()[0]))
        h3 = VGroup(M("stock:S001:PRD003", 24, REDIS), T("pide 20", 24, AMARILLO)).arrange(RIGHT, buff=0.4)
        h1 = VGroup(M("stock:S001:PRD001", 24, REDIS), T("pide 35", 24, AMARILLO)).arrange(RIGHT, buff=0.4)
        h3.next_to(g3, UP, buff=0.25).align_to(g3, LEFT)
        h1.next_to(g1, UP, buff=0.25).align_to(g1, LEFT)
        hoy = M("hoy = 2026-11-15", 24, AMARILLO).to_edge(RIGHT, buff=0.6).match_y(venta)
        with self.voz("Estos son sus lotes en la sucursal, ordenados por vencimiento. Hoy es 15 de noviembre de 2026."):
            self.play(FadeIn(h3), LaggedStart(*(FadeIn(l, shift=RIGHT * 0.2) for l in g3), lag_ratio=0.2),
                      FadeIn(h1), LaggedStart(*(FadeIn(l, shift=RIGHT * 0.2) for l in g1), lag_ratio=0.2), run_time=2)
            self.play(FadeIn(hoy), run_time=0.6)

        # Panel del plan.
        panel = RoundedRectangle(width=4.6, height=4.6, corner_radius=0.15, stroke_color=AMARILLO, stroke_width=2,
                                 fill_color=apagado(AMARILLO, 0.05), fill_opacity=1).move_to(RIGHT * 4.4 + DOWN * 0.55)
        t_panel = T("plan · 1.ª pasada", 28, AMARILLO).next_to(panel.get_top(), DOWN, buff=0.25)
        nada = T("todavía no se escribe nada", 22, TENUE).next_to(t_panel, DOWN, buff=0.12)
        with self.voz("El script trabaja en dos pasadas. La primera arma el plan FEFO de todos los productos, sin "
                      "escribir nada."):
            self.play(FadeIn(panel), FadeIn(t_panel), run_time=0.8)
            self.play(FadeIn(nada), run_time=0.6)

        filas_plan = VGroup()

        def agregar_plan(texto, color=TEXTO):
            f = M(texto, 26, color)
            if len(filas_plan):
                f.next_to(filas_plan[-1], DOWN, buff=0.18, aligned_edge=LEFT)
            else:
                f.next_to(nada, DOWN, buff=0.35).align_to(panel, LEFT).shift(RIGHT * 0.5)
            filas_plan.add(f)
            return f

        def tomar(l, n):
            """Rectángulo amarillo sobre la porción de la barra que se toma."""
            ancho = n * l.escala
            r = Rectangle(width=ancho, height=0.42, stroke_color=AMARILLO, stroke_width=2.5, fill_color=AMARILLO,
                          fill_opacity=0.35)
            r.move_to(l.barra.get_right(), aligned_edge=RIGHT)
            return r

        puntero = Triangle(color=AMARILLO, fill_opacity=1).scale(0.12).rotate(-PI / 2)
        tomas = VGroup()
        with self.voz("Para el producto 3 se piden 20. ZRANGEBYSCORE desde hoy trae sus lotes vigentes, en orden. "
                      "L033 tiene 15: los toma todos. Faltan 5, y los toma de L005. Al tercer lote ni siquiera lo mira."):
            puntero.next_to(g3[0], LEFT, buff=0.1)
            self.play(FadeIn(puntero), Indicate(h3[0], color=AMARILLO), run_time=1.2)
            self.wait(1.6)
            t = tomar(g3[0], 15)
            self.play(FadeIn(t), FadeIn(agregar_plan("L033  −15")), run_time=0.8)
            tomas.add(t)
            self.wait(0.6)
            self.play(puntero.animate.next_to(g3[1], LEFT, buff=0.1), run_time=0.5)
            t = tomar(g3[1], 5)
            self.play(FadeIn(t), FadeIn(agregar_plan("L005   −5")), run_time=0.8)
            tomas.add(t)
            self.play(g3[2].animate.set_opacity(0.35), run_time=0.6)
        with self.voz("Para el producto 1 se piden 35. L019 está vencido: el rango desde hoy directamente no lo "
                      "devuelve. L020 aporta 30, y L001 los 5 que faltan."):
            self.play(g3[2].animate.set_opacity(1), puntero.animate.next_to(g1[0], LEFT, buff=0.1), run_time=0.6)
            self.wait(1.4)
            self.play(Indicate(g1[0].fecha, color=ROJO), run_time=1)
            self.play(puntero.animate.next_to(g1[1], LEFT, buff=0.1), run_time=0.5)
            t = tomar(g1[1], 30)
            self.play(FadeIn(t), FadeIn(agregar_plan("L020  −30")), run_time=0.8)
            tomas.add(t)
            self.play(puntero.animate.next_to(g1[2], LEFT, buff=0.1), run_time=0.5)
            t = tomar(g1[2], 5)
            self.play(FadeIn(t), FadeIn(agregar_plan("L001   −5")), run_time=0.8)
            tomas.add(t)

        t2 = T("2.ª pasada: aplicar", 28, VERDE).move_to(t_panel)
        registro = VGroup(M("descuento:V030 ← plan", 19, VERDE), M("ventas:descontadas += V030", 19, VERDE))
        registro.arrange(DOWN, aligned_edge=LEFT, buff=0.15).next_to(filas_plan, DOWN, buff=0.45, aligned_edge=LEFT)
        nuevos = [(g3[0], 0), (g3[1], 35), (g1[1], 0), (g1[2], 115)]
        with self.voz("Recién cuando el plan de todos los productos está completo, la segunda pasada lo aplica: "
                      "descuenta cada lote, actualiza el índice de unidades, anota cuánto tomó de cada lote, y marca la "
                      "venta como descontada."):
            self.play(FadeOut(puntero), FadeTransform(t_panel, t2), FadeOut(nada), run_time=0.8)
            anims = []
            for (l, n), tm in zip(nuevos, tomas):
                nueva = Rectangle(width=max(n * l.escala, 0.001), height=0.32, stroke_width=0,
                                  fill_color=REDIS, fill_opacity=0.85).move_to(l.barra.get_left(), aligned_edge=LEFT)
                num = M(str(n), 24, AMARILLO).next_to(nueva, RIGHT, buff=0.15)
                anims += [Transform(l.barra, nueva), FadeOut(tm), Transform(l.numero, num)]
            self.play(*anims, run_time=1.6)
            self.wait(1.2)
            self.play(FadeIn(registro, shift=UP * 0.15), run_time=0.8)
        self.wait(0.5)
        self.limpiar(enc)

        # Caso de rechazo.
        venta2 = etiqueta("otra venta en S001:  PRD003 × 5  ·  PRD006 × 500", MONGO, 26).next_to(enc, DOWN, buff=0.35)
        venta2.to_edge(LEFT, buff=0.6)
        ga = VGroup(lote_visual("L033", "2026-11-20", 0, esc), lote_visual("L005", "2026-11-30", 35, esc),
                    lote_visual("L015", "2027-06-30", 100, esc))
        gb = VGroup(lote_visual("L009", "2027-06-30", 60, esc))
        for grupo, y in ((ga, 1.15), (gb, -1.55)):
            for k, l in enumerate(grupo):
                l.move_to([0, y - k * 0.55, 0])
                l.shift(RIGHT * (x_izq - l.nombre.get_left()[0]))
        ha = VGroup(M("stock:S001:PRD003", 24, REDIS), T("pide 5", 24, AMARILLO)).arrange(RIGHT, buff=0.4)
        hb = VGroup(M("stock:S001:PRD006", 24, REDIS), T("pide 500", 24, AMARILLO)).arrange(RIGHT, buff=0.4)
        ha.next_to(ga, UP, buff=0.25).align_to(ga, LEFT)
        hb.next_to(gb, UP, buff=0.25).align_to(gb, LEFT)
        with self.voz("Ahora, el caso que justifica las dos pasadas. Otra venta pide 5 unidades del producto 3, que "
                      "alcanzan, y 500 del producto 6, que solo tiene 60."):
            self.play(FadeIn(venta2, shift=DOWN * 0.2), run_time=0.8)
            self.play(FadeIn(ha), FadeIn(ga), FadeIn(hb), FadeIn(gb), run_time=1.2)
        panel2 = panel.copy()
        tp = T("plan · 1.ª pasada", 28, AMARILLO).next_to(panel2.get_top(), DOWN, buff=0.25)
        p1 = M("L005   −5", 26).next_to(tp, DOWN, buff=0.5).align_to(panel2, LEFT).shift(RIGHT * 0.5)
        p2 = M("L009  −60", 26).next_to(p1, DOWN, buff=0.18, aligned_edge=LEFT)
        falta = VGroup(M("PRD006: pide 500,", 24, ROJO), M("hay 60", 24, ROJO)).arrange(DOWN, aligned_edge=LEFT,
                                                                                         buff=0.1)
        falta.next_to(p2, DOWN, buff=0.35, aligned_edge=LEFT)
        resp = codigo("✘ Rechazado: stock vigente insuficiente en S001 (PRD006: pide 500, hay 60)", "text", size=22,
                      borde=ROJO).to_edge(DOWN, buff=0.35)
        with self.voz("La primera pasada planifica el producto 3 sin problema, pero en el producto 6 detecta el "
                      "faltante."):
            self.play(FadeIn(panel2), FadeIn(tp), run_time=0.6)
            ta = tomar(ga[1], 5)
            self.play(FadeIn(ta), FadeIn(p1), run_time=0.8)
            tb = tomar(gb[0], 60)
            self.play(FadeIn(tb), FadeIn(p2), run_time=0.8)
            self.play(FadeIn(falta), run_time=0.8)
        with self.voz("El script devuelve el error sin haber escrito nada. Aunque el producto 3 alcanzaba, no se toca "
                      "ningún lote."):
            self.play(FadeOut(VGroup(p1, p2, ta, tb)), run_time=0.8)
            self.play(FadeIn(resp, shift=UP * 0.2), run_time=0.8)
            self.play(Indicate(ga[1].barra, color=VERDE), Indicate(gb[0].barra, color=VERDE), run_time=1.2)
        alt = T("si descontara a medida que recorre, PRD003 ya estaría descontado\ny habría que deshacerlo a mano",
                24, NARANJA).next_to(resp, UP, buff=0.3)
        with self.voz("Si el script descontara a medida que recorre, ante el faltante ya habría descontado el producto "
                      "3, y tendría que deshacerlo a mano."):
            self.play(FadeIn(alt), run_time=1)
        self.limpiar(enc)

        # Atomicidad: nadie se intercala.
        guion = RoundedRectangle(width=4.0, height=1.4, corner_radius=0.15, stroke_color=REDIS, stroke_width=3,
                                 fill_color=apagado(REDIS, 0.25), fill_opacity=1).move_to(RIGHT * 1.5)
        t_guion = VGroup(M("script descontar", 28), T("verifica y descuenta", 22, TENUE)).arrange(DOWN, buff=0.1)
        t_guion.move_to(guion)
        redis_box = RoundedRectangle(width=6.4, height=3.6, corner_radius=0.2, stroke_color=REDIS, stroke_width=2)
        redis_box.move_to(RIGHT * 1.5)
        t_redis = T("Redis", 30, REDIS).next_to(redis_box, UP, buff=0.15, aligned_edge=LEFT)
        clientes = VGroup(*(etiqueta(f"otra venta {i}", TENUE, 22) for i in (1, 2, 3))).arrange(DOWN, buff=0.35)
        clientes.move_to(LEFT * 4.8)
        espera = T("esperan", 26, TENUE).next_to(clientes, UP, buff=0.3)
        with self.voz("Y nadie puede meterse entre la verificación y el descuento, porque Redis no atiende a ningún otro "
                      "cliente mientras corre un script."):
            self.play(Create(redis_box), FadeIn(t_redis), FadeIn(guion), FadeIn(t_guion), run_time=1)
            self.play(LaggedStart(*(FadeIn(c, shift=RIGHT * 0.3) for c in clientes), lag_ratio=0.2), FadeIn(espera),
                      FadeIn(cita("Clase 17, p. 31")), run_time=1.2)
            self.play(*(c.animate.shift(RIGHT * 0.6) for c in clientes), run_time=0.5)
            self.play(*(c.animate.shift(LEFT * 0.6) for c in clientes), run_time=0.5)
        self.limpiar(enc)

        self.play(FadeOut(enc), run_time=0.4)
        cod = codigo(LUA, "lua", size=20)
        if cod.height > 7.3:
            cod.scale_to_fit_height(7.3)
        cod.move_to(UP * 0.1)
        ref = T("farmared/stock.py, abreviado", 20, TENUE, slant=ITALIC).to_corner(DR, buff=0.12)
        marco = marco_lineas(cod, 0, 1)
        with self.voz("Este es el script, abreviado. Primero, si la venta ya figura como descontada, termina."):
            self.play(FadeIn(cod), FadeIn(ref), run_time=1.2)
            self.play(Create(marco), run_time=0.6)
        with self.voz("Primera pasada: por cada producto, ZRANGEBYSCORE desde hoy, y de cada lote toma el mínimo entre "
                      "lo que hay y lo que falta."):
            self.play(Transform(marco, marco_lineas(cod, 3, 16)), run_time=0.8)
            self.wait(1.5)
            self.play(Transform(marco, marco_lineas(cod, 5, 5)), run_time=0.6)
            self.wait(1)
            self.play(Transform(marco, marco_lineas(cod, 9, 9)), run_time=0.6)
        with self.voz("Si a algún producto le falta stock, devuelve los faltantes, sin haber escrito nada."):
            self.play(Transform(marco, marco_lineas(cod, 17, 17, ROJO)), run_time=0.6)
        with self.voz("Segunda pasada: HINCRBY descuenta, ZADD actualiza el índice de unidades, HSET anota el "
                      "descuento, y SADD marca la venta."):
            self.play(Transform(marco, marco_lineas(cod, 18, 23, VERDE)), run_time=0.8)
        self.limpiar()


class LuaVsMulti(Escena):
    def construct(self):
        enc = self.encabezado("6 · Venta y stock", animar=False)
        self.add(enc)
        pregunta = T("¿Por qué un script Lua y no MULTI?", 48, AMARILLO)
        with self.voz("La pregunta clásica de la defensa: ¿por qué un script Lua y no MULTI?"):
            self.play(Write(pregunta), run_time=1.5)
        self.play(pregunta.animate.scale(0.6).next_to(enc, DOWN, buff=0.3).to_edge(LEFT, buff=0.6), run_time=0.8)

        def consola(lineas, x, y, ancho=6.4):
            g = VGroup()
            for texto, color in lineas:
                g.add(M(texto, 24, color))
            g.arrange(DOWN, aligned_edge=LEFT, buff=0.14)
            r = RoundedRectangle(width=ancho, height=g.height + 0.5, corner_radius=0.12, stroke_color=MUY_TENUE,
                                 stroke_width=2, fill_color="#161A22", fill_opacity=1)
            g.move_to(r).align_to(r, LEFT).shift(RIGHT * 0.3)
            return VGroup(r, g).move_to([x, y, 0], aligned_edge=UP)

        c1 = consola([("> MULTI", TEXTO), ("OK", TENUE), ("> HGET lote:L033 unidades", TEXTO), ("QUEUED", AMARILLO),
                      ("> HINCRBY lote:L033 unidades -15", TEXTO), ("QUEUED", AMARILLO), ("> EXEC", TEXTO),
                      ('1) "15"', TENUE), ("2) (integer) 0", TENUE)], -3.5, 1.9)
        with self.voz("MULTI abre una transacción: los comandos se encolan, y EXEC los ejecuta todos juntos, sin que "
                      "otro cliente se intercale."):
            self.play(FadeIn(c1[0]), run_time=0.4)
            self.play(LaggedStart(*(FadeIn(l) for l in c1[1]), lag_ratio=0.35), run_time=3.5)
        n1 = VGroup(T("¿cuántas unidades hay?", 26, AMARILLO), T("recién se sabe en el EXEC", 24, TEXTO),
                    T("¿−15? ¿alcanza? ¿y el lote siguiente?", 26, AMARILLO), T("se decide a ciegas", 24, TEXTO))
        n1.arrange(DOWN, aligned_edge=LEFT, buff=0.15).next_to(c1, RIGHT, buff=0.6)
        with self.voz("El problema es ese QUEUED. Mientras encolás, los comandos no se ejecutan: el HGET no devuelve las "
                      "unidades del lote hasta el EXEC, cuando ya es tarde para decidir cuánto tomar de cada lote, o si "
                      "alcanza."):
            self.play(Indicate(c1[1][3], color=AMARILLO, scale_factor=1.3), run_time=1)
            self.play(FadeIn(n1[:2]), run_time=0.8)
            self.wait(2.5)
            self.play(Indicate(c1[1][5], color=AMARILLO, scale_factor=1.3), FadeIn(n1[2:]), run_time=1)
        self.play(FadeOut(VGroup(c1, n1)), run_time=0.6)

        c2 = consola([("> MULTI", TEXTO), ("> HINCRBY lote:L033 unidades -15", TEXTO),
                      ("> HINCRBY lote:L005 nro_lote -5", TEXTO), ("> EXEC", TEXTO), ("1) (integer) 0", VERDE),
                      ("2) (error) ERR hash value is not an integer", ROJO)], -3.0, 1.9, ancho=7.6)
        n2 = VGroup(T("el primero quedó aplicado:", 26, AMARILLO), T("MULTI no tiene rollback", 26, TEXTO))
        n2.arrange(DOWN, aligned_edge=LEFT, buff=0.15).next_to(c2, RIGHT, buff=0.5)
        with self.voz("Y si un comando falla durante el EXEC, los demás se aplican igual: MULTI no tiene rollback."):
            self.play(FadeIn(c2[0]), LaggedStart(*(FadeIn(l) for l in c2[1]), lag_ratio=0.3), run_time=2.5)
            self.play(FadeIn(n2), FadeIn(cita("Clase 17, p. 12 · Clase 18, pp. 7, 24")), run_time=0.8)
        self.play(FadeOut(VGroup(c2, n2)), run_time=0.6)
        self.limpiar(enc, pregunta)

        c3 = consola([("> WATCH lote:L033", TEXTO), ("> HGET lote:L033 unidades", TEXTO), ('"15"', TENUE),
                      ("      ··· otra venta descuenta L033 ···", NARANJA), ("> MULTI", TEXTO),
                      ("> HINCRBY lote:L033 unidades -15", TEXTO), ("> EXEC", TEXTO), ("(nil)", ROJO)], -3.0, 1.9,
                     ancho=7.0)
        n3 = VGroup(T("EXEC aborta:", 26, AMARILLO), T("hay que releer y reintentar", 26, TEXTO),
                    T("con muchas ventas sobre los", 26, TEXTO), T("mismos lotes, reintentos en cadena", 26, TEXTO))
        n3.arrange(DOWN, aligned_edge=LEFT, buff=0.15).next_to(c3, RIGHT, buff=0.5)
        with self.voz("Con WATCH se puede leer antes, y que EXEC aborte si alguien cambió esos lotes. Pero entonces, "
                      "cada venta que toca los mismos lotes obliga a la otra a reintentar, justo en el dato con más "
                      "escrituras concurrentes."):
            self.play(FadeIn(c3[0]), LaggedStart(*(FadeIn(l) for l in c3[1]), lag_ratio=0.3), run_time=4)
            self.play(FadeIn(n3), run_time=1)
        self.play(FadeOut(VGroup(c3, n3)), run_time=0.6)

        t = tabla(["", "MULTI", "WATCH + MULTI", "script Lua"],
                  [["decide según lo leído", cruz(30), tilde(30), tilde(30)],
                   ["sin reintentos", tilde(30), cruz(30), tilde(30)],
                   ["nadie se intercala", tilde(30), tilde(30), tilde(30)],
                   ["todo o nada", cruz(30), cruz(30), T("por las dos pasadas", 22, VERDE)]],
                  [4.4, 2.4, 3.4, 3.6], size=26, alto=0.75)
        for fila in t.filas:
            for j in (1, 2, 3):
                fila[j].set_x(t.enc[j].get_x())
        t.move_to(DOWN * 0.5)
        with self.voz("El script, en cambio, lee, decide y escribe en una sola operación atómica, sin reintentos."):
            self.play(FadeIn(t.enc), Create(t.lineas), run_time=0.6)
            self.play(LaggedStart(*(FadeIn(f) for f in t.filas[:3]), lag_ratio=0.4), run_time=2.5)
        with self.voz("Ojo con un detalle: Redis tampoco deshace un script que falla a la mitad. El todo o nada sale de "
                      "las dos pasadas: el script verifica todo antes de escribir la primera unidad."):
            self.play(FadeIn(t.filas[3]), run_time=0.8)
            self.play(Circumscribe(t.filas[3][3], color=VERDE), FadeIn(complemento("complemento: documentación de Redis")),
                      run_time=1.5)
        with self.voz("Y es la contracara de la carga: ahí MULTI alcanzaba, porque no había nada que decidir."):
            self.wait(0.5)
        self.limpiar()


class Orquestacion(Escena):
    def construct(self):
        enc = self.encabezado("6 · Venta y stock", animar=False)
        self.add(enc)
        xs = {"q14": -5.5, "mongo": -1.85, "q15": 1.85, "redis": 5.5}
        colores = {"q14": AZUL, "mongo": MONGO, "q15": AZUL, "redis": REDIS}
        nombres = {"q14": "consulta 14", "mongo": "MongoDB", "q15": "consulta 15", "redis": "Redis"}
        y_top = 3.4
        Y = {1: 2.55, 2: 1.75, 3: 0.95, 4: 0.2, 5: -0.55, 6: -1.3, 7: -2.05, 8: -2.9}
        cabezas = {}
        vidas = VGroup()
        for k, x in xs.items():
            cabezas[k] = etiqueta(nombres[k], colores[k], 26).move_to([x, y_top, 0])
            vidas.add(DashedLine([x, y_top - 0.3, 0], [x, -3.7, 0], color=MUY_TENUE, stroke_width=2, dash_length=0.1))
        with self.voz("Ahora, la orquestación entre los dos motores."):
            self.play(FadeOut(enc), run_time=0.4)
            self.play(*(FadeIn(c, shift=DOWN * 0.2) for c in cabezas.values()), Create(vidas), run_time=1.2)

        def msj(desde, hasta, fila, texto, color=TEXTO, punteada=False, size=22):
            a, b = xs[desde], xs[hasta]
            y = Y[fila]
            clase = DashedLine if punteada else Line
            linea = clase([a, y, 0], [b, y, 0], color=color, stroke_width=3)
            punta = Triangle(color=color, fill_opacity=1, stroke_width=0).scale(0.09)
            punta.rotate(-PI / 2 if b > a else PI / 2).move_to([b - 0.09 * np.sign(b - a), y, 0])
            # La etiqueta va sobre el primer tramo, con fondo para tapar las líneas de vida.
            paso = 1 if b > a else -1
            orden = list(xs.values())
            siguiente = orden[orden.index(a) + paso]
            t = T(texto, size, color, line_spacing=0.8)
            if t.width > abs(siguiente - a) - 0.15:
                t.scale_to_fit_width(abs(siguiente - a) - 0.15)
            t.move_to([(a + siguiente) / 2, y + 0.1 + t.height / 2, 0])
            fondo = BackgroundRectangle(t, color=FONDO, fill_opacity=0.9, buff=0.04)
            return VGroup(linea, punta, fondo, t)

        def mostrar(m, rt=0.9):
            self.play(Create(m[0]), FadeIn(m[1]), FadeIn(m[2]), FadeIn(m[3]), run_time=rt)

        trans = Rectangle(width=0.32, height=Y[1] - Y[7], stroke_color=MONGO, stroke_width=2, fill_color=MONGO,
                          fill_opacity=0.3).move_to([xs["mongo"], (Y[1] + Y[7]) / 2, 0])
        leyenda = VGroup(Rectangle(width=0.3, height=0.45, stroke_color=MONGO, stroke_width=2, fill_color=MONGO,
                                   fill_opacity=0.3), T("transacción de MongoDB abierta", 22, MONGO))
        leyenda.arrange(RIGHT, buff=0.2).to_corner(DL, buff=0.35)
        m1 = msj("q14", "mongo", 1, "start_transaction")
        m2 = msj("q14", "mongo", 2, "validar · insertar venta\n· actualizar receta")
        with self.voz("La consulta 14 abre una transacción de MongoDB. Adentro valida cliente, farmacéutico, sucursal, "
                      "productos y receta; inserta la venta, y actualiza la receta. Nada está confirmado todavía."):
            mostrar(m1)
            self.play(FadeIn(trans), FadeIn(leyenda), run_time=0.6)
            self.wait(1.5)
            mostrar(m2, 1)
        m3 = msj("q14", "q15", 3, "ejecutar(id_venta, sesión)")
        m4 = msj("q15", "mongo", 4, "lee la venta\nen la transacción", punteada=True)
        m5 = msj("q15", "redis", 5, "script descontar")
        with self.voz("Después llama a la consulta 15 con la misma sesión. La 15 lee la venta dentro de la transacción, "
                      "donde ya está insertada, aunque nadie más pueda verla. Y corre el script."):
            mostrar(m3)
            self.wait(1.2)
            mostrar(m4)
            self.wait(2.0)
            mostrar(m5)

        r1 = msj("redis", "q14", 6, "falta stock: nada tocado", ROJO, punteada=True)
        r2 = msj("q14", "mongo", 7, "abort_transaction", ROJO)
        fin_mal = T("no queda nada", 26, ROJO).next_to([xs["mongo"] + 0.3, Y[7], 0], RIGHT, buff=0.1)
        with self.voz("Si falta stock, el script rechaza sin tocar ningún lote, y la 14 aborta la transacción: la venta "
                      "y la receta desaparecen."):
            mostrar(r1)
            mostrar(r2)
            self.play(trans.animate.set_fill(ROJO, 0.3).set_stroke(ROJO), FadeIn(fin_mal), run_time=0.8)
        self.wait(0.4)
        g1 = msj("redis", "q14", 6, "descontado y anotado", VERDE, punteada=True)
        g2 = msj("q14", "mongo", 7, "commit_transaction", VERDE)
        fin_bien = T("venta y receta confirmadas", 26, VERDE).next_to([xs["mongo"] + 0.3, Y[7], 0], RIGHT, buff=0.1)
        with self.voz("Si el script descuenta, la 14 confirma la transacción, y recién ahí la venta y la receta existen "
                      "para el resto."):
            self.play(FadeOut(VGroup(r1, r2, fin_mal)), trans.animate.set_fill(MONGO, 0.3).set_stroke(MONGO),
                      run_time=0.6)
            mostrar(g1)
            mostrar(g2)
            self.play(FadeIn(fin_bien), run_time=0.6)
        base = VGroup(*cabezas.values(), vidas, m1, m2, trans, leyenda, m3, m4, m5, g1)
        self.play(FadeOut(base), FadeOut(g2), FadeOut(fin_bien), run_time=0.6)

        # ¿Por qué Redis segundo?
        def fila_orden(y, bloques, titulo, color_t):
            g = VGroup(*(etiqueta(texto, color, 24) for texto, color in bloques)).arrange(RIGHT, buff=0.55)
            g.move_to([0.6, y, 0])
            t = T(titulo, 30, color_t).move_to([-6.4, y + 0.85, 0], aligned_edge=LEFT)
            ars = VGroup(*(Arrow(a.get_right(), b.get_left(), buff=0.05, color=TENUE, stroke_width=3,
                                 max_tip_length_to_length_ratio=0.3) for a, b in zip(g[:-1], g[1:])))
            return VGroup(t, g, ars)

        elegido = fila_orden(1.5, [("MongoDB: validar y escribir", MONGO), ("Redis: descontar", REDIS),
                                   ("commit", MONGO)], "orden elegido", VERDE)
        alternativa = fila_orden(-1.2, [("Redis: descontar", REDIS), ("MongoDB: validar y escribir", MONGO),
                                        ("commit", MONGO)], "alternativa: Redis primero", NARANJA)
        with self.voz("¿Por qué Redis va segundo? Pensemos en el otro orden."):
            self.play(FadeIn(enc), FadeIn(elegido), run_time=1)
            self.play(FadeIn(alternativa), run_time=1)
        falla_alt = VGroup(cruz(36), T("receta vencida, cliente de baja…", 24, ROJO)).arrange(RIGHT, buff=0.2)
        falla_alt.next_to(alternativa[1][1], UP, buff=0.2)
        comp = CurvedArrow(alternativa[1][1].get_bottom() + DOWN * 0.05, alternativa[1][0].get_bottom() + DOWN * 0.05,
                           angle=-PI / 2.5, color=ROJO)
        et_comp = T("devolver el stock ya descontado", 24, ROJO).next_to(comp, DOWN, buff=0.1)
        with self.voz("Si Redis fuera primero, cada vez que fallara una validación de MongoDB, como un cliente dado de "
                      "baja o una receta vencida, habría que devolver el stock ya descontado."):
            self.play(FadeIn(falla_alt), run_time=0.8)
            self.wait(1.5)
            self.play(Create(comp), FadeIn(et_comp), run_time=1)
        falla_ok = VGroup(cruz(36), T("falta stock", 24, NARANJA)).arrange(RIGHT, buff=0.2)
        falla_ok.next_to(elegido[1][1], DOWN, buff=0.2)
        abort = T("abort: nada que compensar", 26, VERDE).next_to(falla_ok, DOWN, buff=0.15)
        with self.voz("Con Redis segundo, el rechazo más frecuente, la falta de stock, se resuelve abortando la "
                      "transacción. No hay nada que compensar, porque el script no escribió nada."):
            self.play(FadeIn(falla_ok), run_time=0.8)
            self.wait(1.5)
            self.play(FadeIn(abort), Indicate(elegido[0], color=VERDE), run_time=1)
        self.play(FadeOut(VGroup(enc, elegido, alternativa, falla_alt, comp, et_comp, falla_ok, abort)), run_time=0.6)

        # La única ventana de riesgo.
        self.play(FadeIn(base), run_time=0.8)
        f2 = msj("q14", "mongo", 7, "commit_transaction", ROJO)
        f3 = msj("q14", "redis", 8, "reponer: devuelve lo anotado", NARANJA)
        rayo = cruz(40).move_to([xs["mongo"] - 0.45, Y[7], 0])
        with self.voz("Queda una sola ventana de riesgo: el script ya descontó, y la confirmación falla. Para eso está "
                      "la compensación: el script reponer devuelve a cada lote exactamente lo anotado en el descuento de "
                      "esa venta, también de forma atómica."):
            mostrar(f2)
            self.play(FadeIn(rayo, scale=1.5), run_time=0.6)
            self.wait(1.5)
            mostrar(f3, 1)
        self.play(FadeOut(VGroup(base, f2, f3, rayo)), FadeIn(enc), run_time=0.6)

        cod = codigo('''def _confirmar(id_venta, sesion):
    try:
        sesion.commit_transaction()
    except PyMongoError:
        # un commit con resultado incierto puede haberse aplicado igual
        if db.ventas.find_one({"_id": id_venta}) is None:   # no quedó
            stock.reponer(id_venta)
            raise
        # quedó: se responde con la venta, sin compensar''', size=24).move_to(DOWN * 0.2)
        with self.voz("Pero cuidado: una confirmación que falla puede haberse aplicado igual. Por ejemplo, si se corta "
                      "la conexión justo después del commit. Por eso, antes de compensar, la 14 se fija si la venta "
                      "quedó registrada, y solo repone si no quedó."):
            self.play(FadeIn(cod, shift=UP * 0.2), run_time=1)
            self.wait(3)
            m = marco_lineas(cod, 5, 7)
            self.play(Create(m), run_time=0.8)
            self.wait(1.5)
            self.play(Transform(m, marco_lineas(cod, 8, 8, VERDE)), run_time=0.8)
        self.play(FadeOut(cod), FadeOut(m), run_time=0.6)

        t = tabla(["dónde falla", "venta y receta", "stock"],
                  [["una validación", "transacción abortada", "sin tocar"],
                   ["falta stock", "transacción abortada", "sin tocar: verifica antes"],
                   ["error después del script", "transacción abortada", "repuesto con reponer"],
                   ["la confirmación es rechazada", "no quedan", "repuesto con reponer"],
                   ["commit aplicado, respuesta perdida", "registradas", "descontado: correcto"]],
                  [4.9, 3.9, 4.6], size=26, alto=0.75)
        t.move_to(DOWN * 0.3)
        with self.voz("Resumiendo, según dónde falle. Una validación, o la falta de stock: la transacción se aborta, y "
                      "el stock nunca se tocó."):
            self.play(FadeIn(t.enc), Create(t.lineas), run_time=0.6)
            self.play(FadeIn(t.filas[0]), run_time=0.6)
            self.play(FadeIn(t.filas[1]), run_time=0.6)
        with self.voz("Un error después del script, o una confirmación rechazada: no queda la venta, y el stock se "
                      "repone."):
            self.play(FadeIn(t.filas[2]), run_time=0.6)
            self.play(FadeIn(t.filas[3]), run_time=0.6)
        with self.voz("Y si la confirmación se aplicó pero se perdió la respuesta, la venta queda registrada con su "
                      "stock descontado, que es lo correcto."):
            self.play(FadeIn(t.filas[4]), run_time=0.6)
            self.play(Circumscribe(t.filas[4], color=VERDE), run_time=1.2)
        self.limpiar()


class Detalles(Escena):
    def construct(self):
        enc = self.encabezado("6 · Venta y stock", animar=False)
        self.add(enc)
        titulo = T("Tres detalles que cierran el diseño", 40, AMARILLO)
        with self.voz("Tres detalles más que cierran el diseño, y que suelen aparecer en la defensa."):
            self.play(Write(titulo), run_time=1.2)
        self.play(FadeOut(titulo), run_time=0.6)

        cod = codigo('''with client.start_session() as sesion:
    for intento in range(INTENTOS):
        sesion.start_transaction()
        try:
            venta, ... = _registrar(...)   # valida, inserta, actualiza la receta
        except PyMongoError as error:
            sesion.abort_transaction()
            if error.has_error_label("TransientTransactionError"):
                continue                     # reintenta solo la parte de MongoDB
            raise
        break
    descuento = q15.ejecutar(venta["_id"], hoy, sesion)   # una sola vez
    _confirmar(venta["_id"], sesion)''', size=21).move_to(DOWN * 0.5)
        uno = T("1 · sin with_transaction de pymongo", 30, AMARILLO).next_to(cod, UP, buff=0.3).align_to(cod, LEFT)
        with self.voz("Uno: no usamos with_transaction de pymongo. Ante un error transitorio, with_transaction repite la "
                      "función entera, y eso incluiría volver a descontar stock."):
            self.play(FadeIn(uno), FadeIn(cod), run_time=1)
        with self.voz("La consulta 14 reintenta solo la parte de MongoDB, que es anterior al script. El descuento corre "
                      "una sola vez, fuera del bucle."):
            m = marco_lineas(cod, 1, 10)
            self.play(Create(m), run_time=0.8)
            self.wait(1.5)
            self.play(Transform(m, marco_lineas(cod, 11, 11, VERDE)), run_time=0.8)
        nota = T("en la carga sí: ahí la función solo toca MongoDB, repetirla no tiene efectos afuera", 24, TENUE)
        nota.to_edge(DOWN, buff=0.35)
        with self.voz("En la carga sí usamos with_transaction, porque ahí la función solo toca MongoDB: repetirla no "
                      "tiene efectos afuera."):
            self.play(FadeIn(nota), run_time=0.8)
        self.limpiar(enc)

        dos = T("2 · una venta nunca se descuenta dos veces", 30, AMARILLO).move_to(UP * 1.7)
        flujo = VGroup(etiqueta("q15 V030 otra vez", AZUL, 21),
                       etiqueta("SISMEMBER ventas:descontadas V030", REDIS, 21),
                       etiqueta("ya_descontada: rechazo", ROJO, 21)).arrange(RIGHT, buff=0.4).move_to(UP * 0.3)
        ars = VGroup(*(Arrow(a.get_right(), b.get_left(), buff=0.05, color=TENUE, stroke_width=3,
                             max_tip_length_to_length_ratio=0.3) for a, b in zip(flujo[:-1], flujo[1:])))
        if VGroup(flujo, ars).width > 13.5:
            VGroup(flujo, ars).scale_to_fit_width(13.5)
        explica = T("la marca se agrega en la misma operación atómica que descuenta", 26).next_to(flujo, DOWN, buff=0.6)
        with self.voz("Dos: una venta nunca se descuenta dos veces. En la misma operación atómica en la que descuenta, "
                      "el script agrega la venta a ventas:descontadas. Un reintento, o una llamada manual a la consulta "
                      "15, se rechaza."):
            self.play(FadeIn(dos), run_time=0.6)
            self.wait(2)
            self.play(FadeIn(explica), run_time=0.8)
            self.wait(1.5)
            self.play(LaggedStart(FadeIn(flujo[0]), GrowArrow(ars[0]), FadeIn(flujo[1]), GrowArrow(ars[1]),
                                  FadeIn(flujo[2]), lag_ratio=0.4), run_time=2.5)
        self.limpiar(enc)

        tres = T("3 · appendfsync always", 30, AMARILLO).move_to(UP * 1.7)
        linea = VGroup(etiqueta("script descuenta", REDIS, 24), etiqueta("fsync: a disco", AZUL, 24),
                       etiqueta("responde", REDIS, 24), etiqueta("commit en MongoDB", MONGO, 24)).arrange(RIGHT, buff=0.5)
        linea.move_to(UP * 0.3)
        ars = VGroup(*(Arrow(a.get_right(), b.get_left(), buff=0.05, color=TENUE, stroke_width=3,
                             max_tip_length_to_length_ratio=0.3) for a, b in zip(linea[:-1], linea[1:])))
        riesgo = T("sin always: Redis podría perder un descuento ya informado,\ny MongoDB confirmaría una venta sin stock "
                   "descontado", 26, NARANJA).next_to(linea, DOWN, buff=0.7)
        with self.voz("Tres: appendfsync always. Si Redis perdiera un descuento ya informado, MongoDB confirmaría una "
                      "venta cuyo stock no se descontó. Con always, cuando el script responde, el descuento ya está en "
                      "disco."):
            self.play(FadeIn(tres), run_time=0.6)
            self.wait(1)
            self.play(FadeIn(riesgo), run_time=1)
            self.wait(1.5)
            self.play(LaggedStart(*(FadeIn(x) for x in [linea[0], ars[0], linea[1], ars[1], linea[2], ars[2], linea[3]]),
                                  lag_ratio=0.3), run_time=2.5)
        self.limpiar(enc)

        extra = VGroup(T("¿Y por qué la consulta 15 recibe el id de la venta, y no la lista de ítems?", 30, AMARILLO),
                       T("la consigna la define a partir de «una venta registrada»,", 28),
                       T("y así la venta es la única fuente de qué descontar", 28)).arrange(DOWN, buff=0.35)
        with self.voz("Y una pregunta más: ¿por qué la consulta 15 recibe el id de la venta, y no la lista de ítems? "
                      "Porque la consigna la define a partir de una venta registrada, y así la venta es la única fuente "
                      "de qué descontar."):
            self.play(FadeIn(extra[0]), run_time=0.8)
            self.wait(3)
            self.play(FadeIn(extra[1:]), run_time=1)
        self.limpiar()
