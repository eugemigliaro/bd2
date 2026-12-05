"""Voz neural rioplatense para manim-voiceover, sintetizada con edge-tts."""

import asyncio
from pathlib import Path

import edge_tts
from manim_voiceover._typing import VoiceoverData, WordBoundary
from manim_voiceover.helper import remove_bookmarks
from manim_voiceover.services.base import PathLike, SpeechService, path_to_string

VOZ = "es-AR-TomasNeural"
VELOCIDAD = "+8%"


def limites_de_palabras(texto: str, eventos: list[dict]) -> list[WordBoundary]:
    """Ubica en `texto` cada palabra que edge-tts reporta, para que funcionen los bookmarks.

    edge-tts informa el tiempo de cada palabra pero no su posición en el texto. Las palabras
    que el servicio normaliza al leerlas (por ejemplo números) no aparecen literalmente y se omiten.
    """
    limites: list[WordBoundary] = []
    cursor = 0
    for evento in eventos:
        palabra = evento["text"]
        posicion = texto.find(palabra, cursor)
        if posicion == -1:
            continue
        limites.append(
            {
                "audio_offset": int(evento["offset"]),
                "duration_milliseconds": int(evento["duration"] / 10_000),
                "text_offset": posicion,
                "word_length": len(palabra),
                "text": palabra,
                "boundary_type": "Word",
            }
        )
        cursor = posicion + len(palabra)
    return limites


class VozArgentina(SpeechService):
    def __init__(self, voz: str = VOZ, velocidad: str = VELOCIDAD, **kwargs: object) -> None:
        self.voz = voz
        self.velocidad = velocidad
        super().__init__(**kwargs)

    def generate_from_text(
        self,
        text: str,
        cache_dir: PathLike | None = None,
        path: PathLike | None = None,
        **kwargs: object,
    ) -> VoiceoverData:
        cache_dir = cache_dir or self.cache_dir
        hablado = remove_bookmarks(text)
        input_data = {"input_text": hablado, "service": "edge-tts", "voice": self.voz, "rate": self.velocidad}

        cacheado = self.get_cached_result(input_data, cache_dir)
        if cacheado is not None:
            # La caché se indexa por lo que se dice; los bookmarks se toman del texto actual.
            cacheado["input_text"] = text
            return cacheado

        audio = path_to_string(path) if path else self.get_audio_basename(input_data) + ".mp3"
        eventos = asyncio.run(self._sintetizar(hablado, Path(cache_dir) / audio))
        return {
            "input_text": text,
            "input_data": input_data,
            "word_boundaries": limites_de_palabras(hablado, eventos),
            "original_audio": audio,
        }

    async def _sintetizar(self, texto: str, destino: Path) -> list[dict]:
        comunicador = edge_tts.Communicate(texto, self.voz, rate=self.velocidad, boundary="WordBoundary")
        eventos = []
        with open(destino, "wb") as archivo:
            async for fragmento in comunicador.stream():
                if fragmento["type"] == "audio":
                    archivo.write(fragmento["data"])
                elif fragmento["type"] == "WordBoundary":
                    eventos.append(fragmento)
        return eventos
