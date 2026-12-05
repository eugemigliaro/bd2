from voz import limites_de_palabras


def evento(texto, offset, duracion=1_000_000):
    return {"type": "WordBoundary", "text": texto, "offset": offset, "duration": duracion}


def test_ubica_cada_palabra_en_orden():
    limites = limites_de_palabras(
        "El náufrago responde.",
        [evento("El", 1_000_000), evento("náufrago", 3_000_000), evento("responde", 8_000_000)],
    )
    assert [l["text_offset"] for l in limites] == [0, 3, 12]
    assert [l["audio_offset"] for l in limites] == [1_000_000, 3_000_000, 8_000_000]
    assert [l["word_length"] for l in limites] == [2, 8, 8]


def test_palabra_repetida_avanza_sobre_el_texto():
    limites = limites_de_palabras("a b a", [evento("a", 0), evento("b", 10), evento("a", 20)])
    assert [l["text_offset"] for l in limites] == [0, 2, 4]


def test_omite_palabras_que_no_figuran_en_el_texto():
    limites = limites_de_palabras("son 2000 datos", [evento("son", 0), evento("dos mil", 10), evento("datos", 20)])
    assert [l["text"] for l in limites] == ["son", "datos"]
    assert [l["text_offset"] for l in limites] == [0, 9]


def test_convierte_la_duracion_a_milisegundos():
    (limite,) = limites_de_palabras("hola", [evento("hola", 0, duracion=5_000_000)])
    assert limite["duration_milliseconds"] == 500
    assert limite["boundary_type"] == "Word"
